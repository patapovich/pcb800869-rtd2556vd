#!/usr/bin/env python3
"""Read-only dump of the scaler's display-timing registers over DDC ISP (I2C 0x4A).

Uses the indirect scaler port (F4 = register, F5 = data; 9F = page) while the MCU is held in ISP
mode. The page register and the display-format address port (P0_2A) are saved and restored.
  P0_28 VIDEO_DISPLAY_CONTROL (bit7 free run, bits 3/1/0 frame sync + enable)
  P0_2A/2B display format port: 00/01 DH total, 0B/0C DV total (watchdog), 10-13 V active, 30/31 fixed DV total
  P0_44/45 last line
"""
from rtd_isp_read import Bus, enter_isp, resume
from rtd_isp_write import sreg_read, sreg_write


def main():
    b = Bus(2)
    enter_isp(b)
    try:
        page = sreg_read(b, 0x9F)
        sreg_write(b, 0x9F, 0x00)
        idx = sreg_read(b, 0x2A)

        def dp(i):
            sreg_write(b, 0x2A, i)
            return sreg_read(b, 0x2B)

        w = lambda hi, lo: (dp(hi) << 8 | dp(lo))
        p28 = sreg_read(b, 0x28)
        print('P0_28 display control = %02X (%s)' % (p28, 'FREE RUN' if p28 & 0x80 else 'frame sync' if p28 & 0x08 else '?'))
        print('DH total   %d' % (w(0x00, 0x01) & 0x1FFF))
        print('DV total/WD %d' % (w(0x0B, 0x0C) & 0x1FFF))
        print('DV act     %d..%d' % (w(0x10, 0x11) & 0x1FFF, w(0x12, 0x13) & 0x1FFF))
        print('fixed DV   %d' % (w(0x30, 0x31) & 0x1FFF))
        print('last line  %02X %02X' % (sreg_read(b, 0x44), sreg_read(b, 0x45)))
        sreg_write(b, 0x2A, idx)
        sreg_write(b, 0x9F, page)
    finally:
        resume(b)


if __name__ == '__main__':
    main()
