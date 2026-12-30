# Technical notes

How the PCB800869 (RTD2556VD) board and its firmware work, what was changed and why, and the tools used.
For what the patches give you and how to install them, start from the [main page](../README.md).

Everything here was done over the HDMI cable (DDC bus) from a Raspberry Pi 3, without opening the converter. The
reference setup: the board driving the 9.7" iPad 3/4 panel (LG LP097QX1, 2048×1536) through a YKLZJB-V2 backlight
adapter.

## Findings

- **The chip is RL6492 family, not RL6432.** The RTD2556VD has no embedded frame buffer: no DDR1, no FRC,
  no overdrive. The panel always runs at the input refresh rate. Firmware for RTD2556T boards (RL6432, e.g.
  Laser Bear) cannot run on this board. → [hardware.md](hardware.md)
- **Stock firmware accepts a panel line rate of only about 82–101 kHz** (DCLK check 190–220 MHz), so 50 Hz,
  1080p50/30/24 and 65 Hz+ give "No Support". **The panel itself is far more tolerant:** with the firmware's
  190 MHz floor patched to 50 MHz (3 bytes) the board shows 1080p 23.976/24/30/50 and 720p50 cleanly.
  → [refresh-and-native-mode.md](refresh-and-native-mode.md)
- **Panel-native 2048×1536 works from a Raspberry Pi 3** at 60 Hz / 197.27 MHz with minimal blanking (the vendor
  EDID's 205 MHz timing was unstable). → [refresh-and-native-mode.md](refresh-and-native-mode.md)
- **Backlight off and dimming.** As fitted, the YKLZJB-V2 adapter enables its boost converter from a net that is
  always at 5 V, so the backlight never went off; one solder bridge (R4) makes it follow the scaler's backlight
  enable. No scaler pin carries PWM to the adapter in this build, so dimming is a firmware software PWM on the
  enable pin (Timer1, 1.9 kHz over most of the range). The OSD Brightness and DDC/CI VCP 0x10 now set the backlight on a perceptually
  even curve. → [backlight-adapter.md](backlight-adapter.md)
- **The scaler answers on the HDMI DDC bus**: DDC/CI (including the MCCS timing report, useful as a remote
  "what is the scaler doing" probe) and the ISP port, which reads the whole SPI flash.
  → [ddc-i2c.md](ddc-i2c.md)
- **About 1 s faster picture after a mode change.** The firmware is built without the SDK's fast panel sequence:
  it switched the eDP panel off and on again on every mode change, then held the backlight off for 600 ms more. The
  patch keeps the panel and backlight on through a mode change and uses the LBI panel delays for power-on.
  → [refresh-and-native-mode.md](refresh-and-native-mode.md)
- **Firmware map** of the board build and the vendor file: GPIO, PWM, power actions, DDC/CI VCP table,
  OSD settings bytes, aspect-ratio modes, no-support checks, EDID location. → [firmware.md](firmware.md)
- **The "HDMI" input-name message is hidden** (first with a one-byte patch at flash `0x179EF`, now switchable
  with the new Other → Messages setting), written over DDC ISP with the flash's block protection handled. → [firmware.md](firmware.md),
  [ddc-i2c.md](ddc-i2c.md)
- **EDID**: content, where it lives in flash, a patch generator, and a comparison with other firmwares. The
  corrected EDIDs keep audio; the default `audio` feature removes the audio blocks and the Audio menu. →
  [edid.md](edid.md)
- **Audio and speakers**: keeping audio (`--exclude audio`) and the original iPad 3/4 speaker wiring. →
  [audio.md](audio.md)
- **No frame buffer means no letterbox for standard timings**: bars at the top and bottom need a long input vertical
  blank (e.g. 1080p with 1500 lines); side bars always work. A patched **Aspect** setting (Full, Auto, 16:9, 5:4,
  1:1) picks what fits. → [aspect-ratio.md](aspect-ratio.md)
- **OSD menu reworked**: unused rows and the Audio page removed, hidden Aspect and Auto Select rows enabled,
  Sharpness shown as −2 … 2 with a pixel-exact 0, the menu works without a picture, DCR forced off, and a
  Messages Off/On setting (in place of Language) for the input-name and no-signal messages.
  → [osd-menu.md](osd-menu.md)
- **USB-C**: the board has two USB-C sockets ("TYPEC" for video, "5V IN" for power only). A hidden DP 1.1 default
  and a USB 3 preference limited Windows to 1600×1200; two getter patches give HBR2 and four lanes, so 2048×1536 @
  60 Hz works. A fixed input choice now holds when cables are plugged. → [usb-c.md](usb-c.md)
- **Keypad**: the vendor's two-sample, 1 ms "debounce" let release ramps through other ADC windows act as Exit or the
  opposite direction. Rewritten scan with measured windows and 40/80 ms debounce. → [keypad.md](keypad.md)
- **All flashed changes**, with 8051 sources, a small assembler and an emulator. → [patches](../patches/README.md)
- **Patch your own board**: `tools/rtd_patcher.py` applies the changes to your own flash backup (the repository holds
  only the new bytes and hashes of the old ones, no firmware) and `rtd_isp_write.py patch-set` writes them in one
  session. → [patching.md](patching.md), list of changes: [patches/CHANGES.md](../patches/CHANGES.md)

## Tools

All tools run on Linux with `/dev/i2c-N` for the HDMI DDC bus. On a Raspberry Pi 3 with the legacy
firmware display stack: `dtparam=i2c2_iknowwhatimdoing` in `config.txt`, then `sudo modprobe i2c-dev`
gives `/dev/i2c-2`.

| tool | purpose | writes to the scaler |
|---|---|---|
| [`tools/rtd_isp_read.py`](../tools/rtd_isp_read.py) | flash backup over DDC ISP (0x4A): `id`, `read ADDR LEN OUT` (~140 s per MB) | ISP control registers only; never erases or programs |
| [`tools/ddc_status.py`](../tools/ddc_status.py) | DDC/CI timing report (measured H/V frequency) + VCP D6 power state + bus probe | DDC/CI requests only |
| [`tools/rtd_dbg.py`](../tools/rtd_dbg.py) | Realtek debug I2C (0x35) XDATA read/write | yes, on `write`/`bl-*` (only answers while the OSD DDC/CI option is off) |
| [`tools/rtd_isp_write.py`](../tools/rtd_isp_write.py) | patch 4 KB flash sectors over DDC ISP with protection handling, verify and all-or-nothing rollback (`status`, `unprotect-test`, `patch`, `patch-set DIR [--revert]` for a whole set in one session) | **yes**: erases and programs sectors |
| [`tools/rtd_patcher.py`](../tools/rtd_patcher.py) | `list` / `check BACKUP` / `build BACKUP OUTDIR`: apply [patches/manifest.json](../patches/manifest.json) to your own flash backup ([patching.md](patching.md)) | – |
| [`tools/rtd_isp_memtest.py`](../tools/rtd_isp_memtest.py) | embedded-memory presence test (SDK DDR1 bring-up + MCU read/write with phase sweep), restores all registers | scaler MPLL / memory-controller registers only |
| [`tools/rtd_isp_regs.py`](../tools/rtd_isp_regs.py), [`tools/rtd_isp_dpcd.py`](../tools/rtd_isp_dpcd.py) | read the scaler's display-timing registers / the eDP panel's DPCD over DDC ISP | AUX/index registers only (reads) |
| [`tools/edid_decode.py`](../tools/edid_decode.py) | decode a 256-byte EDID including the CTA extension | – |
| [`tools/edid_patch.py`](../tools/edid_patch.py) | build a patched EDID / 4 KB sector / full image **as files** from your dump | – |
| [`tools/bl_en_bitbang.py`](../tools/bl_en_bitbang.py) | pulse the backlight enable (pin 79) from the host at a given frequency and duty, MCU held in ISP mode | one MCU GPIO register; MCU reset at the end |
| [`tools/testbus_pin79.py`](../tools/testbus_pin79.py), [`tools/testbus_sweep.py`](../tools/testbus_sweep.py) | route the scaler test bus to pin 79 / search it for the PWM0 signal by sampling the pin | test-mode and pin-share registers, restored; MCU reset at the end |
| [`tools/pi/`](../tools/pi) | Raspberry Pi mode tests: `hztest.sh` (config.txt mode + reboot), `hz_pattern.sh` (test pattern), `hz_scan.sh` (automated scan via DDC/CI) | – |

The reverse-engineering pipeline (Ghidra headless + Python) is in [`analysis/`](../analysis/README.md).

## Not included

- **Firmware images and flash dumps.** The vendor code is not ours to publish, and a full flash dump
  contains the vendor firmware and its HDCP 1.4 key (Realtek's SDK sample key, the same in every firmware we
  have checked, not a per-board key). Make your own backup with `rtd_isp_read.py`; the patcher works on it.
- **Realtek SDK sources, reference builds and datasheets.** They are vendor documents. The notes give only
  the facts needed (register names, pin functions, ordering-table entries).

## Safety

`rtd_isp_read.py` and `rtd_isp_write.py` halt the scaler MCU while they run (the display goes dark), then
restart it. Before you write anything: make a full backup, compare it with a second read, and keep an
SPI-clip programmer at hand. `rtd_isp_write.py` was used on exactly one board (ZB25VQ80 flash), for every change in
[patches/PATCHES.md](../patches/PATCHES.md). On a Raspberry Pi with `start_file=start_cd.elf` in `config.txt`, never
raise `gpu_mem` above 16: the Pi will not boot (see [refresh-and-native-mode.md](refresh-and-native-mode.md)).

## Credits

- [naorunaoru/rtdflash](https://github.com/naorunaoru/rtdflash) (MIT): the RTD2556 DDC ISP flash protocol
  that `rtd_isp_read.py` re-implements.
- Public firmware images used for comparison: [prsyahmi/rtd_2556](https://github.com/prsyahmi/rtd_2556),
  [public-radiation/RTD2556](https://github.com/public-radiation/RTD2556) and the Laser Bear (LBI) firmware
  package.
