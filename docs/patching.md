# Patching your own board

This applies the changes listed in [../patches/CHANGES.md](../patches/CHANGES.md) to **your own** flash backup and
writes them over the HDMI cable. No firmware image is distributed: [`patches/manifest.json`](../patches/manifest.json)
holds only the new bytes and a SHA-256 of the original bytes of every change, so the patcher refuses a backup of a
different firmware build instead of damaging it.

## Does it fit my board?

The patches were made for one PCB800869 build: RTD2556VD (RL6492), firmware for the iPad 3/4 2048×1536 panels
(LG LP097QX1; Samsung LTN097QL01 tested), ZB25VQ80 flash (JEDEC ID `5E 60 14`). Other PCB800869 builds look the
same but differ inside. Step 3 below tells you for sure: every feature must say "can be applied". If any says
"DOES NOT MATCH", stop; your firmware is a different build.

## What you need

- A Linux machine whose HDMI output gives you the DDC bus as `/dev/i2c-N`. A Raspberry Pi 3 with the legacy display
  stack: `dtparam=i2c2_iknowwhatimdoing` in `config.txt`, then `sudo modprobe i2c-dev` gives `/dev/i2c-2`. On a PC
  the HDMI DDC is often one of the `i2c-*` buses of the graphics driver; `i2cdetect -y N` should show `37`, `4a`
  and `50` while the board is connected and powered.
- Python 3 and this repository.
- Strongly recommended: an SPI-clip programmer for the 8-pin flash chip, in case a write is interrupted (power cut,
  cable pulled) and the board no longer starts. The DDC ISP port works without the firmware, so a failed patch can
  usually be rewritten over HDMI, but keep the programmer as the last resort.

Keep the HDMI cable connected and the board powered while writing. The picture goes dark while the scaler is held
for flash access and comes back at the end.

## Steps

All commands run from the repository root, as root or as a member of the `i2c` group. Replace `2` with your bus
number.

1. **Back up the whole flash, twice, and compare.** About 2.5 minutes per read.

   ```
   python3 tools/rtd_isp_read.py -b 2 read 0 0x100000 backup1.bin
   python3 tools/rtd_isp_read.py -b 2 read 0 0x100000 backup2.bin
   cmp backup1.bin backup2.bin && echo identical
   ```

   Keep this backup to yourself: it contains the vendor firmware and its HDCP key. It is also your way back to the original firmware.

2. **See what the patches change:** `python3 tools/rtd_patcher.py list`

3. **Check the backup:** `python3 tools/rtd_patcher.py check backup1.bin`
   Every feature should say "can be applied", and the last line "all features applied give exactly the image
   tested on hardware".

4. **Build the patched sectors.** All features (the combination tested on hardware):

   ```
   python3 tools/rtd_patcher.py build backup1.bin out
   ```

   Or leave some out: to keep the board's audio output, for example, add `--exclude audio` (the `audio` feature
   removes the Audio page and strips audio from both EDIDs; the `edid` feature keeps the audio blocks). A feature
   that others need is added automatically (`messages` needs `menu` and `backlight`, `menu` needs `sharpness`,
   `audio` needs `edid`). The full set and the audio-keeping subset (`--exclude audio`) were tested on hardware.
   The output is `out/patched.bin` (the patched first 576 KB of the flash),
   `out/sectors/` (one pair of 4 KB files per changed sector) and `out/README.txt`. `out` holds your firmware: keep
   it private like the backup. Use a new folder for every build; the patcher refuses a folder that already holds
   sectors, because `patch-set` writes every pair it finds there.

5. **Write them:** `python3 tools/rtd_isp_write.py -b 2 patch-set out/sectors`
   It first reads every sector and writes nothing unless each one still holds the original (or already the new)
   content. Then it writes and verifies the sectors in one session (a few seconds per sector), new code into free
   space first, and restarts the scaler once at the end. It always restores the flash's block protection.

6. **To undo:** `python3 tools/rtd_isp_write.py -b 2 patch-set out/sectors --revert`

If a write fails (a verify mismatch or an I2C error), the tool writes the original content back into that sector and
every sector it wrote before it, so the board is either fully patched or unchanged, and then restarts the scaler. If
a sector cannot be restored either, the scaler is left in ISP mode and not restarted: keep the board powered and the
cable connected, and run the same command again (it rewrites a sector whose write was interrupted). Do not power the
board off in between.

## After patching

- The OSD changes are described in [osd-menu.md](osd-menu.md); the Messages setting is under Other.
- The `backlight` feature dims the backlight through its enable line. With the YKLZJB-V2 adapter that needs one
  solder bridge (R4) first; without it the backlight simply stays on. See [backlight-adapter.md](backlight-adapter.md)
  and the picture [images/yklzjb-v2-r4-bridge.jpg](images/yklzjb-v2-r4-bridge.jpg).
- The EDID now prefers 2048×1536 @ 60 Hz with minimal blanking (197.27 MHz). A Raspberry Pi 3 that writes whole
  frames to the framebuffer may be better at 30 Hz ([refresh-and-native-mode.md](refresh-and-native-mode.md)).
- DDC/CI brightness changes are not saved in the board, so a host that sets the brightness should set it again
  after the board powers up.

## Messages from the patcher

| message | meaning |
|---|---|
| `DOES NOT MATCH` | the backup is a different firmware build (or that area was changed). Do not write anything. |
| `already in this backup` | the feature is already there; nothing to do for it |
| `partly in this backup` | an earlier version of these patches was applied; the build adds the rest |
| `differs from both ORIG and NEW` (rtd_isp_write) | the flash changed since the backup was made; make a new backup and build again |
