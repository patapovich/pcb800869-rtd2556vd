"""Decode a 256-byte EDID (base + CTA-861 extension) in enough detail to plan edits.

usage: edid_decode.py EDID.bin [...]
"""
import sys
VIC = {1:'640x480p60',2:'720x480p60',3:'720x480p60w',4:'1280x720p60',5:'1920x1080i60',16:'1920x1080p60',
       17:'720x576p50',18:'720x576p50w',19:'1280x720p50',20:'1920x1080i50',31:'1920x1080p50',32:'1920x1080p24',
       33:'1920x1080p25',34:'1920x1080p30',63:'1920x1080p120',64:'1920x1080p100',95:'3840x2160p30',97:'3840x2160p60'}
EST = ['720x400@70','720x400@88','640x480@60','640x480@67','640x480@72','640x480@75','800x600@56','800x600@60',
       '800x600@72','800x600@75','832x624@75','1024x768i@87','1024x768@60','1024x768@70','1024x768@75','1280x1024@75']

def dtd(b):
    pc = (b[0] | b[1] << 8) * 10
    ha = b[2] | (b[4] & 0xF0) << 4; hb = b[3] | (b[4] & 0x0F) << 8
    va = b[5] | (b[7] & 0xF0) << 4; vb = b[6] | (b[7] & 0x0F) << 8
    hfp = b[8] | (b[11] & 0xC0) << 2; hs = b[9] | (b[11] & 0x30) << 4
    vfp = b[10] >> 4 | (b[11] & 0x0C) << 2; vs = b[10] & 0xF | (b[11] & 3) << 4
    ht, vt = ha + hb, va + vb
    return ('%dx%d @ %.2f Hz  pclk %.2f MHz  H tot %d (fp %d sync %d bp %d)  V tot %d (fp %d sync %d bp %d)  hfreq %.2f kHz flags %02x'
            % (ha, va, pc * 1000 / (ht * vt), pc / 1000, ht, hfp, hs, hb - hfp - hs, vt, vfp, vs, vb - vfp - vs, pc / ht, b[17]))

def desc(b):
    if b[0] or b[1]:
        return 'DTD ' + dtd(b)
    t = b[3]
    if t == 0xFC: return 'Name: ' + b[5:18].split(b'\n')[0].decode('latin1')
    if t == 0xFF: return 'Serial: ' + b[5:18].split(b'\n')[0].decode('latin1')
    if t == 0xFE: return 'Text: ' + b[5:18].split(b'\n')[0].decode('latin1')
    if t == 0xFD:
        return 'Range limits: V %d-%d Hz, H %d-%d kHz, max pclk %d MHz, type %02x' % (b[5], b[6], b[7], b[8], b[9] * 10, b[10])
    return 'descriptor type %02x %s' % (t, b.hex())

def main(fn):
    e = open(fn, 'rb').read()
    v = e[8] << 8 | e[9]
    print('Mfg %s product %04X serial %08X week %d year %d ver %d.%d' % (
        ''.join(chr((v >> s & 31) + 64) for s in (10, 5, 0)), e[10] | e[11] << 8,
        int.from_bytes(e[12:16], 'little'), e[16], e[17] + 1990, e[18], e[19]))
    print('input %02x  size %dx%d cm  features %02x' % (e[20], e[21], e[22], e[24]))
    est = int.from_bytes(e[35:37], 'big')
    print('established:', ', '.join(EST[i] for i in range(16) if est >> (15 - i) & 1))
    st = []
    for i in range(38, 54, 2):
        if e[i] == 1 and e[i + 1] == 1: continue
        h = (e[i] + 31) * 8; ar = [(16, 10), (4, 3), (5, 4), (16, 9)][e[i + 1] >> 6]
        st.append('%dx%d@%d' % (h, h * ar[1] // ar[0], (e[i + 1] & 63) + 60))
    print('standard:', ', '.join(st) or '-')
    for i in range(54, 126, 18):
        print('  ', desc(e[i:i + 18]))
    print('extensions', e[126])
    if e[126] and len(e) >= 256 and e[128] == 2:
        c = e[128:256]; d = c[2]
        print('CTA rev %d  flags %02x (underscan %d audio %d 444 %d 422 %d)  DTD offset %d' % (
            c[1], c[3], c[3] >> 7 & 1, c[3] >> 6 & 1, c[3] >> 5 & 1, c[3] >> 4 & 1, d))
        i = 4
        while i < d:
            tag, ln = c[i] >> 5, c[i] & 31; blk = c[i + 1:i + 1 + ln]
            if tag == 2:
                print('  video:', ', '.join(('*' if x & 0x80 and (x & 0x7f) <= 64 else '') + VIC.get(x & 0x7F if (x & 0x7f) <= 64 else x, 'VIC%d' % x) for x in blk))
            elif tag == 1:
                print('  audio:', blk.hex(' '))
            elif tag == 4:
                print('  speaker:', blk.hex(' '))
            elif tag == 3:
                oui = blk[2] << 16 | blk[1] << 8 | blk[0]
                nm = {0x000C03: 'HDMI 1.x VSDB', 0xC45DD8: 'HDMI Forum VSDB', 0x00001A: 'AMD FreeSync'}.get(oui, 'OUI %06X' % oui)
                extra = ''
                if oui == 0x000C03 and ln >= 7: extra = ' max TMDS %d MHz' % (blk[6] * 5)
                if oui == 0x00001A and ln >= 7: extra = ' range %d-%d Hz' % (blk[5], blk[6])
                print('  vendor: %s%s  [%s]' % (nm, extra, blk.hex(' ')))
            elif tag == 7:
                print('  extended tag %d: %s' % (blk[0], blk[1:].hex(' ')))
            else:
                print('  tag %d: %s' % (tag, blk.hex(' ')))
            i += 1 + ln
        while d + 18 <= 127 and (c[d] or c[d + 1]):
            print('  ', desc(c[d:d + 18])); d += 18

if __name__ == '__main__':
    for f in sys.argv[1:]:
        print('==', f); main(f)
