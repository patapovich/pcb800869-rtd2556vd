# OSD menu

## How the vendor menu works (board build)

- OSD state: XDATA `DC61:DC62` (16-bit). State 0 = no menu. Handlers: 143-entry table of generic pointers at 1:2AA2
  (`FF hi lo`), dispatched from 1:74E6 with the key message in `DC64` (0 menu/enter, 1, 2, 3 exit, 8 none).
- Transitions use one pattern: `LCALL 4826` (DPTR = `DC62`), `MOV A,#state`, `MOVX`, `LCALL 4802` (highlight
  window column), `MOV R3,#0x14`, `MOV R5,#row`, `MOV R7,#0x0B`, `LJMP 117C` (post the highlight event). The
  main-menu highlight uses event `0x0A` with `R5` = row.
- Text: `D89C` = text index, `D89D` = colour (`0x10` normal, `0xE0` grey, `0x90` disabled), `D89E` = language;
  helpers 1:417D / 1:4560 / 1:4181 fill them and 1:11A0 (bank 2 2:879C) draws. **The text lookup is a jump table at
  2:8126 (indices 0x00–0x6D)**, not the generic pointer table at 2:5641. Selected indices: `00` Picture, `02` Color,
  `04` Input, `05` Audio, `06` Other, `0A` Brightness, `0B` Contrast, `0C` Sharpness, `17` Temperature, `18` Eco,
  `1C` Hue, `1D` Saturation, `1F` Aspect, `22` DCR, `2C` Auto Select, `51` Off, `52` On, `5B` Full,
  `5C` 16:9 (now "Auto"), `5D` 4:3 (now "16:9"), `61` Backlight Sensor, `62` Exit, `63` Return, `64` TypecCharge (now "Power to USB-C"), `67` TypeC (now "USB-C"), `68` HDMI,
  `36` Language (now "Messages"), `53` the language names (copies 0/1 now "Off" / "On "), `32` Reset. Each text holds 12 language copies
  separated by `FF`.
- Font: 74 glyphs at 6:26E1, 27 bytes each, in the order of the SDK font table: `01` space, `08` "-", `0B`–`14`
  digits, `15` ":", `1A` "A" … There is no "+".
- Settings: `D9D2` bits 3–5 sharpness (0–4), `D9D4` bits 0–2 aspect, bit 3 DDC/CI, bit 4 DCR, `D9DA` volume,
  `D9FD` brightness, `D9E2` backlight sensor, `DAFF` bits 1–4 source scan type (0 fixed port, 1 auto), `D9D0` bits 0–3
  language, `D9C9` bit 7 Messages and bit 6 LED off (patched; `D9C9` is the first word of the OSD user data, saved with event
  message `0x0D`).
- Free space used by the patches: bank 1 `FF00–FFFB`, `25D7–263C` (its copy of the common area) and `7E03–7EF6` (the
  dead language-list code), bank 7 `FF00–FF43`, bank 2 `FF00–FF9E`, `FFC0–FFCE` and `266B–26A6` (the "16:9" text),
  bank 8 `7000–7179` and `7400–75BD`. XDATA `DDFE` (above the highest referenced byte `DDC7`) holds a flag.

Mode states (`SysModeGetModeState`, via C:0F4E): 3 active, 4 no support, 5 no signal, 6 power saving.
`SysPowerGetPowerStatus` (C:0342): 2 normal, 3 saving. "No signal" with the cable connected ends in **fake** power
saving (mode 6, power status normal); an unplugged cable gives real power saving.

## Changes

All of them are in [../patches/PATCHES.md](../patches/PATCHES.md) with sources in [../patches](../patches).

| change | how |
|---|---|
| Main menu: Picture, Color, Other, Input, Exit | Audio label and icon skipped, later rows moved up, main-menu highlight rows of Other / Input / Exit moved, Color ↔ Other linked directly |
| Picture: Brightness, Contrast, Sharpness, Return | Eco and DCR rows removed; Sharpness and Return moved up (labels, value positions, row frames, arrows, navigation, adjust highlight) |
| DCR forced off | the OSD state 0 handler clears `D9D4` bit 4 on every pass; DCR is the vendor's backlight-PWM modulation by picture content |
| Color: Temperature, Hue, Saturation, Return | Backlight Sensor row removed, Return moved up; the sensor's ADC→PWM loop (1:FE49) never runs |
| Other: Aspect selectable | navigation stops on the row, normal colours, value list Full, Auto, 16:9, 5:4, 1:1 ([aspect-ratio.md](aspect-ratio.md)) |
| Input: USB-C, HDMI, Auto, Return | the vendor's hidden Auto Select row (state 0x25) shown with a short "Auto" label; HDMI / USB-C are fixed ports again: the no-signal / no-cable events no longer switch the source to auto scan (with the cable unplugged the stock firmware jumped to the empty Type-C input and stayed there), and the vendor's "last plugged input wins" routine (1:F436 → 1:BDB2, driven by the HDMI 5 V pin `FE05` and the Type-C state) only runs in Auto and no longer turns Auto into a fixed port. The selection icon sits on Auto when auto scan is on (before, it marked the active port, so Auto looked like a fixed choice). Details in [usb-c.md](usb-c.md) |
| Other: "Power to USB-C" | the vendor's "TypecCharge" row renamed; On lets the board become the power source of a USB-C device ([usb-c.md](usb-c.md)) |
| LED | while the menu is open the red states (search, power saving) show the active colour; `UserInterfaceKeyPadLedControl` 7:DF78 keeps the requested state in `DDFD` and the OSD dispatcher (1:74DF) re-applies it when the menu opens or closes |
| Sharpness shown as -2 … 2 | five new texts (indices 0x6E–0x72) through a lookup extension at 2:8115; level 2 (shown 0) uses an identity 1:1 table: pixel-exact at native resolution ([refresh-and-native-mode.md](refresh-and-native-mode.md)) |
| Menu key without a picture | modes 4/5 open the menu; real power saving: the press wakes the display and sets a flag (`DDFE`); as soon as the power status is normal and the mode is searching (2), no support (4), no signal (5) or fake power saving (6), the panel is powered and the menu opens (the Type-C search alone takes 4.5 s); fake power saving at the press: panel on and open at once; an open menu postpones the power-saving timers (events 6/7). Waking from real power saving (no cable on the selected input) still takes a few seconds: that is the firmware's own wake-up |
| Rocker "+" with the menu closed | opens the brightness quick-adjust instead of volume |
| Rocker + / − with the menu closed: immediate | the state 0 handler opens the brightness quick adjust (state `0x88`) with `MOV R7,A / LJMP 9BD0` (1:A0E4). Now `QA` (1:FFC6) opens it, sets key repeat (`DC65` bit 3, which the OSD dispatcher sets only for keys pressed while a menu is already open) and runs the state `0x88` handler with the same key, so the first press adjusts and a held key repeats at once. Other quick-adjust states open as before ([../patches/quick_adjust.asm](../patches/quick_adjust.asm)) |
| Brightness (Picture page and quick-adjust) | sets the backlight (software PWM); the digital picture brightness stays neutral ([backlight-adapter.md](backlight-adapter.md)) |
| Keypad | new scan with debounce ([keypad.md](keypad.md)) |
| Other: Messages Off / On | the Language row (state 0x39) became "Messages": OK toggles it (no language list; the menu stays in the current language). It gates the "HDMI" / "USB-C" input name, Power Saving, No Signal and No Cable messages, which were hidden for good before ([firmware.md](firmware.md)). Default Off; Reset sets Off |
| Other: LED Off / On | new row (state `0x3A`, the unused language-list state; text `0x22` "DCR" → "LED") between Power to USB-C and Reset; Reset and Return move to Y11 / Y13 (six rows, as the vendor Picture page had). `D9C9` bit 6 set turns every LED request into state 0 in the bank 7 LED wrapper. The brightness adjust exit (1:DB8E) and three other vendor backlight-word writers no longer overwrite `D9C9`, which used to switch Messages off ([../patches/PATCHES.md](../patches/PATCHES.md)) |

Every patch was checked by disassembling the result with Ghidra and, for new code, by running it in
[`patches/emu8051.py`](../patches/emu8051.py) with the firmware calls stubbed. Flash writes went through
[`tools/rtd_isp_write.py`](../tools/rtd_isp_write.py), which refuses unless the sector equals the expected
original and verifies afterwards.
