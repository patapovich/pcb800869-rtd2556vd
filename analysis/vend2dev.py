"""Map functions of the vendor image (ours) to the board dump (dev) by normalized-token matching.

Output: map_ours_dev.tsv  (ours_bank ours_addr dev_bank dev_addr method ratio n_instr name)
Names come from names_ours.tsv / names_ours_b.tsv plus the hand-identified list below.
"""
import os, sys, glob, collections, difflib, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from refmatch import norm
H = os.path.dirname(os.path.abspath(__file__))
CE = {'ours': 0x26A5, 'dev': 0x26E1}

MANUAL = {
    ('0', 0x5776): 'GpioPowerOnInit(PCB)', ('0', 0x6770): 'ScalerMcuPwmControl',
    ('2', 0xCFE3): 'UserCommonInterfacePanelPowerAction', ('5', 0xA28A): 'PowerActionDispatcher(jt A29E)',
    ('7', 0xEA96): 'UserInterfaceKeyPadLedControl', ('7', 0xEF0E): 'LedStateDispatcher',
    ('7', 0x87E7): 'DdcciSetVcpHandler(ccase 87FB)', ('7', 0xDDA6): 'BrightnessParams(min@+8 = 0x1E)',
    ('7', 0xF361): 'DdcciCommandEntry', ('3', 0xF7DC): 'SetPwm0Duty(FF4A=255-x)',
    ('1', 0xB9D2): 'BacklightSensorToPwm(FF09)', ('1', 0xFEB6): 'PeriodicTask(sensor if D9E2)',
    ('1', 0xA8AC): 'OsdToggleDdcci', ('0', 0x597E): 'ScalerMcuDdcciSwitchPort',
    ('C', 0x1BDC): 'ScalerDebug', ('0', 0x3DBA): 'ScalerMcuPwmAdjustFrequency',
    ('0', 0x6606): 'ScalerMcuDdcciInitial', ('7', 0xEB00): 'RTDDdcciSetVCPFeatureCheck',
    ('5', 0xBB80): 'PercentToRealValue', ('1', 0xE242): 'OsdHiddenBacklightItem(0x3E)',
}


def entries(img):
    ent = {}
    for f in glob.glob(f'{H}/out/{img}_b*_funcs.tsv'):
        for l in open(f):
            n, e, size = l.split('\t')[:3]
            b = int(n.split('_b')[1]); a = int(e.split(':')[1], 16)
            key = ('C', a) if a < CE[img] else (str(b), a)
            ent[key] = int(size)
    return ent


def main():
    imgs = {k: open(f'{H}/{k}.bin', 'rb').read() for k in ('ours', 'dev')}
    bank = lambda img, b: imgs[img][(0 if b == 'C' else int(b))*0x10000:((0 if b == 'C' else int(b))+1)*0x10000]
    eo, ed = entries('ours'), entries('dev')
    tok_d = {k: norm(bank('dev', k[0]), k[1], 3000) for k in ed}
    K = 8
    pidx = collections.defaultdict(list); gidx = collections.defaultdict(set)
    for k, t in tok_d.items():
        if len(t) >= 4: pidx[hashlib.md5(repr(t[:K]).encode()).hexdigest()].append(k)
        for i in range(len(t) - 3): gidx[tuple(t[i:i+4])].add(k)
    names = {}
    for f in ('names_ours.tsv', 'names_ours_b.tsv'):
        if os.path.exists(f'{H}/{f}'):
            for l in list(open(f'{H}/{f}'))[1:]:
                p = l.split('\t'); names.setdefault((p[0], int(p[1], 16)), p[2])
    names.update(MANUAL)
    used = set(); out = []
    order = sorted(eo, key=lambda k: (k not in names, -eo[k]))
    for k in order:
        t = norm(bank('ours', k[0]), k[1], 3000)
        if len(t) < 6: continue
        best = None
        for c in pidx.get(hashlib.md5(repr(t[:K]).encode()).hexdigest(), []):
            if c in used: continue
            if tok_d[c] == t: best = (c, 'exact', 1.0); break
            r = difflib.SequenceMatcher(None, tok_d[c], t, autojunk=False).ratio()
            if r >= 0.85 and (best is None or r > best[2]): best = (c, 'prefix', r)
        if best is None and k in names:
            cnt = collections.Counter()
            for g in {tuple(t[i:i+4]) for i in range(len(t) - 3)}:
                s = gidx.get(g)
                if s and len(s) < 40:
                    for e in s: cnt[e] += 1
            for c, _ in cnt.most_common(8):
                if c in used or not (0.5 < len(tok_d[c]) / len(t) < 2): continue
                r = difflib.SequenceMatcher(None, tok_d[c], t, autojunk=False).ratio()
                if r >= 0.7 and (best is None or r > best[2]): best = (c, 'ngram', r)
        if best:
            used.add(best[0])
            out.append((k[0], k[1], best[0][0], best[0][1], best[1], round(best[2], 3), len(t), names.get(k, '')))
    with open(f'{H}/map_ours_dev.tsv', 'w') as fo:
        fo.write('ours_bank\tours_addr\tdev_bank\tdev_addr\tmethod\tratio\tn_instr\tname\n')
        for r in sorted(out, key=lambda r: (r[0], r[1])):
            fo.write('%s\t%04X\t%s\t%04X\t%s\t%s\t%d\t%s\n' % r)
    c = collections.Counter(r[4] for r in out)
    print('ours funcs', len(eo), 'dev funcs', len(ed), 'mapped', len(out), dict(c))
    for k, n in MANUAL.items():
        m = [r for r in out if (r[0], r[1]) == k]
        print('%-40s ours %s:%04X -> %s' % (n, k[0], k[1], ('dev %s:%04X (%s %.2f)' % (m[0][2], m[0][3], m[0][4], m[0][5])) if m else 'NOT FOUND'))


if __name__ == '__main__':
    main()
