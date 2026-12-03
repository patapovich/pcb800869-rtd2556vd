# The scaler on the HDMI DDC bus

The RTD2556VD exposes several I2C slaves on the HDMI DDC pins (7-bit addresses):

| address | function | notes |
|---|---|---|
| 0x50 | EDID | loaded from flash at boot ([edid.md](edid.md)) |
| 0x37 | DDC/CI (MCCS) | answers while the OSD DDC/CI option is on (it is on, and this board's OSD has no reachable item to turn it off) |
| 0x3A | HDCP | |
| 0x4A | ISP (flash / MCU access) | hardware engine; halts the MCU while in ISP mode |
| 0x35 | Realtek debug | only replaces DDC/CI when the OSD DDC/CI option is **off** |

On a Raspberry Pi 3 with the legacy (non-KMS) display stack, `dtparam=i2c2_iknowwhatimdoing` in `config.txt` plus
`sudo modprobe i2c-dev` gives the HDMI DDC bus as `/dev/i2c-2`.

## DDC/CI (0x37)

Standard MCCS framing (host source address 0x51, display reply from 0x6E, XOR checksum seeded with 0x6E for
host messages).

**Timing report (opcode 0x07).** Write `51 81 07 <chk>`, read 9 bytes: `6E 06 4E <status> <H hi> <H lo> <V hi> <V lo>
<chk>`. H is in 0.01 kHz and V in 0.01 Hz, both as measured by the scaler. Status bit 1 = H sync positive, bit 0 =
V sync positive. This shows what the scaler sees even when the panel shows nothing: `tools/ddc_status.py`.

**VCP codes handled by Set VCP** (board firmware switch table at bank 8 `0x3142`): 02 04 05 06 08 0C 0E 10 12 14 16 18
1A 20 30 52 60 62 6C 6E 70 87 CA CC D6. There is **no 0x86 (display scaling)**, so the aspect ratio can only be set
from the OSD.

- **VCP 0x10 (brightness):** vendor firmware: the percent value goes through `PercentToRealValue` with min 0x1E,
  center 0x8E and max 0xFF, then to `FF4A = 255 − value` (PWM0), which reaches no pin on this board. Patched: set
  writes the OSD Brightness value and the backlight follows on a perceptual curve (0 % = duty 13/255); get returns
  the same percent ([backlight-adapter.md](backlight-adapter.md)). A set is **not saved to flash** (a save stalls the
  MCU and blinks the backlight), so after power-up the last brightness set from the OSD applies; the host re-sends it. The vendor min byte is at
  flash `0x856CD` in this board's build (vendor file: `0x7DDAE`). In the vendor firmware the OSD option "Backlight
  sensor" rewrites PWM0 from the light-sensor ADC (`FF09`) on every loop and overrides VCP 0x10 while it is on (the
  option is removed here).
- **VCP 0xD6 (power mode):** Get returns 1 while displaying and 2 in standby / No Support. Set 1 → power on,
  4 → power saving, 5 → off.

## ISP (0x4A): reading the flash

In ISP mode the I2C sub-address is the low byte of the MCU register `FFxx`, using the EMCU flash-controller
registers (`FF60 COMMON_INST_EN`, `FF61 COMMON_OP_CODE`, `FF64–66 FLASH_PROG_ISP0–2`, `FF67–69
COMMON_INST_READ_PORT0–2`, `FF6A READ_OP_CODE`, `FF6F PROGRAM_INSTRUCTION`, `FF70 PROGRAM_DATA_PORT`, `FFEE
MCU_CLOCK_CONTROL`).

| step | writes / reads |
|---|---|
| enter ISP (halts the MCU) | `6F = 80`, poll until `6F` bit 7 is set |
| JEDEC ID | `60 = 46`, `61 = 9F`, `60 = 47`, wait for `60` bit 0 to clear, read `67`, `68`, `69` |
| read from ADDR | `64/65/66 = (ADDR − 1)` (the data port pre-increments), `6A = 03`, read `70` once (dummy), then read `70` continuously (per 64 KB) |
| leave ISP / restart the MCU | `EE = 02` |

`tools/rtd_isp_read.py` implements exactly this and never issues erase or program commands. 1 MB takes about
140 s at 100 kHz, and the display is dark meanwhile. Two full reads of this board were byte-identical. The protocol
was learned from [naorunaoru/rtdflash](https://github.com/naorunaoru/rtdflash) (MIT), which also implements sector
erase and page program for an RTD2795.

## ISP (0x4A): writing one sector

`tools/rtd_isp_write.py` (`status`, `unprotect-test`, `patch SECTOR NEW ORIG`). Common instructions use `FF60`
bits 7–5 as the type (001 opcode only, 010 read, 011 write + data bytes with an automatic WREN from `FF62`,
101 erase + address), bits 4–3 / 2–1 as byte counts and bit 0 as go:

| step | writes |
|---|---|
| status registers | `60 = 42`, `61 = 05` (SR1) / `35` (SR2), `60 = 43`, read `67` |
| write-protect pin up | indirect scaler port: `F4 = 9F`, `F5 = FE` (page), `F4 = 02`, `F5 = 01` (GPIO `FE02`, pin 29) |
| clear block protection | `60 = 70`, `61 = 01`, `64 = 00`, `65 = SR2`, `60 = 71` (WRSR) |
| 4 KB sector erase | WREN (`60 = 20`, `61 = 06`, `60 = 21`), `64–66 = address`, `60 = B8`, `61 = 20`, `60 = B9` |
| 256-byte page program | `62 = 06`, `6D = 02`, `71 = FF`, `64/65 = page`, wait `6F` bit 4, write 256 bytes to `70`, set `6F` bit 5, wait until it clears |
| afterwards | WRSR back to the original SR1/SR2, `FE02` back, `EE = 02` |

On this board the flash is fully protected in normal operation: SR1 = `FC` (SRP0 set, BP = 111), SR2 = `18`,
WP pin low. The firmware itself does the same unprotect / reprotect dance for its NVRAM writes
(`ScalerFlashWREN` 4:2DE0, `ScalerFlashErasePage` 4:E29E, `ScalerFlashWRDis` 4:AE65 in the board build).
The tool refuses unless the flash ID is `5E 60 14`, the protection clears, and the sector equals ORIG. It verifies
after programming, rewrites ORIG on a mismatch, and always restores SR1/SR2 and the WP pin.
Check every register value against your own chip before you use it on another board.

## Debug I2C (0x35)

The firmware sets the MCU I2C slave `FF23 = 0x6A` (7-bit 0x35) only when the OSD DDC/CI option is off. It then serves
sub-command `0x3A [addr_lo, addr_hi]` (read XDATA) and `0x3B [addr_lo, addr_hi, value]` (write XDATA), plus a few
others. With DDC/CI on (always, on this board) 0x35 does not answer. In a short window after power-on it ACKs but
does not service commands, and reads during that window can hang the bus until the converter is power-cycled.
`tools/rtd_dbg.py` is kept for boards where the OSD can turn DDC/CI off.

### Turning the debug port on temporarily (this board)

This board's OSD has no DDC/CI option, so live XDATA access needs two temporary one-sector patches:

| patch | flash | change |
|---|---|---|
| debug address | `0x7D8B1` | `EF` → `E4` (`ScalerMcuDdcciSwitchPort` stores mode 0: slave 0x35) |
| debug interrupt | `0x7FDCF` | `12 E7 82` → `7F 00 00` (the EXINT1 wrapper picks the handler from the OSD DDC/CI bit `D9D4.3`; force the debug handler) |

With both in place `0x3A`/`0x3B` work, `0x80 01` / `0x80 00` halts and resumes the MCU, and DDC/CI is gone until the
patches are removed. **Remove them in the reverse order: the interrupt first (`0x7FDCF`), then the address
(`0x7D8B1`).** The other order leaves the debug handler on the DDC/CI address; it then holds the DDC bus (every
transfer times out, `errno 110`) until the converter is power-cycled. Do not run anything on the bus while a
sector is being written. Reads without halting the MCU return the previous command's result; halt first.

### ISP and DDC answer only on the active input

The MCU's DDC slaves (0x4A ISP, 0x37 DDC/CI, 0x35 debug) are routed to the DDC lines of the selected input only.
When the firmware has switched to the Type-C input, every transfer on the HDMI DDC bus fails (`errno 5`) until
HDMI is selected again from the OSD. The EDID at 0x50 still answers (it is a separate SRAM), so do not use it as
the "bus is ready" check before a write: read the DDC/CI timing report and look for the HDMI source's own H/V
frequency instead. An ISP write resets the MCU; with the stock firmware a plugged-in USB-C source then won the
input at boot (fixed with the input patch, see [usb-c.md](usb-c.md)).
