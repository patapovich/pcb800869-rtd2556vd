#!/bin/bash
# Power the Pi's HDMI on and draw a test pattern on /dev/fb0 (any size, 32 bpp):
# colour bars, an 8-px white border and two bands of 1-px lines (vertical, then
# horizontal). At the panel's native resolution the line bands look like even grey /
# crisp stripes; a scaled image shows moire.
#   PI_HOST=pi@mypi PI_STOP="sudo systemctl stop my-kiosk" ./hz_pattern.sh
P=${PI_HOST:-pi@raspberrypi.local}
ssh -o ConnectTimeout=5 "$P" "${PI_STOP:-true}; vcgencmd display_power 1 >/dev/null; sleep 1; vcgencmd display_power; python3 - <<'PY'
W,H=[int(v) for v in open('/sys/class/graphics/fb0/virtual_size').read().split(',')]
stride=int(open('/sys/class/graphics/fb0/stride').read())
cols=[(255,255,255),(255,255,0),(0,255,255),(0,255,0),(255,0,255),(255,0,0),(0,0,255),(0,0,0)]
px=lambda c: bytes((c[2],c[1],c[0],255))
row=b''.join(px(cols[x*8//W]) for x in range(W))
white,black=px((255,255,255)),px((0,0,0))
grv=(white+black)*(W//2)
fb=bytearray()
for y in range(H):
    if y<8 or y>=H-8: r=white*W
    elif H//3<=y<H//3+H//6: r=white*8+grv[32:-32]+white*8
    elif H//2<=y<H//2+H//6: r=white*8+((white if y%2 else black)*(W-16))+white*8
    else: r=white*8+row[32:-32]+white*8
    fb+=r+bytes(stride-len(r))
open('/dev/fb0','wb').write(fb)
print('pattern %dx%d drawn'%(W,H))
PY
vcgencmd measure_clock pixel"
