#!/usr/bin/env python3
"""Read the eDP panel's DPCD through the scaler's DPTX1 AUX controller (page 0x9D) over DDC ISP.
Native AUX reads only (command 0x9x); the MCU is halted in ISP mode meanwhile. Sequence from the
Realtek SDK ScalerDisplayDPTx1AuxRead. usage: rtd_isp_dpcd.py ADDR LEN [ADDR LEN ...]"""
import sys, time
from rtd_isp_read import Bus, enter_isp, resume
from rtd_isp_write import sreg_read, sreg_write


def setbit(b, reg, andmask, orval):
    sreg_write(b, reg, (sreg_read(b, reg) & andmask) | orval)


def aux_read(b, addr, n):
    setbit(b, 0xA3, ~(0x80 | 0x20) & 0xFF, 0x20)        # FW handle mode, not address-only
    setbit(b, 0xB0, ~0xF8 & 0xFF, 0xA0)                 # timeout HW retry
    sreg_write(b, 0xB1, 0x3F)                           # clear flags
    setbit(b, 0xAB, ~0x03 & 0xFF, 0x03)                 # reset FIFO
    sreg_write(b, 0xA4, 0x90 | (addr >> 16 & 0x0F))
    sreg_write(b, 0xA5, addr >> 8 & 0xFF)
    sreg_write(b, 0xA6, addr & 0xFF)
    sreg_write(b, 0xA7, n - 1)
    setbit(b, 0xA3, 0xFE, 0x00)
    setbit(b, 0xA3, 0xFE, 0x01)                         # start
    for _ in range(100):
        time.sleep(0.002)
        ev = sreg_read(b, 0xB1)
        if ev & 0x20:
            if ev & 0x04 or sreg_read(b, 0xA9) & 0x30:
                raise RuntimeError('AUX NACK/error (B1=%02X A9=%02X)' % (ev, sreg_read(b, 0xA9)))
            cnt = sreg_read(b, 0xAE) & 0x1F
            data = bytes(sreg_read(b, 0xAA) for _ in range(cnt))
            setbit(b, 0xB0, ~0xF8 & 0xFF, 0x00); sreg_write(b, 0xB1, 0x3F); setbit(b, 0xAB, ~0x03 & 0xFF, 0x03)
            return data
        if ev & 0x02:
            raise RuntimeError('AUX retries exhausted')
    raise RuntimeError('AUX timeout')


def main():
    args = [int(x, 0) for x in sys.argv[1:]] or [0x000, 16, 0x100, 8]
    b = Bus(2)
    enter_isp(b)
    try:
        page = sreg_read(b, 0x9F)
        sreg_write(b, 0x9F, 0x9D)
        try:
            for addr, n in zip(args[::2], args[1::2]):
                print('DPCD %05X: %s' % (addr, aux_read(b, addr, n).hex(' ')))
        finally:
            sreg_write(b, 0x9F, page)
    finally:
        resume(b)


if __name__ == '__main__':
    main()
