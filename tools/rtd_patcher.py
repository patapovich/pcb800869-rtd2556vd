#!/usr/bin/env python3
"""Apply the patches of this repository to YOUR OWN flash backup of a PCB800869 (RTD2556VD) board.

No firmware is distributed: patches/manifest.json holds only the new bytes and a SHA-256 of the original bytes
of every edit, so a backup of a different firmware build is refused instead of being damaged.

  rtd_patcher.py list                                  the features and what each one needs
  rtd_patcher.py check BACKUP.bin                      which features fit this backup (or are already in it)
  rtd_patcher.py build BACKUP.bin OUTDIR [--features a,b] [--exclude c,d]
                                                       write OUTDIR/patched.bin and OUTDIR/sectors/ (one
                                                       sector_XXXXX_new.bin / _orig.bin pair per changed 4 KB
                                                       sector) for tools/rtd_isp_write.py patch-set

BACKUP.bin: at least the first 0x90000 bytes of the flash, read with
  tools/rtd_isp_read.py read 0 0x90000 BACKUP.bin
Default: all features (the combination tested on hardware). See docs/patching.md.
"""
import argparse, hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST = os.path.join(HERE, '..', 'patches', 'manifest.json')
SECTOR = 0x1000


def load_manifest():
    return json.load(open(MANIFEST))


def sha(b):
    return hashlib.sha256(bytes(b)).hexdigest()


def resolve(m, wanted):
    """Feature ids -> set of feature ids including requirements."""
    feats = {f['id']: f for f in m['features']}
    out, stack = set(), list(wanted)
    while stack:
        f = stack.pop()
        if f not in feats:
            sys.exit('unknown feature %r (see: rtd_patcher.py list)' % f)
        if f not in out:
            out.add(f)
            stack.extend(feats[f]['requires'])
    return out


def groups_of(m, features):
    gs = {g for f in m['features'] if f['id'] in features for g in f['groups']}
    return [g for g in m['group_order'] if g in gs]


def apply(m, img, groups):
    """Apply groups in manifest order. Returns (changed, already, problems) per group.
    An edit whose bytes a later selected group rewrites counts as already done when it matches neither its old nor
    its new bytes (a backup that already holds the later group); the later edit then decides."""
    later = []
    for i, g in enumerate(groups):
        for e in m['groups'][g]:
            later.append((i, e['offset'], e['offset'] + e['length']))
    report = {}
    for i, g in enumerate(groups):
        new_n = done_n = 0
        bad = []
        for e in m['groups'][g]:
            o, n = e['offset'], e['length']
            cur = bytes(img[o:o + n])
            new = bytes.fromhex(e['new'])
            if cur == new:
                done_n += 1
            elif sha(cur) == e['sha256_old']:
                img[o:o + n] = new
                new_n += 1
            elif any(j > i and s < o + n and o < t for j, s, t in later):
                done_n += 1
            else:
                bad.append(o)
        report[g] = (new_n, done_n, bad)
    return report


def read_backup(path, m):
    data = open(path, 'rb').read()
    if len(data) < m['image_size']:
        sys.exit('%s is %d bytes; the patcher needs at least the first 0x%X bytes of the flash'
                 % (path, len(data), m['image_size']))
    return bytearray(data[:m['image_size']])


def cmd_list(m):
    print(m['board'])
    print()
    for f in m['features']:
        req = (' (needs: %s)' % ', '.join(f['requires'])) if f['requires'] else ''
        print('%-10s%s\n    %s\n' % (f['id'], req, f['description']))


def cmd_check(m, path):
    base = read_backup(path, m)
    print('backup %s, first 0x%X bytes, sha256 %s' % (path, len(base), sha(base)[:16]))
    ok_all = True
    rep = apply(m, bytearray(base), m['group_order'])          # one layered pass over all groups
    for f in m['features']:
        bad = sum(len(rep[g][2]) for g in f['groups'])
        new = sum(rep[g][0] for g in f['groups'])
        done = sum(rep[g][1] for g in f['groups'])
        if bad:
            state = 'DOES NOT MATCH (%d of %d edits): different firmware build or a changed area' % (bad, bad + new + done)
            ok_all = False
        elif new == 0:
            state = 'already in this backup'
        elif done:
            state = 'partly in this backup (%d edits left)' % new
        else:
            state = 'can be applied (%d edits)' % new
        print('  %-10s %s' % (f['id'], state))
    full = bytearray(base)
    apply(m, full, m['group_order'])
    if sha(full) == m['all_features_sha256']:
        print('all features applied give exactly the image tested on hardware')
    elif ok_all:
        print('note: with all features applied the image differs from the tested one elsewhere (another build?)')
    return ok_all


def cmd_build(m, path, outdir, features, exclude):
    base = read_backup(path, m)
    want = set(features) if features else {f['id'] for f in m['features'] if f['default']}
    want -= set(exclude)
    sel = resolve(m, want)
    missing = sel - want
    if exclude and missing & set(exclude):
        sys.exit('excluded features are needed by others: %s' % ', '.join(sorted(missing & set(exclude))))
    if missing:
        print('also included (required): %s' % ', '.join(sorted(missing)))
    img = bytearray(base)
    rep = apply(m, img, groups_of(m, sel))
    bad = {g: r[2] for g, r in rep.items() if r[2]}
    if bad:
        for g, offs in bad.items():
            print('  group %s: %d edits do not match, first at 0x%05X' % (g, len(offs), offs[0]))
        sys.exit('this backup does not match the firmware these patches were made for; nothing written')
    os.makedirs(os.path.join(outdir, 'sectors'), exist_ok=True)
    open(os.path.join(outdir, 'patched.bin'), 'wb').write(img)
    sectors = []
    for s in range(0, len(img), SECTOR):
        if img[s:s + SECTOR] != base[s:s + SECTOR]:
            sectors.append(s)
            open(os.path.join(outdir, 'sectors', 'sector_%05x_new.bin' % s), 'wb').write(img[s:s + SECTOR])
            open(os.path.join(outdir, 'sectors', 'sector_%05x_orig.bin' % s), 'wb').write(base[s:s + SECTOR])
    lines = ['features: ' + ', '.join(f['id'] for f in m['features'] if f['id'] in sel),
             'backup sha256: ' + sha(base), 'patched sha256: ' + sha(img),
             'tested combination: ' + ('yes' if sha(img) == m['all_features_sha256'] else 'no (a subset)'),
             'changed sectors (%d): %s' % (len(sectors), ' '.join('%05X' % s for s in sectors)), '',
             'write:  python3 tools/rtd_isp_write.py patch-set %s' % os.path.join(outdir, 'sectors'),
             'undo:   python3 tools/rtd_isp_write.py patch-set %s --revert' % os.path.join(outdir, 'sectors')]
    open(os.path.join(outdir, 'README.txt'), 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('cmd', choices=['list', 'check', 'build'])
    p.add_argument('args', nargs='*')
    p.add_argument('--features', default='', help='comma-separated feature ids (default: all)')
    p.add_argument('--exclude', default='', help='comma-separated feature ids to leave out')
    a = p.parse_args()
    m = load_manifest()
    if a.cmd == 'list':
        cmd_list(m)
    elif a.cmd == 'check':
        if len(a.args) != 1:
            sys.exit('usage: rtd_patcher.py check BACKUP.bin')
        sys.exit(0 if cmd_check(m, a.args[0]) else 1)
    else:
        if len(a.args) != 2:
            sys.exit('usage: rtd_patcher.py build BACKUP.bin OUTDIR [--features ...] [--exclude ...]')
        split = lambda s: [x.strip() for x in s.split(',') if x.strip()]
        cmd_build(m, a.args[0], a.args[1], split(a.features), split(a.exclude))


if __name__ == '__main__':
    main()
