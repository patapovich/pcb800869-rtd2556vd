# Backlight: the YKLZJB-V2 adapter and firmware dimming

## Summary

- As fitted, the adapter's boost converter takes its enable from a net that sits at 5 V all the time, so the
  backlight stays lit in power saving. **Bridging R4** makes it follow the board's backlight enable (BL_EN).
- No scaler pin carries a PWM signal to the adapter on this board build, so the firmware brightness never changed
  the backlight. **Dimming is now done in firmware**: Timer1 switches BL_EN as a software PWM (1.9 kHz over most
  of the range, 667–819 Hz at the dimmest steps).
- The OSD Brightness row, the "+" quick adjust and DDC/CI VCP 0x10 all set the backlight, on a perceptually even
  curve. The digital (picture) brightness stays neutral.

## The adapter circuit (measured)

![YKLZJB-V2 test points](images/yklzjb-v2-test-points.jpg)

Boost IC (SOT-23-6, marked "HYHWC"): pin 1 SW, 2 GND, 3 FB (R3 3.3 Ω), 4 EN, 5 output/OVP, 6 VIN (5 V).
R5 (0 Ω) is in the output line; R6 is empty and sits across the output (leave it open).

| net | joins | level |
|---|---|---|
| A | connector BL_EN, R1 top pad, R4 top pad | 3.3 V with picture, 0.18 V in power saving |
| B | a connector pin with a 10 kΩ pull-up to 5 V on the converter board, R2 top pad, R4 bottom pad | 5 V always |
| C | R2 bottom pad, the "PWM" test pad, boost pin 4 (EN) | follows B through R2 (1 kΩ) |

R1 (1 kΩ) passes BL_EN on to a pin of the panel-side connector. R4 is an empty footprint between nets A and B.
With the factory fit, EN is fed from net B only, so the backlight is always on. (An earlier guess in this repo, an
EN strap at R5/R6, was wrong: R5/R6 are in the boost output.) The adapter has no parts on the back.

### The mod

![YKLZJB-V2: bridge R4, keep R2](images/yklzjb-v2-r4-bridge.jpg)

Bridge R4 with solder and keep R2 in place. EN then follows BL_EN: the backlight is off in power saving and on with
a picture. On this unit R1 had a cold joint (open); it was re-soldered.

## Why the firmware's PWM does nothing

- The pin-share table (written at bank 5 `0xCADE` into XDATA `0x1000–0x1041`) sets no pin to a PWM function.
  PWM0 can only leave on pin 45 (the LED pin here) or pin 80 (a plain GPIO in this build).
- Toggling pins 80 and 81 while the MCU was held in ISP mode did not move net B. The same method on BL_EN (pin 79)
  moved net A as expected.
- Pin 79's alternative functions do not include a PWM. TCON1 on pin 79 left the pin static. The scaler test bus
  does reach pin 79 (TEST4B_OUT0 with `TEST_MODE 0x0A`, `TESTOUT_SEL0 0x5B` gave a 60 Hz DVS signal on a meter),
  but an automated sweep of `TEST_MODE 0x00–0x1F × TESTOUT_SEL0 0x00–0xFF` found no signal that follows the PWM0
  duty ([../tools/testbus_sweep.py](../tools/testbus_sweep.py)).

## Software PWM on BL_EN

The boost converter dims cleanly with PWM on EN: bit-banging BL_EN from the Pi over DDC ISP at 100 and 300 Hz
([../tools/bl_en_bitbang.py](../tools/bl_en_bitbang.py)) gave the expected steps.

The firmware sets Timer1 to mode 1 but never starts it. The patch uses it:

- **Interrupt:** toggles BL_EN (`FE23`, pin 79, active low) and loads `TL1/TH1` with the ON or OFF time for the
  phase that starts. The ON/OFF reloads are computed when the duty changes, not in the interrupt. The timer counts
  at 7.309 MHz (87.7 MHz MCU clock / 12; Timer2's 1 ms tick is 7309 counts). Period = 255 × K counts, with K
  from a table by duty (below).
- **Where it lives:** the code area 0x0000–0x26E0 is repeated in every one of the nine banks, and an interrupt
  runs in whatever bank is active, so the interrupt code must be in all nine. It uses the unused Timer1 stub
  (0x00C7), the free bytes between the vectors and padding at 0x1EF2. The library (start, stop, reload
  calculation) is at 0x25D7 in banks 2, 3 and 7, the banks that call it.
- **Hooks:** the backlight on/off writes in `PanelPowerAction` (2:D0E4, 2:D13D, 2:D15B, 2:D17A) and the power-off
  path 7:D795 now call the library, and the PWM0 duty writer (3:F7D8) feeds it.
- **Storage:** duty/divider registers of the unused, unrouted PWM1–PWM5 (`FF40`, `FF4B`, `FF4D/FF4E`,
  `FF50/FF51`), checked to read back what was written. `FF4F` and `FF52` do not.

Things that broke on the way:

- **Reading `FExx` returns the pin level, not the written value.** BL_EN is open-drain into a transistor base;
  released, it sits near 0.7 V and reads 0. An interrupt that toggled by read-modify-write kept writing 1 (light
  off). The phase is kept in `FF4B` instead.
- **The Timer1 interrupt must clear `TF1` itself.** Without it, the interrupt re-entered continuously.
- **Latency jitter.** At 1 kHz the lowest duties flickered: the ON time is only about 50 µs, and other interrupts
  and code-cache misses move the edges by tens of µs. Timer1 runs at high priority (re-asserted every period,
  because USB/Type-C code rewrites the priority register), and 341 Hz was the first compromise.
- **Variable frequency.** The jitter only matters when a pulse is short. The reload calculation now takes K from a
  16-entry table by duty: the ON pulse is at least 75 µs and the OFF pulse at least 41 µs, otherwise K = 15
  (1.91 kHz). On hardware the dimmest steps flickered at 1.91 kHz with ON pulses of 55 µs (16 %) and stopped at 64 µs
  (20 %). No flicker was seen with the table ([../patches/pwm_var.asm](../patches/pwm_var.asm)).

  | brightness | duty /255 | frequency |
  |---|---|---|
  | 0–2 % | 13–15 | 667 Hz |
  | about 3–18 % | 16–31 | 819 Hz |
  | about 19–28 % | 32–47 | 1.59 kHz |
  | about 28–95 % | 48–223 | 1.91 kHz |
  | 96–97 % | 224–239 | 1.51 kHz |
  | 98–99 % | 240–250 | 478 Hz |
  | 100 % | 255 | steady (no PWM) |
- **Flash saves stall the MCU.** While the settings are written to flash (status-register writes, program, erase),
  no interrupt runs and BL_EN freezes in its current state, which showed as bright or dark blinks after every
  change. The brightness/contrast save is now made once, about 1.5 s after the last change, and BL_EN is held in
  the state of the longer phase while it runs.
- **The remaining blink was the status-register writes.** A save only appends one 16-byte record to the settings area
  (no erase: two saves changed 12 bytes at 0xBB8A0), but the vendor code lifts the flash block protection before it
  and restores it after, with two non-volatile status-register writes of several ms each, and the MCU stalls through
  them. Every status-register write now uses the vendor's SST path, `50h` + `01h`/`31h`
  (bank 4, [../patches/PATCHES.md](../patches/PATCHES.md)): on the ZB25VQ80, `50h` is "Write Enable for Volatile
  Status Register", so the change applies at once and is not stored. The saves still land (records appended,
  checked by reading the flash), the non-volatile protection (SR1 `FC`) is unchanged and applies at every power-up,
  and the blink is gone.

## Brightness is the backlight

- The OSD Brightness value (`D9FD`, 312–712, 4 per percent) is the only source. `UserAdjustBrightness` sets the
  backlight from it and applies the digital brightness at its neutral value 0x200.
- DDC/CI VCP 0x10 set writes the OSD Brightness value but does not save it to flash, so automated changes never
  blink; get reports the percent exactly. OSD changes are saved.
- The duty curve gives even perceived steps (CIE L*), from 13/255 at 0 % (the lowest duty that was steady) to
  255/255 at 100 %. The firmware's own curve started at 30/255.

| percent | 0 | 10 | 20 | 30 | 50 | 75 | 100 |
|---|---|---|---|---|---|---|---|
| duty /255 | 13 | 21 | 31 | 45 | 82 | 153 | 255 |

With the original iPad 3/4 speakers on the test board, a faint electrical whine coupled from the backlight PWM
was audible below 100 % brightness and disappeared at 100 % (steady, no PWM); see [audio.md](audio.md).

Code and byte changes: [../patches/backlight_pwm.lst](../patches/backlight_pwm.lst),
[../patches/PATCHES.md](../patches/PATCHES.md).

## Measurements

| where | state | reading |
|---|---|---|
| R1a (BL_EN) | picture / power saving | 3.3 V / 0.18 V |
| R2a (net B) | any | 5 V |
| R1a | software PWM 1 kHz, brightness 50 / 20 (old curve) | 1.7 V / 0.97 V, 1 kHz |
| boost output | on | 18.7 V |

## Panel

LG LP097QX1: 12 LED strings in two arrays, 18.5 mA per string for 440 cd/m². The LED driver is external (here the
adapter), and the panel specification gives no PWM frequency or minimum duty.
