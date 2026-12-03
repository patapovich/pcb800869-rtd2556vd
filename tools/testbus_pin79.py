#!/usr/bin/env python3
"""Route the scaler test bus to pin 79 (BL_EN) while the MCU is held in ISP mode.
usage: testbus_pin79.py STEP_S MODE:SEL[:OUT] ...   (hex; OUT 0..3 = TEST4B_OUT0..3, default 0)
Sets D_DOMAIN_TESTOUT=0A, TEST_MODE=MODE, TEST_MODE_CTRL=81, TESTOUT_SELn=SEL, pin-share 1033 = 4+OUT; samples the
pin level (FE23 read) during each step; restores every register and resumes (MCU reset) at the end."""
import sys, time
from rtd_isp_read import Bus, enter_isp, resume
from rtd_isp_write import sreg_read, sreg_write

def page(b, p): sreg_write(b, 0x9F, p)
def rd(b, p, r): page(b, p); return sreg_read(b, r)
def wr(b, p, r, v): page(b, p); sreg_write(b, r, v)
def prd(b, a, i): page(b, 0); sreg_write(b, a, i); return sreg_read(b, a + 1)
def pwr(b, a, i, v): page(b, 0); sreg_write(b, a, i); sreg_write(b, a + 1, v)

hold = float(sys.argv[1])
steps = [[int(x, 16) for x in s.split(':')] for s in sys.argv[2:]]
b = Bus(2); enter_isp(b)
try:
    pg = sreg_read(b, 0x9F)
    save_ps = rd(b, 0x10, 0x33); save_fe = rd(b, 0xFE, 0x23)
    save_dd = prd(b, 0x2A, 0x48)
    save_tm = {i: prd(b, 0x8D, i) for i in (0x00, 0x01, 0x20, 0x21, 0x22, 0x23)}
    print('saved: pinshare %02X FE23 %02X DTESTOUT %02X TM %s' % (save_ps, save_fe, save_dd, ' '.join('%02X:%02X' % kv for kv in save_tm.items())), flush=True)
    try:
        for st in steps:
            mode, sel = st[0], st[1]; out = st[2] if len(st) > 2 else 0
            pwr(b, 0x2A, 0x48, 0x0A)
            pwr(b, 0x8D, 0x00, mode); pwr(b, 0x8D, 0x01, 0x81); pwr(b, 0x8D, 0x20 + out, sel)
            wr(b, 0x10, 0x33, 0x04 + out)
            t0 = time.time(); hi = n = 0
            while time.time() - t0 < hold:
                hi += rd(b, 0xFE, 0x23) & 1; n += 1
            print('%s MODE %02X SEL%d %02X: pin high %d/%d' % (time.strftime('%H:%M:%S'), mode, out, sel, hi, n), flush=True)
    finally:
        wr(b, 0x10, 0x33, save_ps); wr(b, 0xFE, 0x23, save_fe)
        for i, v in save_tm.items(): pwr(b, 0x8D, i, v)
        pwr(b, 0x2A, 0x48, save_dd); page(b, pg)
        print('restored', flush=True)
finally:
    resume(b)
