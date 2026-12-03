# PCB800869 firmware patcher

Better firmware for the **PCB800869** HDMI / USB-C → eDP board (Realtek RTD2556VD, the build for the 9.7"
2048×1536 iPad 3/4 panel). Patches your own board over the HDMI cable: no programmer, no opening the board, one
command back to the original.

![PCB800869 board, front and back, and the YKLZJB-V2 backlight adapter](docs/images/pcb800869-board.jpg)

## Features

- **Full 2048×1536 @ 60 Hz over USB-C.** Stock stops at 1600×1200.
- **Real backlight dimming**, on a smooth, even curve, from the menu or the computer (DDC/CI). Stock only darkens the
  picture.¹
- **Backlight off in power saving.** Stock leaves it lit behind a black screen.¹
- **More video modes:** 23–60 Hz, 1080p 24/30/50, 720p50. Stock says "No Support".
- **Pixel-exact picture:** Sharpness 0 shows the input 1:1.
- **Aspect Full / Auto.** Auto keeps the picture's shape.
- **Input stays where you set it**, with Auto when you want it.
- **Clean screen:** no "HDMI" or "No Signal" pop-ups; switch them back on under Other → Messages.
- **Reliable keys** and a **tidy menu** that opens even without a signal.
- **Stable EDID** for the native mode.

Take all of them or leave some out (for example `--exclude audio` keeps the Audio page). What each one changes:
[patches/CHANGES.md](patches/CHANGES.md).

¹ Needs one solder bridge on the YKLZJB-V2 backlight adapter that comes with the board:
[bridge R4](docs/images/yklzjb-v2-r4-bridge.jpg).

**Safe by design:** the repository holds no firmware, only the changed bytes and a fingerprint of the original
ones. The patcher refuses a board with a different firmware build before anything is written, verifies every write,
and `--revert` restores your original.

## How to

You need a Linux machine whose HDMI output shows the board's DDC bus as `/dev/i2c-N`, and Python 3. On a Raspberry
Pi 3: add `dtparam=i2c2_iknowwhatimdoing` to `config.txt`, reboot, run `sudo modprobe i2c-dev`; the bus is `2`.
Keep the board powered and the cable connected throughout.

1. **Back up** your flash (2.5 min). Do it twice and compare. Keep the file private: it holds your board's HDCP
   keys.
   ```
   python3 tools/rtd_isp_read.py -b 2 read 0 0x100000 backup.bin
   python3 tools/rtd_isp_read.py -b 2 read 0 0x100000 backup2.bin
   cmp backup.bin backup2.bin && echo identical
   ```
2. **Check** that the patches fit. Every feature must say "can be applied".
   ```
   python3 tools/rtd_patcher.py check backup.bin
   ```
3. **Build** the patched sectors (add `--exclude audio` or similar to leave features out).
   ```
   python3 tools/rtd_patcher.py build backup.bin out
   ```
4. **Write.** A minute or two; the screen goes dark and comes back.
   ```
   python3 tools/rtd_isp_write.py -b 2 patch-set out/sectors
   ```

**Undo:** `python3 tools/rtd_isp_write.py -b 2 patch-set out/sectors --revert`

More detail and troubleshooting: [docs/patching.md](docs/patching.md). How it all works: [docs/README.md](docs/README.md).

## License

MIT ([LICENSE](LICENSE)). Use at your own risk: an interrupted write can leave a board that needs an SPI
programmer to recover. Thanks to [naorunaoru/rtdflash](https://github.com/naorunaoru/rtdflash) for the ISP protocol.
