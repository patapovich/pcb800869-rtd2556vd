# Firmware map

Two builds were analysed:

- **board**: the flash dump of this converter, read with `tools/rtd_isp_read.py`
- **vendor**: the PCB800869 iPad 3/4 file that board sellers distribute

They share the layout and board configuration (identical GPIO init), but they are different builds: only about
10–23 % of each bank is byte-identical. **Addresses must be remapped between builds before any patch.** In the
tables below `B:XXXX` means bank B, address XXXX, and the flash offset is `B × 0x10000 + XXXX`. `C:` is the common
area.

## Layout

- 8051 MCU with Keil BL51 code banking. Every 64 KB bank carries its own copy of the common area: `0x0000–0x26E1`
  (board) / `0x0000–0x26A5` (vendor).
- Bank-switch routines `?B_BANKn` at `0x01CE + 0x12·n`. The bank is selected by XDATA `0xFFFF`
  (`PBANK_SWITCH`). Banked calls go through `MOV DPTR,#target ; LJMP ?B_BANKn` stubs in the common area.
- Code in banks 0–8. NVRAM / settings data at `0xBB000–0xBCAC0`. EDIDs in bank 2 ([edid.md](edid.md)).
- Switch statements use Keil `?C?CCASE` inline tables (`addr_hi, addr_lo, value` triplets, `00 00`, default).
- No code checksum at boot. `UserCommonFlashCalculateCheckSumData` only covers the NVRAM items.

## Key functions

Names come from Realtek SDK symbols (matched against reference builds) or from behaviour.

| function | vendor | board |
|---|---|---|
| GPIO power-on init | 0:5776 | 7:D727 |
| `ScalerMcuPwmControl` (PWM on / off, pin release) | 0:6770 | 0:6F1F |
| `ScalerMcuPwmAdjustFrequency` | 0:3DBA | 0:60E0 |
| `UserCommonInterfacePanelPowerAction` (0 panel on, 1 panel off, 2 BL on, 3 BL off) | 2:CFE3 | 2:D09E |
| power-action dispatcher (14 actions) | 5:A28A | 5:A2C6 |
| `UserInterfaceKeyPadLedControl` | 7:EA96 | 7:DF78 |
| DDC/CI command entry | 7:F361 | 8:5FE4 |
| Set VCP switch table | 7:87FB | 8:3142 (VCP 10 → 8:32DF, D6 → 8:3448) |
| `RTDDdcciSetVCPFeatureCheck` | 7:EB00 | 8:5CC5 |
| brightness parameters (min 0x1E at +8) | 7:DDA6 | 8:56C5 (min byte at flash `0x856CD`) |
| `PercentToRealValue` | 5:BB80 | 5:BACD |
| set PWM0 duty (`FF4A = 255 − x`); patched: duty from the OSD brightness, software PWM ([backlight-adapter.md](backlight-adapter.md)) | 3:F7DC | 3:F7D8 |
| backlight sensor → PWM0 (`FF09` ADC) | 1:B9D2 | 1:AD97 |
| hidden OSD backlight item (0x3E) | 1:E242 | 1:D941 |
| `ScalerMcuDdcciSwitchPort` | 0:597E | 7:D8AE |
| `ScalerMcuDdcciInitial` (debug slave `FF23 = 0x6A`) | 0:6606 | 7:ECDD |
| `ScalerDebug` | C:1BDC | C:1BD6 |
| `UserInterfaceGetAspectRatio` | – | 7:EB55 |
| `UserCommonInterfaceCheckResolutionNoSupport` | – | 2:E69C |
| D-clock range check (190–220 MHz) | – | 7:F056 |
| EDID load (`R2:R1 = 5859 / 5959`) | – | 2:F540 / 2:F555 |
| OSD event "active one-time message" (shows the input name) | – | 1:79E7 |

## MCU registers used

| register | use |
|---|---|
| `FF3A–FF47` | PWM clock / dividers |
| `FF48` | PWM enable (bit 0 = PWM0) |
| `FF4A` | PWM0 duty, `255 − level` (patched: duty of the BL_EN software PWM, not inverted) |
| `FF40`, `FF4B`, `FF4D/4E`, `FF50/51` | duty/divider registers of the unused PWM1–5; the backlight patch uses them as storage (save deadline, PWM phase, ON and OFF reloads). `FF4F` and `FF52` do not read back what was written |
| `FF53` | PWM duty type (8-bit) |
| `FFF2` | bits 0–5: release PWM pin n (1 = GPIO) |
| `FF22` / `FF23` | I2C slave channel / address (0x6A debug, 0x6E DDC/CI) |
| `FF60–FF70` | SPI flash controller ([ddc-i2c.md](ddc-i2c.md)) |
| `FFED` / `FFEE` | MCU control / clock control |
| `FFF3–FFF5` | indirect scaler register access |
| `FF09` | LSADC A0 result (light sensor) |
| `FExx` | one byte per GPIO pin ([hardware.md](hardware.md)) |

## OSD settings (XDATA)

| byte | bits | meaning |
|---|---|---|
| `D9D4` | 0–2 | aspect ratio: 0 = full (stretch), 1 = 16:9, 2 = 4:3, 3 = 5:4 (4–7 act as full) |
| `D9D4` | 3 | DDC/CI enable (debug slave 0x35 only when off) |
| `D9D4` | 4 | DCR: backlight PWM modulated by picture content (patched: always off) |
| `D9D2` | 3–5 | sharpness 0–4 (2 = identity 1:1 table after the patch) |
| `D9E2` | – | "Backlight sensor" (PWM0 from the ADC every loop); patched: unused, keypad debounce counter |
| `DAFF` | 1–4 | source scan type: 0 fixed port, 1 auto |
| `D9DD` | 0 | Type-C U3 mode: 0 = U3 on (USB 3 + 2 DP lanes preferred), 1 = off (patched getter: always off) |
| `D9DD` | 4–5 | Type-C DP version: 0 = 1.1 (HBR), 1 = 1.2 (HBR2), 2 = 1.4 (patched getter: 0 reports 1.2) |
| `D9E4` | – | "TypecCharge" / "Power to USB-C": 1 = request a power-role swap and source the USB-C device |
| `DDFC`, `DDFD`, `DDFE` | – | patches: LED menu-colour flag, requested LED state, pending menu-open flag |

The OSD state machine, text table, font and all menu changes are in [osd-menu.md](osd-menu.md); every flashed
change is listed in [../patches/PATCHES.md](../patches/PATCHES.md).

Aspect ratio: `UserInterfaceGetAspectRatio` maps 1/2/3 to 16:9, 4:3 and 5:4, and `GetAspectRatioType` returns FIXED
for 1–3, otherwise FULL. There is no "original / 1:1" mode (`_ASPECT_ORIGINAL_MODE_SUPPORT` off). The OSD handlers
write `D9D4` bits 0–2 (board 1:90FF, 1:9146).

## The input-name message ("HDMI")

When a signal becomes active the SDK raises `_OSDEVENT_ACTIVE_DO_ONE_TIME_MSG`. The OSD event handler shows
`OsdDispOsdMessage(_OSD_DISP_INPUT_SIGNAL_MSG)` (the input name) for 3 s whenever no menu is open. There is no
setting for it. Board build:

```
1:79E7  MOV DPTR,#0xDC61 ; MOVX A,@DPTR ; JNZ ... ; INC DPTR ; MOVX A,@DPTR
1:79EF  JNZ 0x7A5F          ; 70 6E   (menu open -> skip)
1:79F1  MOV R7,#0x05        ; _OSD_DISP_INPUT_SIGNAL_MSG
1:79F3  LCALL 0x5C2F        ; OsdDispOsdMessage
1:79F6  MOV R5,#8 ; MOV R7,#0xB8 ; MOV R6,#0x0B ; LCALL 0x03B4   ; OSD-disable timer, 3000 ms
```

A one-byte patch hides it at boot and on every signal return: flash `0x179EF` `70` → `80` (`JNZ` → `SJMP`, same
target). Other `OsdDispOsdMessage` calls (no signal 0, fail-safe 3, power saving 8, and key-triggered ones) are
separate call sites. Applied to this board on 2026-12-03 with
`tools/rtd_isp_write.py patch 0x17000 new.bin orig.bin` (sector 0x17000, verify pass). The message no longer
appears when the signal comes back.

The other status messages come from the same OSD event handler (board 1:794D–79FF), and both patches below are
applied on this board:

| message | code | patch |
|---|---|---|
| No Signal (0) / No Cable (1) | 1:794D / 1:7971 → 1:7973 `LCALL 7A75` (= `OsdDispOsdMessage(R7)` ; `PanelPowerAction(BL on)`) ; timer 6, 3000 ms → power-saving step | flash `0x17975` `75` → `78`: call 7A78, which skips the message but keeps backlight-on and the timer |
| Power Saving (8) | 1:79C8 `OsdDispDisableOsd` ; 1:79CB `MOV R7,#8 ; LCALL 5C2F` ; backlight on ; timer 7, 2000 ms → go to power saving | flash `0x179CB–CF` → 5 × `00` (NOP) |
| No Support (2) | 1:7985 → `LCALL 7A75` | unchanged, so an unusable mode still says so |

On signal loss the panel now just goes dark; the power-saving sequence itself runs as before.

**Now switchable:** the Other page's Language row is a "Messages" Off/On setting (`D9C9` bit 7). The three sites
call checks instead of skipping: 1:79E7 `LCALL CHKIN` / `JNC 7A5F` (menu closed and Messages on), 1:79CB
`LCALL PSMSG` (shows message 8 when on), and the No Signal / No Cable tail (1:7973 → the menu-key hook 1:FFE2)
`LCALL NSMSG` (7A75 when on, 7A78 when off). Code at 1:7E03, where the language list used to start; see
[osd-menu.md](osd-menu.md) and [../patches/PATCHES.md](../patches/PATCHES.md).

## Power saving and PWM

The power-action dispatcher (vendor 5:A28A, jump table 5:A29E) drives `ScalerMcuPwmControl`: action 2 turns PWM0 on,
and actions 1/3 do `FF48 &= 0xC0`, `FFF2 |= 0x3F` (all PWM off, pins released). The vendor PWM configuration is
`_PWM0_EN` on, `_PWM0_PSAV_EN` off, `_PWM0_PDOW_EN` off. The LED dispatcher (vendor 7:EF0E) calls
`PanelPowerAction(1)` for LED states 3 and 8.

No pin is set to a PWM function in this build, so PWM0 reaches nothing. The backlight patch drives the enable pin
(`FE23`) from Timer1 instead and hooks the four `FE23` writes in `PanelPowerAction` (2:D0E4, 2:D13D, 2:D15B,
2:D17A) and the one in the power-off path (7:D795). Reading an MCU GPIO register (`FExx`) returns the pin level, not
the last value written. Flash writes (settings saves) stall the MCU, interrupts included.
See [backlight-adapter.md](backlight-adapter.md).

## Frame rate and no-support checks

See [refresh-and-native-mode.md](refresh-and-native-mode.md). In short, the build has no FRC / DDR code. The only
FRC functions present are the three built whenever the hardware FRC type is set (`ScalerFRCEn`,
`ScalerFRCInitial`, `ScalerFRCSetDDomainSourceSelect`). The D-clock check at 7:F056 rejects anything outside
190–220 MHz. On this board the minimum was patched to 50 MHz (flash `0x7F073/75/77`, 2026-12-03), and 23.976–50 Hz
inputs then display fine ([refresh-and-native-mode.md](refresh-and-native-mode.md)).
