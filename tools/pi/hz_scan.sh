#!/bin/bash
# Automated refresh scan: per mode -> hztest.sh (config block + clean reboot) ->
# hz_pattern.sh -> ddc_status.py at +5 s and +20 s. The scaler state comes from DDC/CI
# (timing report + VCP D6: 1 = displaying, 2 = standby / "No Support"), so nobody
# has to watch the panel. Edit the mode list below. Ends by removing the test block.
#   PI_HOST=pi@mypi PI_STOP="sudo systemctl stop my-kiosk" ./hz_scan.sh | tee scan.log
D=$(cd "$(dirname "$0")" && pwd); P=${PI_HOST:-pi@raspberrypi.local}
run() {  # label, config lines...
  local label=$1; shift
  echo "=== $label"
  "$D/hztest.sh" "$@" >/dev/null 2>&1
  "$D/hz_pattern.sh" 2>&1 | grep -v 'pattern .* drawn'
  scp -q "$D/../ddc_status.py" "$P":/tmp/ && ssh "$P" 'sudo modprobe i2c-dev; sudo chmod 666 /dev/i2c-2; sleep 5; echo "t+5"; python3 /tmp/ddc_status.py | grep -E "timing|VCP D6|status"; sleep 15; echo "t+20"; python3 /tmp/ddc_status.py | grep -E "status|VCP D6"'
}
run "1600x1200@60 DMT 51 (control)" "hdmi_group=2" "hdmi_mode=51"
run "1600x1200@52 CVT"    "hdmi_cvt=1600 1200 52 1 0 0 0" "hdmi_group=2" "hdmi_mode=87"
run "1600x1200@64 CVT-RB" "hdmi_cvt=1600 1200 64 1 0 0 1" "hdmi_group=2" "hdmi_mode=87"
run "1080p50 CEA 31"      "hdmi_group=1" "hdmi_mode=31"
run "2048x1536@54.8 native 180 MHz" "hdmi_pixel_freq_limit=230000000" \
    "hdmi_timings=2048 0 16 32 32 1536 0 3 5 1 0 0 0 55 0 180000000 1" "hdmi_group=2" "hdmi_mode=87"
echo "=== remove test block"
"$D/hztest.sh"
