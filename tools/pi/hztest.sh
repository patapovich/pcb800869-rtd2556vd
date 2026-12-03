#!/bin/bash
# Try one HDMI mode on a Raspberry Pi (legacy firmware display stack, no vc4 KMS):
# append a "# HZTEST" block to /boot/firmware/config.txt (last setting wins), clean
# reboot, wait for ssh, report the pixel clock. No arguments = remove the block.
#
#   PI_HOST=pi@mypi ./hztest.sh "hdmi_cvt=1600 1200 56 1 0 0 0" "hdmi_group=2" "hdmi_mode=87"
#
# Back up config.txt first. Never put gpu_mem > 16 in the block while config.txt
# forces start_file=start_cd.elf / fixup_file=fixup_cd.dat: that Pi will not boot
# (recovery = edit config.txt on the SD card in another machine).
P=${PI_HOST:-pi@raspberrypi.local}
BLOCK=$(printf '%s\n' "$@")
ssh -o ConnectTimeout=5 "$P" "sudo sed -i '/^# HZTEST/,\$d' /boot/firmware/config.txt && \
  if [ -n \"$BLOCK\" ]; then printf '# HZTEST\n%s\n' \"$BLOCK\" | sudo tee -a /boot/firmware/config.txt >/dev/null; fi && \
  tail -4 /boot/firmware/config.txt && sync && sudo systemctl reboot" || exit 1
sleep 20
for i in $(seq 1 40); do
  if ssh -o ConnectTimeout=3 -o BatchMode=yes "$P" true 2>/dev/null; then break; fi; sleep 4
done
ssh -o ConnectTimeout=5 "$P" 'echo up $(cut -d" " -f1 /proc/uptime)s; vcgencmd measure_clock pixel; vcgencmd get_throttled'
