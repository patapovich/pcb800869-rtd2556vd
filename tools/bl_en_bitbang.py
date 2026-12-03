#!/usr/bin/env python3
"""Does the backlight boost dim with PWM on its EN pin? Bit-bang BL_EN (MCU GPIO FE23, pin 79,
0 = light on) from the Pi over DDC ISP while the MCU is held in ISP mode.
usage: bl_en_bitbang.py FREQ:DUTY:SECONDS [...]   (DUTY = on-fraction 0..1)
Restores FE23 and resumes (MCU reset) at the end."""
import sys, time
from rtd_isp_read import Bus, enter_isp, resume
from rtd_isp_write import sreg_read, sreg_write

steps = [tuple(float(x) for x in a.split(":")) for a in sys.argv[1:]]
b = Bus(2); enter_isp(b)


def bl(on):
    b.w(0xF4, 0x23); b.w(0xF5, 0x00 if on else 0x01)


try:
    page = sreg_read(b, 0x9F); sreg_write(b, 0x9F, 0xFE)
    old = sreg_read(b, 0x23)
    t = time.perf_counter()
    for _ in range(50):
        bl(True)
    print("one FE23 write = %.2f ms" % ((time.perf_counter() - t) / 50 * 1000), flush=True)
    for freq, duty, sec in steps:
        print("%s %4.0f Hz  on %3.0f %%" % (time.strftime("%H:%M:%S"), freq, duty * 100), flush=True)
        end = time.perf_counter() + sec
        if duty >= 1 or duty <= 0:
            bl(duty >= 1)
            time.sleep(sec)
            continue
        period = 1.0 / freq; ton = period * duty; nxt = time.perf_counter(); n = 0
        while nxt < end:
            bl(True); t_off = nxt + ton
            while time.perf_counter() < t_off:
                pass
            bl(False); nxt += period; n += 1
            while time.perf_counter() < nxt:
                pass
        print("          %d periods" % n, flush=True)
    sreg_write(b, 0x23, old); sreg_write(b, 0x9F, page)
finally:
    resume(b)
print("%s resumed" % time.strftime("%H:%M:%S"))
