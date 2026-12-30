# What the patches change

The features of [`manifest.json`](manifest.json), as applied by [`../tools/rtd_patcher.py`](../tools/rtd_patcher.py)
([how](../docs/patching.md)). All of them together are what runs on the board these notes come from. Byte-level
details: [PATCHES.md](PATCHES.md).

## refresh: wider input range

- The firmware rejected every timing whose panel clock was under 190 MHz ("No Support" for 1080p 24/30/50 Hz,
  720p50 and similar). The floor is 50 MHz now; the panel itself shows these modes cleanly.
- eDP MSA ignore. Background: [../docs/refresh-and-native-mode.md](../docs/refresh-and-native-mode.md).

## aspect: Aspect Full / Auto / 16:9 / 5:4 / 1:1

- Other → Aspect can be selected: **Full** stretches to the panel, **Auto** keeps the picture's shape where the
  input timing allows it (side bars always, top/bottom bars only with a long vertical blank).
- **16:9** (letterbox), **5:4** (side bars) and **1:1** (unscaled, centred) are shown when the input timing allows
  them; otherwise the setting acts as Auto instead of asking for a window the panel cannot show.
  Background: [../docs/aspect-ratio.md](../docs/aspect-ratio.md).

## panel: faster picture after a mode change

- The panel stays powered and the backlight stays on through a mode change: the stock firmware switched the eDP
  panel off and on again on every change and waited 600 ms after the new picture before the backlight. The wait
  before going active is 20 ms instead of 100 ms, the HDMI packet-detect wait 70 ms instead of 130 ms (only
  deep-colour sources need the longer wait at low frame rates), four frame waits that only hide table loads and the interlace
  double check are skipped. The picture is back about 1 s sooner (measured at 30 Hz: 0.8 s instead of 1.86 s); a brief flash while the
  clock changes is possible.
- Panel power-on and power-off delays per the LP097QX1 datasheet: picture → backlight 200 ms (stock 600 ms), HPD
  wait up to 200 ms, backlight off → video off 200 ms (stock 20 ms), panel off time 600 ms (stock 1100 ms), power → link
  10 ms.
  Background:
  [../docs/refresh-and-native-mode.md](../docs/refresh-and-native-mode.md).

## sharpness: Sharpness −2 … 2

- Picture → Sharpness is shown as −2 … 2. **0 is a pixel-exact 1:1 filter**, so a 2048×1536 input is shown without
  extra sharpening or softening.

## menu: OSD menu rework (needs sharpness)

- Picture: Brightness, Contrast, Sharpness. Eco and DCR are gone, and DCR (picture-dependent backlight modulation)
  is forced off.
- Color: Temperature, Hue, Saturation. Backlight Sensor is gone (its light-sensor loop no longer runs).
- The menu opens without a picture: in no-signal and power-saving states the key wakes the panel and the menu
  appears; while the input is still being searched it opens at once.
- While the menu is open the LED shows the "active" colour instead of the red search / power-saving colour.
- Rocker **+ / −** with the menu closed changes the brightness on the first press (before: the first press only
  opened the brightness window), and holding it keeps adjusting from the start.
- The input-name ("HDMI" / "USB-C"), Power Saving, No Signal and No Cable messages are hidden (with `messages`
  they can be switched back on).

## inputs: input selection

- Input page: USB-C, HDMI, **Auto** (the vendor's hidden Auto Select row), Return.
- A fixed HDMI or USB-C choice stays fixed: plugging or unplugging cables no longer switches the board to the other
  input or to auto scan. The vendor's "last plugged input wins" only runs in Auto.
- The selection icon sits on Auto when auto scan is on. Background: [../docs/usb-c.md](../docs/usb-c.md).

## keypad: reliable keys

- The rocker key scan is rewritten: measured ADC windows and a 40 ms (sides) / 80 ms (centre) debounce. The vendor's
  1 ms two-sample check let a released key pass through other windows and act as Exit or the opposite direction.
  Background: [../docs/keypad.md](../docs/keypad.md).

## edid: EDID for this panel

- Both EDIDs (HDMI and USB-C): preferred mode 2048×1536 @ 60 Hz at 197.27 MHz with minimal blanking, range
  23–60 Hz / 15–95 kHz / 200 MHz, the 4:3 modes, and the screen size. No deep colour: the panel is 8-bit, so a
  source sends 8-bit instead of 10/12-bit at a higher clock. The LPCM audio and Speaker Allocation blocks are kept
  (removed separately by `audio`). The timing and EDID were also tested on the Samsung LTN097QL01 iPad 3/4 panel.
  Background: [../docs/edid.md](../docs/edid.md).

## audio: no Audio page and no EDID audio

- The main menu is Picture, Color, Other, Input, Exit.
- "+" with the menu closed opens the brightness quick adjust instead of the volume.
- The audio LPCM and Speaker Allocation blocks are removed from both EDIDs as well.
- Leave this out (`--exclude audio`) if you use the board's audio output: the Audio page and the EDID audio
  blocks stay, while the `edid` feature still applies. Tested with the original iPad 3/4 speakers
  ([../docs/audio.md](../docs/audio.md)).

## usbc: USB-C at full resolution

- The USB-C input now runs DP 1.2 (HBR2) with four lanes, so 2048×1536 @ 60 Hz works over USB-C (before: a hidden
  DP 1.1 default and a USB 3 preference limited it to 1600×1200).
- Labels: "TypeC" → "USB-C", "TypecCharge" → "Power to USB-C". Background: [../docs/usb-c.md](../docs/usb-c.md).

## backlight: dimming and off

- The board's own PWM output reaches no pin in this build, so the patch switches the backlight enable (pin 79) as a
  software PWM: 1.9 kHz over most of the range, 667–819 Hz at the dimmest steps (short pulses there flicker at a
  higher frequency), 478 Hz at 98–99 %.
- Picture → Brightness, the "+" quick adjust and DDC/CI VCP 0x10 all set the **backlight**, on a perceptually even
  curve from 13/255 to full. The digital picture brightness stays neutral.
- Brightness changes are saved about 1.5 s after the last change, once, without a blink: the flash status-register
  writes around the save are volatile (they used to stall the MCU, and the backlight with it, for several ms).
  DDC/CI brightness changes are not saved (a host re-sends them after power-up).
- Needs an adapter whose boost converter follows the backlight enable. **YKLZJB-V2: bridge R4.** Without it the
  backlight stays on as before. Background: [../docs/backlight-adapter.md](../docs/backlight-adapter.md).

## messages: Messages and LED settings (needs menu and backlight)

- Other → **Messages** (in place of Language): On shows the input-name, Power Saving, No Signal and No Cable
  messages, Off hides them. Default Off; Reset sets Off. The menu language stays as it is.
- Other → **LED**: Off keeps both front LEDs dark in every state (on, searching, power saving), and the change shows
  at once. Default On; Reset sets On.
- The Other page now has six rows: Messages, Aspect, Power to USB-C, LED, Reset, Return.
- Fix: a brightness change in the menu no longer switches Messages off.

## Not changed

- The panel timing, colour processing, contrast, colour temperature, hue and saturation.
- Power saving itself: with no signal the board still goes to power saving after a few seconds.
- Factory Reset: it still restores the vendor defaults.
