# Keypad

## Hardware

This board has one rocker switch: up, down and a centre press. All three are on a resistor ladder read by the MCU's
low-speed ADC 1 (XDATA `FF0A`), measured live through the debug port while pressing:

| key | ADC1 (`FF0A`) | vendor mask | key message |
|---|---|---|---|
| none | `F8` | – | – |
| centre | `10` | `02` | 0 (menu / enter) |
| one side | `28` | `04` | 1 |
| other side | `40` | `08` | 2 |

ADC 0 (`FF09`, the light-sensor input) reads `F8` all the time. 781 samples over a minute of pressing showed no
other values: the ladder itself is clean.

## Vendor scan (2:E4F6) and why the menu jumped and closed

The vendor scan accepts five ADC1 windows (`<08`, `0A–19`, `20–29`, `31–4F`, `61–8F`) and ADC0 `<20`, and a key when
two consecutive scans agree. Two problems:

1. **Release ramps cross other windows.** Releasing the `40` side ramps the voltage up through the `61–8F` window,
   which is Exit (message 3): a phantom Exit closes the menu. Releasing the `28` side passes `31–4F`, the opposite
   direction: the cursor jumps. A raw sample in the wrong window was captured once in the logs.
2. **The two samples are about 1 ms apart.** After the first raw sample of a key the scan does not restart the
   10 ms scan timer (`RTDKeyInitial`), so the "debounce" compares two main-loop passes. The Realtek SDK keypad code
   has the same flaw.

## Patched scan

[`patches/keyscan.asm`](../patches/keyscan.asm) (2:FF00, reached by `LJMP` from 2:E4F6):

- only three windows: `08–1C` centre, `20–30` and `38–48` for the sides; no Exit, power or ADC0 keys
- every raw key sample restarts the 10 ms scan timer
- a side needs 4 equal samples (about 40 ms), the centre 8 (about 80 ms,
  [`patches/keyscan_threshold.asm`](../patches/keyscan_threshold.asm)), because pressing a side of the rocker can
  brush the centre contact
- counter byte: XDATA `D9E2`, the setting byte of the removed backlight-sensor item

Emulated waveforms (clean presses, 40–60 ms release ramps through other windows, 8 ms glitches) give exactly one key
per real press and none for the ramps and glitches.
