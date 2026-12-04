#!/usr/bin/env python3
"""Read-only SPI-flash access to a Realtek RTD scaler over DDC ISP (I2C 0x4A) from Linux i2c-dev.

Written from the register semantics in the Realtek EMCU map (FF60 COMMON_INST_EN, FF61 COMMON_OP_CODE,
FF64-66 FLASH_PROG_ISP0-2, FF67-69 COMMON_INST_READ_PORT0-2, FF6A READ_OP_CODE, FF6F PROGRAM_INSTRUCTION,
FF70 PROGRAM_DATA_PORT, FFEE MCU_CLOCK_CONTROL); in ISP mode the I2C sub-address is the FFxx low byte.

Writes performed: 6F=80 (ISP mode, halts MCU), 60/61 (JEDEC RDID), 64-66 + 6A=03 (read address/opcode),
EE=02 (resume/reset). No erase or program command is ever issued.

usage: rtd_isp_read.py [-b BUS] id
       rtd_isp_read.py [-b BUS] read ADDR LEN OUTFILE
"""
import argparse, ctypes, fcntl, os, sys, time

I2C_RDWR = 0x0707
I2C_M_RD = 0x0001
ISP = 0x4A


class i2c_msg(ctypes.Structure):
    _fields_ = [('addr', ctypes.c_uint16), ('flags', ctypes.c_uint16),
                ('len', ctypes.c_uint16), ('buf', ctypes.POINTER(ctypes.c_uint8))]


class i2c_rdwr_data(ctypes.Structure):
    _fields_ = [('msgs', ctypes.POINTER(i2c_msg)), ('nmsgs', ctypes.c_uint32)]


class Bus:
    def __init__(self, n):
        self.fd = os.open(f'/dev/i2c-{n}', os.O_RDWR)

    def xfer(self, addr, wr, rdlen=0):
        msgs = []
        wbuf = (ctypes.c_uint8 * len(wr))(*wr)
        msgs.append(i2c_msg(addr, 0, len(wr), wbuf))
        rbuf = None
        if rdlen:
            rbuf = (ctypes.c_uint8 * rdlen)()
            msgs.append(i2c_msg(addr, I2C_M_RD, rdlen, rbuf))
        arr = (i2c_msg * len(msgs))(*msgs)
        data = i2c_rdwr_data(arr, len(msgs))
        fcntl.ioctl(self.fd, I2C_RDWR, data)
        return bytes(rbuf) if rbuf is not None else b''

    def w(self, sub, *vals, retries=5):
        for i in range(retries):
            try:
                return self.xfer(ISP, [sub, *vals])
            except OSError:
                if i == retries - 1: raise
                time.sleep(0.01)

    def r(self, sub, n=1, retries=5):
        for i in range(retries):
            try:
                return self.xfer(ISP, [sub], n)
            except OSError:
                if i == retries - 1: raise
                time.sleep(0.01)


def enter_isp(b):
    b.w(0x6F, 0x80, retries=100)
    for _ in range(50):
        if b.r(0x6F)[0] & 0x80:
            return
        time.sleep(0.002)
    raise RuntimeError('ISP mode not acknowledged (6F bit7 never set)')


def resume(b):
    try:
        b.w(0xEE, 0x02)
    finally:
        time.sleep(0.5)


def jedec(b):
    b.w(0x60, 0x46); b.w(0x61, 0x9F); b.w(0x60, 0x47)
    for _ in range(100):
        if not (b.r(0x60)[0] & 0x01):
            break
        time.sleep(0.001)
    else:
        raise RuntimeError('JEDEC ID command did not finish')
    return bytes(b.r(0x67 + i)[0] for i in range(3))


def read_range(b, addr, length, out, chunk=256):
    data = bytearray()
    while len(data) < length:
        cur = addr + len(data)
        bank_left = 0x10000 - (cur & 0xFFFF)
        n_bank = min(bank_left, length - len(data))
        prev = (cur - 1) & 0xFFFFFF                     # data port pre-increments
        b.w(0x64, (prev >> 16) & 0xFF); b.w(0x65, (prev >> 8) & 0xFF); b.w(0x66, prev & 0xFF)
        b.w(0x6A, 0x03)
        b.r(0x70, 1)                                    # prime the read pipeline (dummy byte)
        got = 0
        while got < n_bank:
            n = min(chunk, n_bank - got)
            data += b.r(0x70, n)
            got += n
        print(f'\r{len(data)}/{length} bytes', end='', file=sys.stderr, flush=True)
    print(file=sys.stderr)
    with open(out, 'xb') as f:                          # never overwrite
        f.write(data)
    return data


def main():
    p = argparse.ArgumentParser()
    p.add_argument('-b', '--bus', type=int, default=2)
    p.add_argument('cmd', choices=['id', 'read'])
    p.add_argument('args', nargs='*')
    a = p.parse_args()
    b = Bus(a.bus)
    enter_isp(b)
    try:
        jid = jedec(b)
        print('JEDEC ID:', jid.hex(' '))
        if a.cmd == 'read':
            addr, length, out = int(a.args[0], 0), int(a.args[1], 0), a.args[2]
            t = time.time()
            read_range(b, addr, length, out)
            print(f'read {length} bytes in {time.time() - t:.1f}s -> {out}')
    finally:
        resume(b)


if __name__ == '__main__':
    main()
