#!/usr/bin/env python3
"""Embedded-memory presence test for a Realtek RL6492 scaler over DDC ISP (I2C 0x4A).

Programs MPLL and the page-4 memory controller like the Realtek SDK (ScalerPLLSetMPLLFreq,
ScalerDDR1PowerControl, ScalerDDR1SystemInitial, ScalerDDR1McuReadWriteCheck, RX IEN phase sweep) through
the indirect scaler port while the MCU is held in ISP mode, then powers everything down again and writes the
saved register values back. Nothing is written to the SPI flash.

A pass (pattern read back from memory after the FIFO was cleared) proves memory exists. A fail is not proof
of absence (phase / timing), but every read is reported.

usage: rtd_isp_memtest.py ddr1
"""
import sys, time
from rtd_isp_read import Bus, enter_isp, resume
from rtd_isp_write import sreg_read, sreg_write

PATTERN = bytes([0x33, 0x33, 0x55, 0x55, 0xAA, 0xAA, 0xCC, 0xCC, 0x22, 0x22, 0x44, 0x44, 0x88, 0x88, 0xBB, 0xBB])
PATTERN2 = bytes([0xA5, 0x5A, 0x0F, 0xF0, 0x12, 0x34, 0x56, 0x78, 0x9A, 0xBC, 0xDE, 0xF1, 0x81, 0x42, 0x24, 0x18])


class Regs:
    def __init__(self, b):
        self.b = b; self.page = None

    def sel(self, page):
        if page != self.page:
            sreg_write(self.b, 0x9F, page); self.page = page

    def rd(self, page, reg):
        self.sel(page); return sreg_read(self.b, reg)

    def wr(self, page, reg, val):
        self.sel(page); sreg_write(self.b, reg, val & 0xFF)

    def bits(self, page, reg, andmask, orval):
        self.wr(page, reg, (self.rd(page, reg) & andmask) | orval)


def mpll_220(r):
    P = 0x00
    r.bits(P, 0xF8, 0xFE, 0x01)            # power down
    r.bits(P, 0xFC, 0xFE, 0x01)            # DDS spread spectrum output
    r.bits(P, 0xF9, 0xFE, 0x01)            # phase swallow path 1
    r.bits(P, 0xF8, 0xEF, 0x00)            # freq up
    r.bits(P, 0xFE, 0xFB, 0x04)            # disable auto edge
    # ulFreq 220000 kHz: Mcode = 220000*8*2*2*16/(14318*17) = 462; VCO 440000 < 450000 -> band 1, out div 8
    mcode = (462 + 4) // 8                 # 58
    r.bits(P, 0xF9, 0x03, (1 << 6) | 0x20)
    r.wr(P, 0xF5, mcode - 2)
    r.wr(P, 0xF6, 0x00)
    icp = (mcode * 700 * 628 * 20 // 1340 // ((7 + (r.rd(P, 0xF7) >> 5) * 2) * 100) + 25) // 50
    icp -= 1 if icp else 0
    r.wr(P, 0xF7, 0x78 | (icp & 7))
    r.bits(P, 0xF8, 0xFD, 0x00)            # VCORSTB normal
    r.bits(P, 0xF8, ~(0x40 | 0x20 | 0x08 | 0x01) & 0xFF, 0x08)   # power up
    time.sleep(0.001)
    r.bits(P, 0xF8, 0xDF, 0x20); time.sleep(0.001); r.bits(P, 0xF8, 0xDF, 0x00)   # reset PFD/LPF
    fout = 14318000 // 1 // 2 * mcode // 2
    off = ((220000 * 1000 - fout) // (fout >> 15)) & 0x0FFF
    r.bits(P, 0xFA, 0xF0, (off >> 8) & 0x0F)
    r.wr(P, 0xFB, off & 0xFF)
    r.bits(P, 0xFC, ~(0x04 | 0x01) & 0xFF, 0x05)
    time.sleep(0.005)
    return mcode, icp, off, fout


def mclk_reset(r):
    r.bits(4, 0xA8, 0x7F, 0x80); time.sleep(0.001); r.bits(4, 0xA8, 0x7F, 0x00)


def ddr1_on(r):
    mclk_reset(r)
    # ScalerDDR1PowerEnable(ON)
    r.bits(4, 0x00, 0xBF, 0x40); r.bits(4, 0x00, 0xFE, 0x00); r.bits(4, 0x00, 0xFD, 0x00)
    r.bits(4, 0x00, 0xEF, 0x00); r.bits(4, 0x00, 0xFB, 0x00); r.bits(4, 0x00, 0xF7, 0x00)
    r.bits(4, 0x00, 0xDF, 0x20)
    r.bits(4, 0xA6, 0xFD, 0x00); r.bits(4, 0xB7, 0xCF, 0x00); time.sleep(0.001); r.bits(4, 0xB7, 0x7F, 0x00)
    # ScalerDDR1SystemInitial
    for reg, val in zip(range(0x01, 0x0C), (0x80, 0x55, 0x50, 0x00, 0x55, 0x00, 0x55, 0x00, 0x55, 0x00, 0x55)):
        r.wr(4, reg, val)
    r.bits(4, 0xA1, 0xC0, 0x1B)
    r.bits(4, 0xA2, 0x11, 0x66)
    r.wr(4, 0xA3, 0x0D)
    r.bits(4, 0xA4, 0xF0, 0x03)
    r.bits(4, 0xA5, 0x18, 0x42); r.wr(4, 0xBD, 0x02)          # DDR1MemoryType
    r.bits(4, 0xA6, 0x7F, 0x00)
    r.wr(4, 0xA7, 0x0D)
    r.wr(4, 0xAA, 0xFF); r.wr(4, 0xAB, 0x20)                    # token ring, MCU calibration mode
    r.bits(4, 0xA4, 0xEF, 0x10); r.bits(4, 0xA4, 0xEF, 0x00); time.sleep(0.001); mclk_reset(r)   # ControlReset
    for _ in range(50):
        if r.rd(4, 0xB5) & 0x01:
            return True
        time.sleep(0.001)
    return False


def cmd_wait(r):
    for _ in range(50):
        if not (r.rd(4, 0xBB) & 0xE0):
            return True
        time.sleep(0.001)
    return False


def clear_fifo(r):
    r.wr(4, 0xBB, 0x00)
    for i in range(32):
        r.bits(4, 0xBB, 0xE0, i); r.wr(4, 0xBC, 0x00)


def rw_check(r, addr, pattern):
    r.wr(4, 0xB8, addr >> 16); r.wr(4, 0xB9, addr >> 8 & 0xFF); r.wr(4, 0xBA, addr & 0xFF)
    clear_fifo(r)
    r.wr(4, 0xBB, 0x00)
    for i, v in enumerate(pattern):
        r.bits(4, 0xBB, 0xE0, i); r.wr(4, 0xBC, v)
    r.bits(4, 0xBB, 0x1F, 0x80)
    wok = cmd_wait(r)
    clear_fifo(r)
    r.bits(4, 0xBB, 0x1F, 0xA0)
    rok = cmd_wait(r)
    r.wr(4, 0xBB, 0x00)
    got = bytes(r.rd(4, 0xBC) for _ in range(len(pattern)))
    return got == pattern, got, wok, rok


def main():
    b = Bus(2)
    enter_isp(b)
    r = Regs(b)
    page0 = sreg_read(b, 0x9F)
    save4 = {reg: r.rd(4, reg) for reg in list(range(0x00, 0x0C)) + list(range(0xA0, 0xD4))}
    save0 = {reg: r.rd(0, reg) for reg in range(0xF5, 0x100)}
    try:
        print('MPLL:', 'M=%d icp=%d offset=0x%03X fout=%d Hz' % mpll_220(r), 'regs', ' '.join('%02X' % r.rd(0, x) for x in range(0xF5, 0x100)))
        print('DDR1 control reset ready (B5 bit0):', ddr1_on(r))
        print('P4_00..0B:', ' '.join('%02X' % r.rd(4, x) for x in range(0x0C)))
        ok, got, wok, rok = rw_check(r, 0x000000, PATTERN)
        print('default phase: %s  write-done %s read-done %s  read %s' % ('PASS' if ok else 'fail', wok, rok, got.hex(' ')))
        passes = []
        seen = {}
        for ph in range(128):
            r.wr(4, 0xCF, ph)
            ok, got, wok, rok = rw_check(r, ((ph >> 6) << 16) | (((ph << 2) & 0xFC) << 8), PATTERN)
            seen.setdefault(got, []).append(ph)
            if ok:
                passes.append(ph)
        print('RX IEN sweep passes:', passes or 'none')
        for got, phs in sorted(seen.items(), key=lambda kv: -len(kv[1]))[:6]:
            print('  read %s  at %d phases (e.g. %s)' % (got.hex(' '), len(phs), phs[:6]))
        if passes:
            ph = passes[len(passes) // 2]
            r.wr(4, 0xCF, ph)
            a = rw_check(r, 0x001000, PATTERN2)
            bb = rw_check(r, 0x002000, PATTERN)
            print('confirm at phase %d: pattern2 %s, pattern1@2000 %s' % (ph, a[0], bb[0]))
            print('RESULT: MEMORY PRESENT' if a[0] and bb[0] else 'RESULT: inconclusive (unstable pass)')
        else:
            print('RESULT: no read-back in any RX IEN phase (memory not found; not a proof of absence)')
    finally:
        # ScalerDDR1PowerEnable(OFF), MPLL power down, then restore the saved register values
        try:
            r.bits(4, 0x00, 0xFD, 0x00); r.bits(4, 0x00, 0xEF, 0x00); r.bits(4, 0x00, 0xFB, 0x00)
            r.bits(4, 0x00, 0xF7, 0x00); r.bits(4, 0x00, 0xDF, 0x20); r.bits(4, 0xB7, 0xCF, 0x20)
            r.bits(4, 0xB7, 0x7F, 0x80); r.bits(4, 0xA6, 0xFD, 0x02); r.bits(4, 0x00, 0xFD, 0x02)
            r.bits(4, 0x00, 0xEF, 0x10); r.bits(4, 0x00, 0xFB, 0x04); r.bits(4, 0x00, 0xF7, 0x08)
            r.bits(4, 0x00, 0xDF, 0x00); r.bits(0, 0xF8, 0xFE, 0x01)
            for reg, v in save4.items():
                r.wr(4, reg, v)
            for reg, v in save0.items():
                r.wr(0, reg, v)
            print('restored: P4_00=%02X P4_01=%02X P0_F8=%02X' % (r.rd(4, 0x00), r.rd(4, 0x01), r.rd(0, 0xF8)))
        finally:
            sreg_write(b, 0x9F, page0)
            resume(b)


if __name__ == '__main__':
    main()
