# Aspect ratio without a frame buffer

## The limit: letterbox needs input lines

The RTD2556VD has no frame buffer ([hardware.md](hardware.md)), so the display is frame-locked to the input through
a few line buffers. While the picture area is being output, the scaler must consume input lines at the rate they
arrive. The output line rate is therefore fixed by the vertical scale factor, and the display total per frame is

```
DVtotal = input Vtotal × output picture height / input picture height
```

This is the check the firmware makes before it accepts a timing in line-buffer frame-sync mode (in the Realtek SDK:
`ScalerMDomainFSLineBufferDclkDvtotalCheck`, which fails when `DVtotal` is below `_PANEL_DV_TOTAL_MIN` plus a margin
or above the maximum). The panel needs 1536 active lines plus a few blank lines per frame; the native timing with
1545 lines passes.

| case (2048×1536 panel) | picture height | DVtotal | result |
|---|---|---|---|
| 1080p60 CEA (Vtotal 1125), full screen | 1536 | 1600 | OK |
| 1080p60 CEA, 16:9 letterbox | 1152 | 1200 | fails: firmware falls back to free run, no picture |
| 1080p60 with Vtotal 1500 (198 MHz), 16:9 letterbox | 1152 | 1600 | OK, measured: picture rows 198..1350 |
| 1080p60 with Vtotal 1500, full screen | 1536 | 2133 | fails (DCLK about 282 MHz): "No Support" |
| 1280×1024, 5:4 pillarbox | 1536 | unchanged | OK, measured: picture columns 112..2032 |

So black bars at the top and bottom are only possible when the source sends a long vertical blank: the bars are
output while the input is in its blank. Bars at the sides (pillarbox) always work, because they do not change the
line count. Raspberry Pi test timing for the letterbox case:

```
hdmi_group=2
hdmi_mode=87
hdmi_timings=1920 0 88 44 148 1080 0 3 5 412 0 0 0 60 0 198000000 3
```

## Stock firmware

The vendor hid the Aspect row (state 0x36) in the "Other" page: grey colour and skipped by the navigation. The
setting is XDATA `D9D4` bits 0–2 (0 full, 1 16:9, 2 4:3, 3 5:4, 4 "1:1" which acts as full because the original
mode is not compiled in). `UserInterfaceGetAspectRatioType` is at 7:FC32, `UserInterfaceGetAspectRatio` at 7:EB55,
`UserCommonAdjustAspectRatio` at 5:C1AB; the output window is `g_stMDomainOutputData` at XDATA `DA27` (HStart
`DA29`, HWidth `DA2B`, VStart `DA33`, VHeight `DA35`) and the input timing at `DA11` (HWidth `DA15`, VTotal `DA1D`,
VHeight `DA21`) in this build.

## Patched firmware: Full / Auto

The Aspect row is selectable and offers two values ([osd-menu.md](osd-menu.md)):

- **Auto** (value 1, the former 16:9 slot; its text was changed to "Auto"): keeps the input picture aspect. Narrower
  than 4:3 → pillarbox; wider than 4:3 → letterbox only if `(input Vtotal << 11) / input HWidth ≥ 1553` (the
  frame-sync DV total after letterbox), otherwise full screen. SD (≤ 576 lines) and interlaced fields stay full.
- **Full** (value 0): stretch, but an input wider than 4:3 that can be letterboxed is letterboxed, because such an
  input has so many lines that stretching would exceed the limits and end in "No Support" with no way back into
  the menu.

The routine is [`patches/auto_aspect.asm`](../patches/auto_aspect.asm) (378 bytes in free bank 8 space,
reached from 7:FC32 through the bank-8 call stub). It edits the output window like the SDK's FIXED path and returns
FULL, so `UserCommonAdjustAspectRatio` changes nothing more. It was run in an 8051 emulator
([`patches/emu8051.py`](../patches/emu8051.py)) on the cases above before flashing; the results matched the
windows the stock firmware programs for its own 16:9 and 5:4 modes.

## Patched firmware: 16:9, 5:4 and 1:1

The list has the vendor's five values again: Full, Auto, **16:9** (value 2; the vendor's "4:3" text, which equalled
Full on this panel, now reads "16:9"), **5:4** (3) and **1:1** (4). Values 5–7 act as Auto.

| value | window (2048×1536 panel) | used when |
|---|---|---|
| 16:9 | 2048×1152, bars top and bottom | the letterbox frame sync fits (below) |
| 5:4 | 1920×1536, bars at the sides | line rate and blank time fit (side bars do not change the line count) |
| 1:1 | the input size, unscaled and centred | the input is 64×64 … 2048×1536, not interlaced, and the frame sync fits |

A mode that cannot be shown falls back to Auto instead of "No Support", so the menu stays reachable. The checks:

```
DVtotal    = input Vtotal × window height / input picture height   ≥ 1553 (window shorter than 1536)
line rate  = input HFreq  × window height / input picture height   ≤ 101.0 kHz (panel clock about 216 MHz)
blank time = (DVtotal − 1536) / line rate                          ≤ 2.0 ms
```

The blank-time limit comes from the panel: a vertical blank of 1.84 ms shows a picture, 2.67 ms goes black. So 1:1
needs a source with a long vertical blank, as letterbox does: 1920×1080 with Vtotal 1560 (187.2 MHz) gives a centred
1920×1080 picture, while 1080p60 CEA (Vtotal 1125) falls back to Auto (full screen). 16:9 on a 1080p source with
Vtotal 1500 gives the same letterbox as Auto; its use is 4:3 sources with a long blank (e.g. 1600×1200 with Vtotal
1650) shown as 16:9.

The routine is [`patches/aspect_modes.asm`](../patches/aspect_modes.asm) (446 bytes at 8:7400, reached from the
auto-aspect routine at 8:700D). It was run in [`patches/emu8051.py`](../patches/emu8051.py) on 22 timings (each mode,
the fallbacks, Auto and Full unchanged) before flashing, and then tested on hardware.

## Patched firmware: full-height windows that are too fast

Auto and Full fill the panel height for 4:3, 5:4 and narrower inputs (pillarbox or stretch). With a long vertical
blank the output line rate of such a window is above the panel limit (for example 1280×1024 with 1300 lines at 78 kHz
needs 117 kHz at full height), and the firmware ended in "No Support". The window is now shrunk to the largest height
the line-buffer frame sync can show (the same checks as 16:9 / 5:4 / 1:1 above), keeping its shape and centred:
1280×1024 at 78 kHz is shown as 1764×1324 in Full and 1652×1324 in Auto. Inputs that fit are unchanged.

[`patches/aspect_fix.asm`](../patches/aspect_fix.asm) (203 bytes at 8:75C0, from the auto-aspect exit 8:7032) was
run in the emulator on 11 timings plus the 22 of the aspect modes, and tested on hardware with a Raspberry Pi in that
1280×1024 / 78 kHz mode: frame sync, window 1764×1324 (Full), picture centred.

