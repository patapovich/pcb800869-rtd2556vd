#!/usr/bin/env python3
"""Read-only scaler status over DDC/CI (I2C 0x37): MCCS Get Timing Report (0x07) + VCP D6/10 + EDID probe."""
import fcntl, os, sys, time
# usage: ddc_status.py [BUS]   (HDMI DDC bus; on a Pi 3 with dtparam=i2c2_iknowwhatimdoing it is 2)
fd = os.open('/dev/i2c-%s' % (sys.argv[1] if len(sys.argv) > 1 else '2'), os.O_RDWR)
def sel(a): fcntl.ioctl(fd, 0x0703, a)
def ddc(msg, n):
    sel(0x37); ck = 0x6E
    for b in msg: ck ^= b
    os.write(fd, bytes(msg + [ck])); time.sleep(0.06)
    return os.read(fd, n)
for name, a in (('ddcci', 0x37), ('isp', 0x4A), ('edid', 0x50)):
    sel(a)
    try: os.read(fd, 1); print(name, 'ACK')
    except OSError: print(name, '-')
try:
    r = ddc([0x51, 0x81, 0x07], 9)
    print('timing raw', r.hex(' '))
    if len(r) >= 8 and r[2] == 0x4E:
        print('  status %02x  H %.2f kHz  V %.2f Hz' % (r[3], (r[4] << 8 | r[5]) / 100, (r[6] << 8 | r[7]) / 100))
except OSError as e: print('timing err', e)
for c in (0xD6, 0x10):
    try:
        r = ddc([0x51, 0x82, 0x01, c], 11); print('VCP %02X raw %s' % (c, r.hex(' ')))
    except OSError as e: print('VCP %02X err %s' % (c, e))
