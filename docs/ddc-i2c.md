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

- **VCP 0x10 (brightness):** the percent value goes through `PercentToRealValue` with min 0x1E, center 0x8E and max
  0xFF, then to `FF4A = 255 − value` (PWM0). So `setvcp 10 0` gives about 12 % PWM, not off. The min byte is at
  flash `0x856CD` in this board's build (vendor file: `0x7DDAE`). Note that the OSD option "Backlight sensor"
  rewrites PWM0 from the light-sensor ADC (`FF09`) on every loop and overrides VCP 0x10 while it is on.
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

## Debug I2C (0x35)

The firmware sets the MCU I2C slave `FF23 = 0x6A` (7-bit 0x35) only when the OSD DDC/CI option is off. It then serves
sub-command `0x3A [addr_lo, addr_hi]` (read XDATA) and `0x3B [addr_lo, addr_hi, value]` (write XDATA), plus a few
others. With DDC/CI on (always, on this board) 0x35 does not answer. In a short window after power-on it ACKs but
does not service commands, and reads during that window can hang the bus until the converter is power-cycled.
`tools/rtd_dbg.py` is kept for boards where the OSD can turn DDC/CI off.
