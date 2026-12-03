#!/usr/bin/env python3
"""Talk to the RTD2556 scaler's Realtek debug I2C slave over the Pi's HDMI DDC bus.

Found by reverse engineering the scaler firmware: the PCB800869 firmware
sets I2C slave 0x6A (7-bit 0x35) at boot. Sub-commands:
  0x3A [addr_lo, addr_hi]          -> value of XDATA[addr] is put in the read register
  0x3B [addr_lo, addr_hi, value]   -> XDATA[addr] = value
The command is processed in the scaler main loop, so reads wait a little before fetching.

Usage:
  rtd_dbg.py [-b BUS] scan                 probe 0x35 (debug), 0x37 (DDC/CI), 0x50 (EDID)
  rtd_dbg.py [-b BUS] read ADDR [ADDR...]  e.g. read ff4a ff48 fe23
  rtd_dbg.py [-b BUS] write ADDR VALUE     e.g. write ff4a ff
  rtd_dbg.py [-b BUS] status               backlight-related registers, decoded
  rtd_dbg.py [-b BUS] bl-off               PWM0 duty 0 (FF4A=0xFF), prints the old value
  rtd_dbg.py [-b BUS] bl-set VALUE         FF4A = 255 - VALUE (VALUE 0..255 = backlight level)
"""
import argparse
import fcntl
import os
import sys
import time

I2C_SLAVE = 0x0703
DBG = 0x35

REGS = {
    0xFF4A: "PWM0 duty (255 - level)",
    0xFF48: "PWM enable (bit0 = PWM0)",
    0xFFF2: "PWM pin release (bit0=1: PWM0 pin not PWM)",
    0xFE23: "backlight enable pin (0 = on, active-low)",
    0xFE21: "panel VCC pin (1 = on)",
    0xFE0E: "LED pin A",
    0xFE0F: "LED pin B",
}


class Bus:
    def __init__(self, n):
        self.fd = os.open(f"/dev/i2c-{n}", os.O_RDWR)

    def _addr(self, a):
        fcntl.ioctl(self.fd, I2C_SLAVE, a)

    def write(self, a, data):
        self._addr(a)
        os.write(self.fd, bytes(data))

    def read(self, a, n=1):
        self._addr(a)
        return os.read(self.fd, n)

    def probe(self, a):
        try:
            self.read(a, 1)
            return True
        except OSError:
            return False


def reg_read(bus, addr, delay=0.05):
    bus.write(DBG, [0x3A, addr & 0xFF, addr >> 8])
    time.sleep(delay)
    return bus.read(DBG, 1)[0]


def reg_write(bus, addr, value, delay=0.05):
    bus.write(DBG, [0x3B, addr & 0xFF, addr >> 8, value & 0xFF])
    time.sleep(delay)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("-b", "--bus", type=int, default=2)
    p.add_argument("cmd")
    p.add_argument("args", nargs="*")
    o = p.parse_args()
    bus = Bus(o.bus)
    if o.cmd == "scan":
        for a, name in ((0x35, "Realtek debug"), (0x37, "DDC/CI"), (0x50, "EDID")):
            print(f"0x{a:02x} {name}: {'ACK' if bus.probe(a) else '-'}")
    elif o.cmd == "read":
        for s in o.args:
            a = int(s, 16)
            print(f"{a:04X} = {reg_read(bus, a):02X}")
    elif o.cmd == "write":
        a, v = int(o.args[0], 16), int(o.args[1], 16)
        reg_write(bus, a, v)
        print(f"{a:04X} <- {v:02X}, read back {reg_read(bus, a):02X}")
    elif o.cmd == "status":
        for a, desc in REGS.items():
            print(f"{a:04X} = {reg_read(bus, a):02X}  {desc}")
    elif o.cmd == "bl-off":
        old = reg_read(bus, 0xFF4A)
        reg_write(bus, 0xFF4A, 0xFF)
        print(f"FF4A {old:02X} -> FF (restore: bl-set {255 - old})")
    elif o.cmd == "bl-set":
        lvl = int(o.args[0], 0)
        reg_write(bus, 0xFF4A, 255 - lvl)
        print(f"FF4A <- {255 - lvl:02X}")
    else:
        p.error("unknown command")


if __name__ == "__main__":
    sys.exit(main())
