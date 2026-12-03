#!/usr/bin/env python3
"""Split a Keil BL51 code-banked RTD scaler image into per-bank Ghidra inputs.

Writes banks/<img>_b<N>.bin (the 64 KB flash window of bank N; every bank carries its own
copy of the common area) and banks/<img>_b<N>.entries (hex entry points for Seed.java:
the 8051 interrupt vectors plus every banked function reached through a ?B_BANKn stub).

Images and their layout (CFG in xref.py): ours = vendor PCB800869 file, dev = board dump
(first 9 banks), lbi = Laser Bear file. Put <img>.bin next to this script first, e.g.
    head -c $((9*65536)) my_flash_dump.bin > dev.bin

usage: split_banks.py IMG [IMG ...]
"""
import os, sys
from xref import CFG, stubs

H = os.path.dirname(os.path.abspath(__file__))
VECTORS = [0x0000] + [0x0003 + 8 * i for i in range(15)]


def main():
    os.makedirs(f'{H}/banks', exist_ok=True)
    for img in sys.argv[1:] or ['dev']:
        nb, ca, _ = CFG[img]
        data = open(f'{H}/{img}.bin', 'rb').read()
        st = stubs(img)
        for b in range(nb):
            blob = data[b * 0x10000:(b + 1) * 0x10000]
            open(f'{H}/banks/{img}_b{b}.bin', 'wb').write(blob)
            ents = sorted(set(VECTORS) | {t for (k, t) in st if k == b} | {s for s in st.values()})
            with open(f'{H}/banks/{img}_b{b}.entries', 'w') as fo:
                fo.writelines('%04x\n' % e for e in ents)
            print(f'{img} bank {b}: {len(ents)} entries')


if __name__ == '__main__':
    main()
