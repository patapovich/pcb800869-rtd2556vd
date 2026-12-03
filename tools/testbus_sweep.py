#!/usr/bin/env python3
"""Search the scaler test bus for the PWM0 output on pin 79 (MCU held in ISP mode; PWM hardware keeps running).
Phase 1: PWM0 duty FF4A = 0x40, sweep TEST_MODE x TESTOUT_SEL0, sample the pin (FE23 read = pin level).
Phase 2: candidates (10..40 % high) re-measured at FF4A 0x40 and 0xC0; a PWM follows the duty.
Everything is restored and the MCU is resumed (reset) at the end."""
import sys, time
from rtd_isp_read import Bus, enter_isp, resume
from rtd_isp_write import sreg_read, sreg_write

MODES = range(int(sys.argv[1], 16), int(sys.argv[2], 16)) if len(sys.argv) > 2 else range(0x00, 0x20)
N1 = 32

def page(b, p): sreg_write(b, 0x9F, p)
def rd(b, p, r): page(b, p); return sreg_read(b, r)
def wr(b, p, r, v): page(b, p); sreg_write(b, r, v)
def prd(b, a, i): page(b, 0); sreg_write(b, a, i); return sreg_read(b, a + 1)
def pwr(b, a, i, v): page(b, 0); sreg_write(b, a, i); sreg_write(b, a + 1, v)

def sample(b, n):
    page(b, 0xFE); hi = 0
    for _ in range(n): hi += sreg_read(b, 0x23) & 1
    return hi

b = Bus(2); enter_isp(b)
try:
    pg = sreg_read(b, 0x9F)
    save_ps = rd(b, 0x10, 0x33); save_fe = rd(b, 0xFE, 0x23); save_dd = prd(b, 0x2A, 0x48)
    save_tm = {i: prd(b, 0x8D, i) for i in (0x00, 0x01, 0x20)}
    save_4a = b.r(0x4A)[0]; save_48 = b.r(0x48)[0]
    print('saved pinshare %02X DT %02X TM %s FF48 %02X FF4A %02X' % (save_ps, save_dd, save_tm, save_48, save_4a), flush=True)
    try:
        b.w(0x48, save_48 | 0x01); b.w(0x4A, 0x40)
        pwr(b, 0x2A, 0x48, 0x0A); pwr(b, 0x8D, 0x01, 0x81); wr(b, 0x10, 0x33, 0x04)
        cands = []; t0 = time.time()
        for mode in MODES:
            pwr(b, 0x8D, 0x00, mode)
            for sel in range(256):
                pwr(b, 0x8D, 0x20, sel)
                hi = sample(b, N1)
                if 3 <= hi <= 13: cands.append((mode, sel, hi))
            print('%s mode %02X done (%d candidates so far, %.0f s)' % (time.strftime('%H:%M:%S'), mode, len(cands), time.time() - t0), flush=True)
        print('phase 2: %d candidates' % len(cands), flush=True)
        for mode, sel, hi in cands:
            pwr(b, 0x8D, 0x00, mode); pwr(b, 0x8D, 0x20, sel)
            r = []
            for d in (0x40, 0xC0, 0x40):
                b.w(0x4A, d); time.sleep(0.01); r.append(sample(b, 200))
            flag = '  <== follows duty' if r[1] > r[0] + 60 and r[1] > r[2] + 60 else ''
            print('  mode %02X sel %02X: 25%%->%d/200 75%%->%d/200 25%%->%d/200%s' % (mode, sel, r[0], r[1], r[2], flag), flush=True)
    finally:
        b.w(0x4A, save_4a); b.w(0x48, save_48)
        wr(b, 0x10, 0x33, save_ps); wr(b, 0xFE, 0x23, save_fe)
        for i, v in save_tm.items(): pwr(b, 0x8D, i, v)
        pwr(b, 0x2A, 0x48, save_dd); page(b, pg)
        print('restored', flush=True)
finally:
    resume(b)
