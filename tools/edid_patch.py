#!/usr/bin/env python3
"""Build a patched EDID for the PCB800869 (RL6492) board from a flash dump. Writes files only, never the device.

Both EDIDs live in code bank 2 (HDMI at flash 0x25959, Type-C at 0x25859, 256 bytes each) and are copied
to the EDID SRAM at boot (2:F540/2:F555). Firmware has no code checksum (only NVRAM items carry one).

Changes (defaults fit the LG LP097QX1 9.7" 4:3 panel, 2048x1536, 96 um pixel pitch):
  - physical size 20x15 cm, DTD image size 197x147 mm (datasheet active area 196.608 x 147.456 mm) (was 60x34 cm / 597x336 mm, a 16:9 value)
  - monitor name descriptor (default LP097QX1)
  - range limits V 23-60 Hz, H 15-95 kHz, pixel clock 200 MHz (measured: the panel clock limit is about 216 MHz,
    2128 x output lines x Hz; above 60 Hz only the native mode fits, scaled 1080p / 1600x1200 fail at 64 Hz)
  - timings outside that V range removed: established, standard and CTA VICs; the CTA block is rebuilt
  - preferred DTD = the tested native timing 2048x1536@60, 197.27 MHz (H total 2128, V total 1545)
  - standard timing "1200x960 5:4" (vendor typo) -> 1280x960@60 (4:3)
  - first CTA DTD (plain 1080p60, also listed as VIC 16) -> 1080p60 with a long vertical blank (V total 1500,
    198 MHz), so the Auto aspect can letterbox 16:9 (see docs/aspect-ratio.md)
  - HDMI VSDB max TMDS 305 -> 225 MHz (the link locked at 227 MHz in tests; the picture limit is the panel clock)
  - HDMI VSDB deep colour flags cleared (the panel is 8-bit; sources then send 8-bit RGB/YCbCr)
  - CTA audio and speaker blocks are kept as they are in the input EDID (the manifest's audio feature removes them separately)
  - checksums at +127 and +255 recomputed

usage: edid_patch.py --dump FLASH.bin [--out DIR] [--name TXT] [--vmin HZ] [--vmax HZ] [--no-tall]
       (FLASH.bin = your own 1 MB dump, e.g. from rtd_isp_read.py; the offsets are for the
        PCB800869 board firmware analysed here: check them against your dump first)
"""
import argparse, contextlib, hashlib, io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import edid_decode as edid_full  # noqa: E402

COPIES = {'hdmi': 0x25959, 'typec': 0x25859}
SECTOR = 0x25000
EST_HZ = [70, 88, 60, 67, 72, 75, 56, 60, 72, 75, 75, 87, 60, 70, 75, 75]
VIC_HZ = {1: 60, 2: 60, 3: 60, 4: 60, 5: 60, 6: 60, 7: 60, 16: 60, 17: 50, 18: 50, 19: 50, 20: 50, 21: 50,
          22: 50, 31: 50, 32: 24, 33: 25, 34: 30}


def descriptors(e):
    return [o for o in range(54, 126, 18)]


def make_dtd(pclk10k, ha, hfp, hsw, hbp, va, vfp, vsw, vbp, flags, hmm, vmm):
    hb, vb = hfp + hsw + hbp, vfp + vsw + vbp
    b = bytearray(18)
    b[0:2] = pclk10k.to_bytes(2, 'little')
    b[2], b[3], b[4] = ha & 0xFF, hb & 0xFF, (ha >> 8) << 4 | hb >> 8
    b[5], b[6], b[7] = va & 0xFF, vb & 0xFF, (va >> 8) << 4 | vb >> 8
    b[8], b[9], b[10] = hfp & 0xFF, hsw & 0xFF, (vfp & 15) << 4 | (vsw & 15)
    b[11] = (hfp >> 8) << 6 | (hsw >> 8) << 4 | (vfp >> 4) << 2 | vsw >> 4
    set_size(b, hmm, vmm); b[17] = flags
    return b


NATIVE60 = dict(pclk10k=19727, ha=2048, hfp=16, hsw=32, hbp=32, va=1536, vfp=3, vsw=5, vbp=1, flags=0x1A)
TALL1080 = dict(pclk10k=19800, ha=1920, hfp=88, hsw=44, hbp=148, va=1080, vfp=3, vsw=5, vbp=412, flags=0x1E)


def set_size(dtd, hmm, vmm):
    dtd[12] = hmm & 0xFF; dtd[13] = vmm & 0xFF; dtd[14] = (hmm >> 8 & 0xF) << 4 | (vmm >> 8 & 0xF)


def patch(e, a, log):
    e = bytearray(e)
    log.append('size %dx%d cm -> %dx%d cm' % (e[21], e[22], a.hcm, a.vcm))
    e[21], e[22] = a.hcm, a.vcm
    for o in descriptors(e):
        b = e[o:o + 18]
        if (b[0] or b[1]) and o == 54:
            e[o:o + 18] = make_dtd(hmm=a.hmm, vmm=a.vmm, **NATIVE60)
            log.append('preferred DTD -> 2048x1536@60 197.27 MHz (H total 2128, V total 1545)')
        elif b[0] or b[1]:
            set_size(b, a.hmm, a.vmm); e[o:o + 18] = b
        elif b[3] == 0xFC:
            old = bytes(b[5:18]).split(b'\n')[0].decode('latin1')
            nm = a.name.encode('ascii')[:13]
            b[5:18] = (nm + b'\n' + b' ' * 13)[:13]; e[o:o + 18] = b
            log.append('name %r -> %r' % (old, nm.decode()))
        elif b[3] == 0xFD:
            log.append('range V %d-%d Hz, H %d-%d kHz, %d MHz -> V %d-%d Hz, H %d-%d kHz, %d MHz'
                       % (b[5], b[6], b[7], b[8], b[9] * 10, a.vmin, a.vmax, a.hmin, a.hmax, a.pclk))
            b[5], b[6], b[7], b[8], b[9] = a.vmin, a.vmax, a.hmin, a.hmax, a.pclk // 10; e[o:o + 18] = b
    ok = lambda hz: a.vmin <= hz <= a.vmax
    est = int.from_bytes(e[35:37], 'big')
    for i in range(16):
        if est >> (15 - i) & 1 and not ok(EST_HZ[i]):
            est &= ~(1 << (15 - i)); log.append('established %s removed' % edid_full.EST[i])
    e[35:37] = est.to_bytes(2, 'big')
    for i in range(38, 54, 2):
        if e[i] == 1 and e[i + 1] == 1:
            continue
        if (e[i], e[i + 1]) == (0x77, 0x80):
            e[i], e[i + 1] = 0x81, 0x40; log.append('standard 1200x960@60 (5:4, vendor typo) -> 1280x960@60')
            continue
        hz = (e[i + 1] & 63) + 60
        if not ok(hz):
            h = (e[i] + 31) * 8; ar = [(16, 10), (4, 3), (5, 4), (16, 9)][e[i + 1] >> 6]
            log.append('standard %dx%d@%d removed' % (h, h * ar[1] // ar[0], hz))
            e[i] = e[i + 1] = 1
    e[127] = (-sum(e[:127])) & 0xFF
    if e[126] and e[128] == 2:
        c = e[128:256]; d = c[2]; blocks = []; i = 4
        while i < d:
            ln = c[i] & 31; blk = bytearray(c[i:i + 1 + ln])
            if c[i] >> 5 == 2:
                keep = bytearray()
                for x in blk[1:]:
                    vic = x & 0x7F if (x & 0x7F) <= 64 else x
                    if vic in VIC_HZ and not ok(VIC_HZ[vic]):
                        log.append('CTA VIC %d %s removed' % (vic, edid_full.VIC.get(vic, '')))
                    else:
                        keep.append(x)
                blk = bytearray([2 << 5 | len(keep)]) + keep
            if c[i] >> 5 == 3 and bytes(blk[1:4]) == b'\x03\x0c\x00' and len(blk) >= 8:
                log.append('HDMI VSDB max TMDS %d -> %d MHz' % (blk[7] * 5, a.tmds)); blk[7] = a.tmds // 5
                if blk[6]:
                    log.append('HDMI VSDB deep colour flags %02X -> 00' % blk[6]); blk[6] = 0
            blocks.append(blk); i += 1 + ln
        dtds = []; o = d
        while o + 18 <= 127 and (c[o] or c[o + 1]):
            b = bytearray(c[o:o + 18]); set_size(b, a.hmm, a.vmm)
            if a.tall and not dtds and b[0:2] == (14850).to_bytes(2, 'little') and b[2] == 0x80 and b[5] == 0x38:
                b = make_dtd(hmm=a.hmm, vmm=a.vmm, **TALL1080)
                log.append('CTA DTD 1080p60 (VIC 16 kept) -> 1080p60 V total 1500, 198 MHz (letterbox-capable)')
            dtds.append(b); o += 18
        body = b''.join(blocks); nd = 4 + len(body)
        out = bytearray(c[:4]) + body + b''.join(dtds)
        assert len(out) <= 127, 'CTA block overflow'
        out += bytes(127 - len(out)); out[2] = nd
        out.append((-sum(out)) & 0xFF)
        e[128:256] = out
    return bytes(e)


def decode(blob):
    tmp = io.StringIO(); p = os.path.join(os.environ.get('TMPDIR', '/tmp'), 'edid_patch_%d.bin' % os.getpid())
    open(p, 'wb').write(blob)
    try:
        with contextlib.redirect_stdout(tmp):
            edid_full.main(p)
    finally:
        os.unlink(p)
    return tmp.getvalue()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--dump', required=True, help='your 1 MB flash dump')
    p.add_argument('--out', default='patch')
    p.add_argument('--name', default='LP097QX1')
    p.add_argument('--vmin', type=int, default=23)
    p.add_argument('--vmax', type=int, default=60)
    p.add_argument('--hmin', type=int, default=15); p.add_argument('--hmax', type=int, default=95)
    p.add_argument('--pclk', type=int, default=200, help='range limit max pixel clock, MHz (multiple of 10)')
    p.add_argument('--tmds', type=int, default=225, help='HDMI VSDB max TMDS clock, MHz (multiple of 5)')
    p.add_argument('--no-tall', dest='tall', action='store_false', help='keep the plain 1080p60 CTA DTD')
    p.add_argument('--hcm', type=int, default=20); p.add_argument('--vcm', type=int, default=15)
    p.add_argument('--hmm', type=int, default=197); p.add_argument('--vmm', type=int, default=147)
    a = p.parse_args()
    flash = open(a.dump, 'rb').read()
    os.makedirs(a.out, exist_ok=True)
    new = bytearray(flash); rep = []
    for k, off in COPIES.items():
        e = flash[off:off + 256]
        if not (e[:8] == bytes.fromhex('00ffffffffffff00') and sum(e[:128]) % 256 == 0 and sum(e[128:]) % 256 == 0):
            sys.exit(f'no valid 256-byte EDID at 0x{off:05X}: different firmware build, find the offsets first')
        log = []; ne = patch(e, a, log)
        assert sum(ne[:128]) % 256 == 0 and sum(ne[128:]) % 256 == 0
        new[off:off + 256] = ne
        open(f'{a.out}/edid_{k}_orig.bin', 'wb').write(e)
        open(f'{a.out}/edid_{k}_new.bin', 'wb').write(ne)
        diff = [i for i in range(256) if e[i] != ne[i]]
        rep += [f'#### {k} copy, flash 0x{off:05X}', 'changes:'] + ['  ' + l for l in log]
        rep += [f'changed bytes: {len(diff)}', '--- before', decode(e), '--- after', decode(ne)]
        rep += ['hex diff (offset: before -> after):'] + ['  +%3d: %02x -> %02x' % (i, e[i], ne[i]) for i in diff] + ['']
    sd = [i for i in range(len(flash)) if flash[i] != new[i]]
    inside = lambda i: any(o <= i < o + 256 for o in COPIES.values())
    assert all(inside(i) for i in sd) and all(SECTOR <= i < SECTOR + 0x1000 for i in sd)
    open(f'{a.out}/sector_{SECTOR:05x}_orig.bin', 'wb').write(flash[SECTOR:SECTOR + 0x1000])
    open(f'{a.out}/sector_{SECTOR:05x}_new.bin', 'wb').write(new[SECTOR:SECTOR + 0x1000])
    open(f'{a.out}/flash_edid_patched_NOT_FLASHED.bin', 'wb').write(new)
    sums = {n: hashlib.sha256(b).hexdigest() for n, b in (('dump', flash), ('patched', bytes(new)),
            ('sector_orig', flash[SECTOR:SECTOR + 0x1000]), ('sector_new', bytes(new[SECTOR:SECTOR + 0x1000])))}
    rep += [f'flash bytes changed: {len(sd)}, all inside sector 0x{SECTOR:05X}-0x{SECTOR + 0xFFF:05X} and the two EDIDs',
            'sha256:'] + ['  %-12s %s' % kv for kv in sums.items()]
    open(f'{a.out}/edid_compare.txt', 'w').write('\n'.join(rep) + '\n')
    print('\n'.join(rep))


if __name__ == '__main__':
    main()
