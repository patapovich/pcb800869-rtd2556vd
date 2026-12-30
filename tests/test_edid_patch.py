"""Tests for tools/edid_patch.py on a synthetic EDID with CTA audio and an HDMI VSDB."""
import argparse, os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
import edid_patch as E


def make_edid():
    e = bytearray(256)
    e[0:8] = bytes.fromhex('00ffffffffffff00')
    e[18], e[19] = 1, 3                 # EDID 1.3
    e[20] = 0x80                        # digital input
    e[21], e[22] = 60, 34               # wrong 16:9 size
    e[23] = 0x78
    e[24] = 0xEE
    e[35:37] = b'\x00\x00'
    e[38:54] = b'\x01\x01' * 8
    # preferred DTD (placeholder, replaced by patch)
    e[54:72] = bytes([0x40, 0x1F]) + bytes(16)
    # monitor name
    e[72:90] = b'\x00\x00\x00\xfc\x00' + (b'HDMI\n' + b' ' * 8)
    # range limits
    e[90:108] = b'\x00\x00\x00\xfd\x00' + bytes([56, 86, 30, 113, 30, 0, 0, 0, 0, 0, 0, 0, 0])
    # dummy serial descriptor
    e[108:126] = b'\x00\x00\x00\xfe\x00' + (b'TEST\n' + b' ' * 8)
    e[126] = 1
    e[127] = (-sum(e[:128])) & 0xFF
    c = bytearray(128)
    c[0], c[1], c[3] = 2, 3, 0xF1       # CTA revision 3, basic audio + Y444/Y422
    blocks = [
        bytes([(1 << 5) | 3, 0x09, 0x07, 0x07]),                  # audio LPCM
        bytes([(4 << 5) | 3, 0x01, 0x00, 0x00]),                  # speaker allocation
        bytes([(2 << 5) | 1, 16]),                                # video VIC 16
        bytes([(3 << 5) | 7, 0x03, 0x0C, 0x00, 0x10, 0x00, 0x38, 0x3D]),  # HDMI VSDB, deep colour, 305 MHz
    ]
    body = b''.join(blocks)
    c[2] = 4 + len(body)
    c[4:4 + len(body)] = body
    c[127] = (-sum(c)) & 0xFF
    e[128:256] = c
    assert sum(e[:128]) % 256 == 0 and sum(e[128:]) % 256 == 0
    return bytes(e)


class EdidPatch(unittest.TestCase):
    def test_patch_keeps_audio_clears_deep_colour_and_updates_timing(self):
        e = make_edid()
        a = argparse.Namespace(hcm=20, vcm=15, hmm=197, vmm=147, name='LTN097QL01',
                               vmin=23, vmax=60, hmin=15, hmax=95, pclk=200, tmds=225, tall=True)
        log = []
        ne = E.patch(e, a, log)
        self.assertEqual(sum(ne[:128]) % 256, 0)
        self.assertEqual(sum(ne[128:]) % 256, 0)
        self.assertEqual((ne[21], ne[22]), (20, 15))
        self.assertEqual(ne[54:56], (19727).to_bytes(2, 'little'))       # 197.27 MHz preferred DTD
        self.assertIn(b'LTN097QL01', ne)
        self.assertEqual((ne[90 + 5], ne[90 + 6], ne[90 + 7], ne[90 + 8], ne[90 + 9]), (23, 60, 15, 95, 20))
        # audio and speaker blocks are still present
        self.assertIn(b'\x23\x09\x07\x07', bytes(ne[128:]))
        self.assertIn(b'\x83\x01\x00\x00', bytes(ne[128:]))
        # HDMI VSDB: deep colour cleared, max TMDS 225 MHz
        self.assertIn(b'\x03\x0c\x00\x10\x00\x00\x2d', bytes(ne[128:]))
        self.assertTrue(any('deep colour' in line for line in log))


if __name__ == '__main__':
    unittest.main()
