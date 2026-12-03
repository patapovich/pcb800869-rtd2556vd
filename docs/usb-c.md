# USB-C

## Two sockets

The board has two USB-C sockets. The silkscreen on the back calls them **TYPEC** and **5V IN**:

- **TYPEC** carries DisplayPort Alt Mode video and USB Power Delivery. It is the scaler's input port 3 (D0).
- **5V IN** is power only.

## "Power to USB-C" (vendor "TypecCharge", XDATA `D9E4`)

The TYPEC port is dual-role and always attaches as a **sink**:

- **Request:** 9 V up to 2 A if the device offers a 9 V fixed supply, otherwise 5 V at 0.5 A (vendor RDO code
  around 7:C300).
- **Off:** it stays a sink.
- **On:** once DP Alt Mode is configured, if the device is dual-role and the board has its own power on 5V IN, the
  board asks for a power-role swap (PD sub-state `0x40` instead of `0x33`, 4:DE85) and becomes the **source**. Its
  source capabilities in the firmware are 5 V and 9 V at 2 A (7:F447). Whether this board can really deliver 9 V
  from a 5 V input was not checked.

The OSD row was renamed from "TypecCharge" to "Power to USB-C"; the font has no "w" glyph of its own, and the
two-cell glyph pair `4B 4C` draws it.

## Why Windows offered at most 1600×1200, and the fix

2048×1536 @ 60 Hz needs 197.27 MHz × 24 bit = 4.73 Gbit/s. A Windows laptop on the TYPEC socket offered at most
1600×1200 (3.89 Gbit/s), so the link was 2 lanes at HBR (2 × 2.16 = 4.32 Gbit/s of payload). Two hidden settings
cause this; neither has an OSD item:

| setting | getter | stock value | effect | patch |
|---|---|---|---|---|
| DP version, `D9DD` bits 4–5 | 7:EEFE | 0 = DP 1.1 | `ScalerDpRx0ChangeDpcdVersion` (2:CF56) writes DPCD `0x0001` = `0x0A` (HBR) | 7:EF20 `11` → `12`: DP 1.2, DPCD `0x0001` = `0x14` (HBR2) |
| U3 mode, `D9DD` bit 0 | 7:FC7A, used by `SysTypeCUpdatePortControllerConfig` (8:5B00) | 0 = U3 on | multi-function preferred, pin assignments C/D/E: the source picks D (2 DP lanes + USB 3) | 7:FC85 `54` → `74`: always U3 off, pin assignments C/E, 4 lanes |

With DP 1.2 the laptop offered 2048×1536 and runs it stable at 60 Hz. HBR2 alone is enough even on 2 lanes
(8.64 Gbit/s). The U3 patch was flashed first and did not change the mode list on its own; it stays because the
board has no USB 3 function. Note that 7:FB94 (`D9E1`) looks like a U3 getter but feeds something else (XDATA
`DCF7` through 4:C345).

## Input switching

The vendor added a "last plugged input wins" routine, 1:F436, called on every pass from 1:FE43:

- when the HDMI 5 V detect pin `FE05` goes high, it switches to HDMI;
- when the Type-C state (`(DCB0 >> 5) & 7`) becomes 4 (attached), it switches to Type-C;
- when HDMI goes away while Type-C is attached, it switches to Type-C.

Its helper 1:BDB2 → 1:BE46 also set the scan type to **fixed** and saved it. So with HDMI chosen, plugging a USB-C
laptop took over the input, and at boot (or after an ISP write, which resets the MCU) a connected USB-C source won.

The patch ([../patches/input_fixed.asm](../patches/input_fixed.asm)) lets 1:BDB2 run only when the scan type is
auto, and removes the "set fixed" call from 1:BE46:

| Input choice | behaviour |
|---|---|
| HDMI or USB-C (fixed) | stays on that input: cable plugs, unplugs and boot do not switch |
| Auto | the scaler's auto search: it stays on an input while it has a signal and moves when the signal is lost; the vendor routine also points the search at a newly plugged input, but the search keeps the input that has a picture |

The Input page used to put its icon on the active port even in Auto, which made Auto look like a fixed choice;
it now marks Auto ([../patches/input_icon.asm](../patches/input_icon.asm)).
