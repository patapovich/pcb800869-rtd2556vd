# PCB800869 firmware patcher

Better firmware for the **PCB800869** HDMI / USB-C → eDP driver board (Realtek RTD2556VD), the version for the
9.7" 2048×1536 iPad 3/4 Retina panels (LG LP097QX1; also tested on the Samsung LTN097QL01). It is usually sold as a
"driver board for iPad 3/4 LP097QX1/LTN097QL01, Mini HDMI + Type-C".

The patcher updates the firmware through the HDMI cable you already use. No external programmer needed, no need to
open anything, and one command restores the original firmware.

![PCB800869 board, front and back, and the YKLZJB-V2 backlight adapter](docs/images/pcb800869-board.jpg)

## Features

- **Full 2048×1536 @ 60 Hz over USB-C.** The stock firmware tops out at 1600×1200.
- **Real backlight dimming** on a perceptually even curve, from the menu or from the computer over DDC/CI. The stock
  firmware only darkens the image; the backlight stays at full.¹
- **Backlight off in power saving.** As sold, it stays lit behind a black screen.¹
- **More video modes:** anything from 23 to 60 Hz, including 1080p 24/30/50 and 720p50. The stock firmware rejects
  them with "No Support".
- **Pixel-exact picture:** at Sharpness 0 a native input is shown pixel for pixel, without sharpening or blur.
- **Aspect ratio Full, Auto, 16:9, 5:4 or 1:1.** Auto keeps the picture's proportions; 16:9, 5:4 and 1:1 (pixel for
  pixel) are used when the input timing allows them, otherwise Auto.
- **Input selection that sticks:** plugging in a cable no longer switches inputs. Auto is there when you want it.
- **A clean screen:** no "HDMI" or "No Signal" pop-ups (Other → Messages turns them back on), and front LEDs
  you can switch off (Other → LED).
- **Brightness on the rocker:** + / − change it on the first press and keep going while held.
- **Faster picture after a mode change:** about 1 s sooner; the panel is no longer switched off and on.
- **Reliable menu key**, and a **tidy menu** that opens even without a signal.
- **EDID tuned for the panel:** a stable native timing, audio kept unless you remove it.

Every feature is optional. To keep the board's audio output (Audio menu and audio in both EDIDs), add
`--exclude audio` in step 4; the iPad 3/4 speaker wiring is in [docs/audio.md](docs/audio.md).
Details of each change: [patches/CHANGES.md](patches/CHANGES.md).

¹ Needs one solder bridge on the YKLZJB-V2 backlight adapter (the small board between the driver board and the
panel): [bridge R4](docs/images/yklzjb-v2-r4-bridge.jpg).

**Safe by design.** The repository contains no firmware, only the changed bytes and a fingerprint (SHA-256) of the
original bytes. The patcher works on a backup of your own board, so the rest of the flash (settings, EDID) stays as
it is. It refuses any other firmware build before anything is written, verifies every write, and can undo everything.

## How to install

You need a Linux computer connected to the board by HDMI, with the HDMI DDC bus available as `/dev/i2c-N`, and
Python 3 (no extra packages). On a Raspberry Pi 3, add `dtparam=i2c2_iknowwhatimdoing` to `config.txt`, reboot and
run `sudo modprobe i2c-dev`; the bus is then `2`. On a PC, see [docs/patching.md](docs/patching.md) for finding the
bus. Run the tools as root or as a member of the `i2c` group. Keep the board powered and the cable connected until
the end.

1. **Get the patcher.**
   ```
   git clone https://github.com/patapovich/pcb800869-rtd2556vd
   cd pcb800869-rtd2556vd
   ```
2. **Back up the flash**, twice, and compare the copies (about 2.5 minutes per read). Keep the backup to yourself: it
   contains the vendor firmware and its HDCP key.
   ```
   python3 tools/rtd_isp_read.py -b 2 read 0 0x100000 backup.bin
   python3 tools/rtd_isp_read.py -b 2 read 0 0x100000 backup2.bin
   cmp backup.bin backup2.bin && echo identical
   ```
3. **Check that the patches fit.** Every feature must say "can be applied".
   ```
   python3 tools/rtd_patcher.py check backup.bin
   ```
4. **Build** the patched flash sectors (all features, unless you add `--exclude ...`).
   ```
   python3 tools/rtd_patcher.py build backup.bin out
   ```
5. **Write them** (a minute or two; the screen goes dark and comes back).
   ```
   python3 tools/rtd_isp_write.py -b 2 patch-set out/sectors
   ```

**To undo**, keep the `out` folder and run `python3 tools/rtd_isp_write.py -b 2 patch-set out/sectors --revert`.
Like the backup, `out` holds your firmware: keep it private. If a write fails, the tool puts the original content
back, so the board is either fully patched or unchanged.

Step-by-step guide with troubleshooting: [docs/patching.md](docs/patching.md). How it all works:
[docs/README.md](docs/README.md).

## License

MIT ([LICENSE](LICENSE)). Use at your own risk: if a write is interrupted, recovering the board can need an SPI
programmer. Thanks to [naorunaoru/rtdflash](https://github.com/naorunaoru/rtdflash) for the ISP protocol.
