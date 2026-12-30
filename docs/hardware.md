# Hardware

## The chain

```
Raspberry Pi 3 A+ --HDMI--> PCB800869 (RTD2556VD) --eDP--> YKLZJB-V2 adapter --> LG LP097QX1 (iPad 3/4, 2048x1536)
                                                            (backlight boost)
```

- **Converter:** PCB800869 HDMI (+ Type-C) to eDP board. Scaler marked **RTD2556VD**, LQFP-156.
- **SPI flash:** Zbit ZB25VQ80, 1 MB (JEDEC ID `5E 60 14`, read over DDC ISP).
- **Panel:** LG LP097QX1 (iPad 3/4 Retina, 9.7", 2048×1536, eDP). The Samsung **LTN097QL01-A01/A03** variant
  (same 2048×1536, eDP 4 lanes, 196,608×147,456 mm active area) was also tested with the patched firmware.
- **Backlight:** the panel LEDs are driven by the boost converter on the **YKLZJB-V2** eDP adapter, not by
  the PCB800869. See [backlight-adapter.md](backlight-adapter.md).
- **Audio:** the board's audio output was tested with the original iPad 3/4 speakers (4-pin JST MX 1.25 mm
  connector); wiring and the audio feature options are in [audio.md](audio.md).

## Chip identification: RTD2556VD is RL6492 family

Realtek sells several "RTD2556" parts that are different silicon:

| | **RTD2556VD (this board)** | RTD2556T (e.g. Laser Bear boards) / RTD2556QR |
|---|---|---|
| SDK family (by register pages used in the firmware) | **RL6492**: P1A COMBO, P1C DMR, P65 PHY_STATE, P66 GLOBAL_CTL (Type-C), P17 DFE, P7F 10-bit ADC | RL6432: TMDS pages P71/P72/P7A–P7C |
| datasheet ordering table, FRC / OD | **N/A / N/A** | T: FRC + OD; QR: FRC N/A, OD yes |
| supply rails | **3.3 V / 1.1 V only** | 3.3 V / 2.5 V / 1.1 V |
| pins 1 / 56 / 142 | NC / VDD33 / DP_GND | DDR1_V25 (2.5 V DDR1 supply) |
| pin 29 | FLASH_WP / GPIO | LVDS TXB2N |
| rated max (datasheet) | input and eDP output 1920×1200 @ 75 Hz | 2560×1600 @ 60 Hz |

The VD datasheet pinout matches this board's firmware: pin 29 = flash write protect (`FE02`), pins 78/79 =
GPIO used for panel power and backlight enable. Its "Frame Buffer Support (LiveShow, RTC)" bullet is boilerplate
copied from sibling datasheets; the ordering table and the pinout show no memory.

Firmware cross-check (raw scan for `MOV DPTR,#04xx`, the DDR controller page: `SDDR_CTRL 0400`, `SDR_MEM_TYPE
04A5`, `SDR_SLEW_RATE 04A6`, `SDR_POWER_CTRL0 04B7`, ...):

| image | family | DDR page references |
|---|---|---|
| this board's flash, vendor PCB800869 iPad 3/4 and iPad 5 files, PCB800869 1366×768 build | RL6492 | 0 |
| dual Type-C iPad 5 board (other vendor) | RL6492 | 0 |
| Laser Bear (LBI) firmware and its tool's temp dump | RL6432 | 23–24 |
| JBM55P9 `M.RT2556.51` | RL6432 | 25 |

Every RL6432 image sets up DDR1, and no RL6492 image does. The Realtek SDK allows three RL6492 memory builds (none,
1M×16 SDRAM, 4M×16 DDR1 one die). The choice is compile-time only; no eFuse or ID field tells them apart.

**Hardware check on this board** (`tools/rtd_isp_memtest.py`, `tools/rtd_isp_regs.py`, over DDC ISP; every value
restored afterwards):

| registers | write/read test |
|---|---|
| P0_06, P0_0D (dummy) | writable: page-0 access works |
| P0_F5–FE (MPLL, the memory clock PLL) | ignore writes, read 00 |
| P4_00–0B (DDR pad / PHY control) | writable (reset value P4_00 = 0E) |
| P4_A0–BF (memory controller core: timing, refresh, MCU access) | ignore writes, read 00 |

Control experiment: the vendor firmware keeps the analog ADI power group off (P6F_26 = 02, P0_F1 bit 6 = 0,
because VGA is unused), and ADI registers such as P0_E2 then ignore writes too. With ADI powered and de-isolated
by the SDK sequence (P1D_15 bit 0, P6F_26 bits 4/5 → F0, isolation off), P0_E2 becomes writable, but MPLL
(P0_F7–FE) and the controller core (P4_A1–B7, which the SDK read-modify-writes) still ignore writes. The other SDK
power groups (Top: on; DPHY, U3, TPC, HDCP22) hold no memory blocks.

Following the SDK's DDR1 bring-up (MPLL 220 MHz, power enable, system initial, control reset), the controller
never leaves reset (P4_B5 bit 0 stays 0). The MCU read-write check with an RX IEN phase sweep (0–127) reads only
zeros. The SDRAM path uses the same MPLL and page-4 controller. So on this RTD2556VD the memory clock and
controller are not usable: there is no frame buffer in practice, whatever is in the package.

**Consequences:**
- **No frame-rate conversion:** the panel always runs at the input refresh rate. See
  [refresh-and-native-mode.md](refresh-and-native-mode.md).
- **No porting from LBI:** Laser Bear firmware (RL6432) cannot be ported to this board. The Laser Bear board has
  DDR1, but by user reports it frame-syncs too (FreeSync 40–60 Hz, 1–2 ms lag). Its firmware simply allows that
  range; this board's stock firmware stops at ~52 Hz, which a 3-byte patch lifts
  ([refresh-and-native-mode.md](refresh-and-native-mode.md)).
- **FreeSync:** the VD datasheet lists AMD FreeSync over HDMI and VESA Adaptive-Sync, but the PCB800869
  firmware contains no FreeSync code.

## Pins used by the PCB800869 firmware

From the GPIO power-on init and the power-action code, cross-checked against the Realtek RL6492 LQFP-156 demo
pinshare:

| pin | MCU register | function | active level |
|---|---|---|---|
| 78 | `FE21` (PORT81) | panel VCC enable (`Panel_ON`) | high = on |
| 79 | `FE23` (PORT83) | backlight enable (`onBACKLITE`) | low = on |
| PWM0 | `FF48` bit 0, duty `FF4A` | vendor backlight PWM (`FF4A = 255 − level`); routed to no pin in this build. Patched: `FF4A` is the duty of the software PWM on pin 79 ([backlight-adapter.md](backlight-adapter.md)) | – |
| 45 / 46 | `FE0E` / `FE0F` | power LEDs | – |
| 29 | `FE02` | SPI flash write protect | – |
| 32 | `FE04` | driven only for input "port 4" (Type-C side) | – |
| 38 | `FE07` | set high at init | – |

The GPIO init is identical in the vendor iPad 3/4, iPad 5 and 1366×768 builds for this board, so these are
board-level assignments.
