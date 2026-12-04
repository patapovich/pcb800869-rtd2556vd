# Refresh rates and the panel-native mode

## What the scaler accepts

The RTD2556VD has no frame buffer (see [hardware.md](hardware.md)). The scaler maps input lines onto panel lines
through a line buffer, so the panel's line rate is

    panel line rate = input H frequency × (1536 / input active lines)

and its pixel clock is that line rate × the panel H total. The board firmware rejects the mode ("No Support" OSD,
then standby) when this clock leaves **190–220 MHz**: bank 7 `0xF056` compares the D-clock (kHz, XDATA
`DA01–DA04`) with the constants 220000 and 190000. The scaler can stretch the panel H/V totals somewhat. The
measured window of **panel line rates that work is about 82–101 kHz**.

Separately, `UserCommonInterfaceCheckResolutionNoSupport` (bank 2 `0xE69C`) rejects inputs with H frequency outside
10.0–220.0 kHz, V frequency below 23.0 Hz, fewer than 240 lines, or 4096 pixels or more per line. This build has no
upper V-frequency check.

## Panel specification (LG LP097QX1-SPC1, Table 6)

| | min | typ | max |
|---|---|---|---|
| DCLK | 202 MHz | 205.21 MHz | 208 MHz |
| H period | 2160 | 2208 | 2348 clocks |
| V period | 1525 | 1549 | 1584 lines |
| line rate (derived) | 86.0 kHz | 92.9 kHz | 96.3 kHz |
| frame rate (derived) | ~54.3 Hz | 60.0 Hz | ~63.1 Hz |

The datasheet has no separate frame-rate row and no panel self-refresh. The firmware window (190–220 MHz) is
wider than the panel's. 24/25/30 Hz would need roughly 2800–3500 lines or an ~85 MHz clock, far outside the
spec on paper. In practice the panel is far more tolerant: with the firmware's clock floor lowered (below) it showed
standard 1080p at 23.976, 24, 30 and 50 Hz and 720p50 cleanly, at pixel clocks down to ~85 MHz. What it does not
take is a long vertical blank: native 2048×1536 at 180 MHz with 1692 total lines (50 Hz) works, 1762 lines (48 Hz)
gives no picture, and with 2820 lines (30 Hz) the scaler itself reports No Signal.

## Measured (Raspberry Pi 3 → PCB800869, state read over DDC/CI)

Scaler state from the DDC/CI timing report and VCP D6 (`1` = displaying, `2` = standby / No Support), using
`tools/pi/hz_scan.sh`. Panel line rate = measured H × 1536 / active lines.

| input | measured H / V | panel line rate | result |
|---|---|---|---|
| 1600×1200 @ 50 (CVT) | 61.8 kHz / 49.9 Hz | 79.1 kHz | No Support |
| 1600×1200 @ 51 (CVT) | 63.1 / 51.0 | 80.8 | No Support |
| 1600×1200 @ 52 (CVT) | 64.4 / 52.0 | 82.4 | OK |
| 1600×1200 @ 53 (CVT, seen on the panel), 56 (CVT) | 65.7 (nominal), 69.5 / 53, 56 | 84–89 | OK |
| 1600×1200 @ 60 (DMT 51) | 75.0 / 60.0 | 96.0 | OK |
| 1600×1200 @ 60–64 (CVT reduced blanking) | 74.0–79.1 / 59.9–64.0 | 94.7–101.2 | OK |
| 1600×1200 @ 65 (CVT reduced blanking) | 80.5 / 65.1 | 103.0 | no picture (standby) |
| 1280×1024 @ 75 (DMT 36) | 80.0 / 75 (nominal; seen on the panel) | 120 | No Support |
| 1920×1080 @ 60 (CEA 16) | 67.5 / 60.0 | 96.0 | OK (16:9 stretched to 4:3) |
| 1920×1080 @ 50 (CEA 31) | 56.3 / 50.0 | 80.1 | No Support |
| 1920×1080 @ 30 / 24 (CEA 34 / 32) | 33.8 / 27.0 | 48 / 38 | No Support |
| **2048×1536 @ 54.8, 180 MHz (native, below)** | **84.6 / 54.8** | **84.6** | **OK, stable** |
| 2048×1536 @ 60.4, 205 MHz (the EDID's native timing) | 93.3 / 60.4, then drifting | 93.3 | locks, but unstable on a Pi 3 |

So with the stock firmware 50 Hz video is out with standard timings.

## Lowering the firmware's clock floor

The 190 MHz minimum at bank 7 `0xF072` is a plain constant (`MOV R7..R4, #0x0002E630`). Changing it to 50 000 kHz
(flash `0x7F073 = 50`, `0x7F075 = C3`, `0x7F077 = 00`, sector `0x7F000`) removes the "No Support" for low line
rates. The 220 MHz maximum stays. Board results after the patch (Raspberry Pi 3 source, test pattern on the panel):

| input | measured H / V | panel |
|---|---|---|
| 1080p50 (CEA 31) | 56.3 kHz / 50.0 Hz | OK |
| 720p50 (CEA 19) | 37.5 kHz / 50.0 Hz | OK |
| 1080p30 (CEA 34) | 33.8 kHz / 30.0 Hz | OK |
| 1080p24 (CEA 32) | 27.0 kHz / 24.0 Hz | OK |
| 1080p23.976 (custom, 74.176 MHz) | 27.0 kHz / 24.0 Hz (0.1 Hz resolution) | OK |

Below 23.0 Hz the separate resolution check (bank 2 `0xE69C`, compare with 230) still rejects the input. Modes above
the window (e.g. 1280×1024@75, 120 kHz panel line rate) still exceed the 220 MHz maximum. Raising that would
overclock the panel, so it was not tried.

### Upper limit, measured

Raspberry Pi 3 source, scaler state from DDC/CI, test pattern with the mode written on it:

| input | pixel clock | result |
|---|---|---|
| native 2048×1536 @ 60 Hz (H total 2128, V total 1545) | 197.3 MHz | OK |
| native @ 61, 62, 63 Hz | 200.6–207.1 MHz | OK (63 Hz watched on the panel) |
| native @ 64, 65 Hz | 210.4, 213.7 MHz | OK, watched on the panel; above the panel's 208 MHz DCLK maximum |
| native @ 66, 67, 68 Hz | 217.0–223.6 MHz | No Support |
| native @ 69 Hz | 226.9 MHz | scaler reports active and in range (VCP D6 = 1, timing status 0), **no picture** |
| 1024×768 (V total 806, 2× scaled = 1612 panel lines) @ 61, 62, 63 Hz | 66–68 MHz | OK |
| 1024×768 @ 64–69 Hz | 69–75 MHz | No Support |

The cut-off follows the 220 MHz D-clock maximum: panel clock ≈ panel H total (a little above 2128) × panel lines ×
refresh. A scaled mode has more panel lines per frame (1612 for 1024×768, 1600 for 1080p and 1600×1200), so it hits
the limit at a lower refresh than the native mode. The 69 Hz case shows that "active" over DDC/CI is not proof of a
picture: the D-clock check apparently passes again past some wrap-around, but the panel stays dark. The same caution
applies to native 2048×1536 at 24–50 Hz with the pixel clock lowered (37–77 kHz line rate): the scaler reports
active, but the panel was not watched, and the earlier test at 39.5 kHz was black.

Tall vertical blank instead of a low clock (native 2048×1536, 180 MHz, stock or patched firmware): 50 Hz (1692 lines)
OK, 48 Hz (1762 lines) no picture although the scaler reports active, 30 Hz (2820 lines) No Signal.

## Time to picture after a mode change

On a mode change (new resolution or refresh rate, or the signal dropping out) the stock firmware switched the eDP
panel off completely: it is built without the SDK's `_PANEL_POW_SEQ_FAST_MODE`, so `UserCommonInterfaceOsdResetProc`
(2:F116) and `SysModeSetUpDisplayInitialization` (3:EFAF) call `PANEL_OFF` (T4, T5, then the T6 off-time timer) instead
of `BACKLIGHT_OFF`. When the new mode was set up and the firmware had waited 100 ms before going active (3:E91B),
`BACKLIGHT_ON` powered the panel up again: T1, T2, eDP link training, then T3 as a blocking delay before the backlight
came on, after the picture was already there.

With the SDK's fast mode (the LBI firmware) the panel stays powered and only the backlight goes off; the stream is
re-enabled and T3 runs before the backlight comes back.

The LBI firmware for RTD2556T boards with the same LP097QX1 panel is built from the same vendor code; the functions
are the same, only the delays differ:

| delay (Realtek) | this board, stock | LBI | patched (`panel`) | LP097QX1 datasheet (Table 6, LGD numbering) | where |
|---|---|---|---|---|---|
| T1 panel power → PHY / HPD wait | 50 ms | 10 ms | 10 ms | T1 VCC rise 0.5–10 ms | 7:FE5A |
| T2 HPD wait (ends when HPD is high) | 100 ms | 100 ms | 200 ms | T2 VCC → HPD ≤ 200 ms | 7:FE61 |
| T3 picture → backlight (delay after a mode change, timer after panel power-on) | 600 ms | 100 ms | 200 ms | T8 ≥ 200 ms | 7:FE68, 2:D0C9 |
| T4 backlight off → video off | 20 ms | 20 ms | 200 ms | T9 ≥ 200 ms | 7:FE6F |
| T5 | 40 ms | 40 ms | 40 ms | | |
| T6 panel off → on again | 1100 ms | 600 ms | 600 ms | T6 ≥ 500 ms | 2:D110 |
| wait before active | 100 ms | 100 ms | 20 ms | 3:E93B |
| HDMI packet-detect wait | 130 ms | 130 ms | 70 ms | 3:AA7B |

The patched panel delays follow the panel datasheet; LBI's 100 ms T3 is shorter than the datasheet's T8. They only
run when the panel is powered on or off (start, power saving), not on a mode change.

The HDMI detection timers (130 ms packet detect, 45 ms video detect, 0.5 / 1 / 2 s judge and search timers) are the
same in both firmwares, and so is the 90 ms frame-wait timeout (`_TIMER_WAIT_EVENT_TIMEOUT`, unchanged).

The 130 ms packet-detect wait is in the SDK with the comment "Wait at least 3 frame for HW auto update color depth
value": three frames at 23 Hz, for deep-colour sources. The patch waits 70 ms, three frames at 43 Hz and up and two at
30 Hz. 8-bit sources do not depend on it: the colour depth is only read from the General Control Packet, and without
a deep-colour value there it is 8 bits. A Raspberry Pi 3 sends 8-bit (the board reads `P2_B4` = 0), and the MiSTer
configures its ADV7513 for 8-bit input with the GC packet disabled (Main_MiSTer `video.cpp`: register `0x16` =
`0b00111000`, `0x40` = 0). The board's EDID does advertise 30- and 36-bit deep colour (HDMI VSDB byte 6 = `0x38`), so
a PC may choose it; the 8-bit panel gains nothing from it.

The patch goes one step further than the fast mode: the panel stays powered and the backlight stays on through a mode
change (the two `PANEL_OFF` calls are skipped, and so is the backlight-off on a D-clock change in the free-run setup,
3:E5F1). The mode change has no panel power cycle and no T4 or T3 wait at all; the eDP stream keeps running and the
free run shows the black background while the new mode is set up. A short flash while the clock changes would be
possible (that is why the vendor switched the backlight off); none was seen in testing.

Traced with a temporary logger (waits, timers, frame waits and panel power actions with a millisecond timestamp,
read over the debug port), after the signal returns at 30 Hz: about 100 ms until the source is found, a 130 ms HDMI
packet-detect delay, 8 frame waits to measure the mode, about 17 frame waits to set it up, the 20 ms wait, then the
picture. The frame waits take half as long at 60 Hz. While there is no input the setup also runs into the 90 ms
frame-wait timeout a few times (about 300 ms), which only matters when the signal is back sooner.

Four of the display-setting frame waits (`ScalerTimerWaitForEvent(_EVENT_DEN_STOP)` before loading the scaling
coefficients, a colour adjustment, the highlight window and one more table, at 2:F252, 5:DDF9, 3:C572, 5:ECDC) only
keep the load out of the visible frame; the patch skips them (four frames). No tearing was seen. After the display
setting, `SysJudgeCheckStatus` ran the interlace check a second time (two more frames) and reset to search if the
result changed; the patch skips this double check (3:D767), so an interlaced source keeps the first check's result.
The remaining frame waits are needed: measuring the mode (2 raw, 2 auto-function, 2 interlace, 2 input-region frames),
fine-tuning the D-clock for the line-buffer frame sync (8) and checking the first line (3).

Traced again with all changes, from the moment the signal loss is noticed: search at 306 ms (the signal came back at
about 300 ms), packet wait 70 ms, measuring 469–696 ms, display setting 745–1097 ms, active at 1174 ms (1351 ms
before the frame-wait, double-check and packet-wait changes).

Measured with the Raspberry Pi switching its HDMI output off and on (`vcgencmd display_power`, 2048×1536 at 30 Hz)
while polling the DDC/CI timing report every 47 ms: the scaler does not answer while the firmware is in a blocking
step, so the end of the last unanswered stretch marks the backlight coming on. It ended 1.86 s after the signal
returned with the stock delays (7 runs, 1857–1865 ms), 1.31–1.45 s with the LBI delays (6 runs; also after a 10 s
outage in which the panel switched off), 1.26–1.42 s with the backlight kept on and the 20 ms wait (5 runs) and
0.96–1.05 s with the panel kept powered as well (5 runs) and 0.79–0.84 s without the four frame waits (6 runs): about
1 s sooner than stock. The rest is the scaler finding and setting up the mode; at 60 Hz the
frame waits in that setup take half as long as at 30 Hz.

## VRR: what limits it

With a line buffer, VRR means a constant line rate and a stretched vertical blank. The SDK's FreeSync path for this
mode only raises the frame-sync watchdog (`ScalerMDomainSetDisplayFormat`, board 3:9FA1: watchdog = DV total + 64,
written to display-format port 0x0B). At 48 Hz / 1762 lines the scaler is correct: P0_28 = `0B` (frame sync),
watchdog 1826, fixed DV total 1827 (`tools/rtd_isp_regs.py`). The picture is lost in the panel.

The panel reports MSA-ignore support (DPCD `0x007 = C0`, `tools/rtd_isp_dpcd.py` reads DPCD over the scaler's AUX
channel). The firmware has the code to set it but compiled it to 0 (board 1:988E–98D1). A 3-byte patch
(1:9892 `64 40 70 03` → `23 00 60 03`) makes it set DPCD `0x107` bit 7 when the panel supports it, and `0x107` then
reads `80`. 1762 lines still give no picture, so MSA ignore is not the limit.

What does limit it is the **duration of the vertical blank**, not the line count. The eDP link stays trained in every
case (DPCD `0x202–0x204 = 77 77 01`), but the panel goes dark:

| panel timing | V blank | blank time | result |
|---|---|---|---|
| 1080p24 / 1080p30 (1600 lines at 38–48 kHz) | 64 lines | 1.3–1.7 ms | OK |
| native 50 Hz (1692 lines at 84.6 kHz) | 156 lines | 1.84 ms | OK |
| native 48 Hz (1762 lines at 84.6 kHz) | 226 lines | 2.67 ms | black |
| native 24 Hz, low clock (1646 lines at 39.5 kHz) | 110 lines | 2.78 ms | black |

The panel tolerates very low line rates (long lines) but blanks once the vertical blank lasts more than roughly
2–2.6 ms. The panel reports no PSR (DPCD `0x070 = 00`, eDP caps `0x700 = 00`). VRR over a line buffer stretches
exactly that blank. At the highest usable line rate (~101 kHz, active ≈ 15.2 ms) the window is about 58–64 Hz.

The Laser Bear firmware (RL6432 + DDR1) does not set MSA ignore either: it writes DPCD `0x107` as
`(x & EF) | SSC<<4` (lbi 0:E8BD). Its display-format code has a free-run-from-memory branch with panel totals
0x0614 / 0x063E (1556 / 1598 lines, lbi 3:9940–99B6). Outside the panel's window it runs the panel from DDR at its
own short-blank timing, repeating frames. That is how a frame-buffered board covers 40 Hz, and this board cannot.

## Panel-native 2048×1536 from a Raspberry Pi 3

With native input the rows map 1:1, so the input H frequency itself must be about 82–101 kHz. With minimal
horizontal blanking that means **at least ~175 MHz pixel clock whatever the refresh rate**. A lower refresh only
adds blank lines. The Pi 3's default limit is 162 MHz, but it outputs 180 MHz cleanly once the limit is raised.

`config.txt` (legacy firmware display stack, no `vc4-kms-v3d`):

```
gpu_mem=64
# no start_file=start_cd.elf / fixup_file=fixup_cd.dat (see below)
framebuffer_width=2048
framebuffer_height=1536
max_framebuffer_width=2048
max_framebuffer_height=1536
framebuffer_depth=32
hdmi_force_hotplug=1
hdmi_group=2
hdmi_mode=87
# 2048 + 16/32/32 = 2128 total, 1536 + 3/5/1 = 1545 total, 197.27 MHz -> 92.7 kHz, 60.0 Hz
hdmi_timings=2048 0 16 32 32 1536 0 3 5 1 0 0 0 60 0 197265600 1
hdmi_pixel_freq_limit=230000000
```

60 Hz at 197.27 MHz gives a 92.7 kHz panel line rate, the datasheet's typical value (92.9 kHz), and runs stable on a
Pi 3 with this minimal blanking. The earlier choice, 55 Hz at 180 MHz (`... 55 0 180000000 1`), also works but sits
at the panel's lower edge (about 190–199 MHz, under its 202 MHz minimum). The EDID's old 205 MHz timing with a wider
H blank was the unstable one.

Checked with a test pattern of 1-px line gratings (`tools/pi/hz_pattern.sh`): the lines are crisp at 2048×1536
with no moire, so the image is truly 1:1.

### Gotchas

- **Memory:** a 2048×1536×32 framebuffer is 12.6 MB. With `gpu_mem=16` and with `gpu_mem=32` (full
  firmware) the kernel log shows `bcm2708_fb: Failed to set screen_base ... err -12` and there is no
  `/dev/fb0`. `gpu_mem=64` works.
- **Cut-down firmware:** `start_cd.elf` + `fixup_cd.dat` only work with `gpu_mem=16`. **With `gpu_mem=32` and the
  cut-down pair the Pi does not boot at all**, and recovery means editing `config.txt` on the SD card in another
  machine. Remove the `start_file` / `fixup_file` lines before raising `gpu_mem`. Boot time with the full
  `start.elf` was not noticeably longer here.
- **Framebuffer size cap:** without `max_framebuffer_width/height` the firmware gave a 1920×1280 framebuffer
  (scaled by the Pi, so not 1:1).
- **Kiosk apps** that power HDMI down when idle (`vcgencmd display_power 0`) make every mode look "dead" in a test.
- **60 Hz drops the signal under load:** with the 60 Hz / 197 MHz timing, a kiosk that copies a full 12.6 MB frame
  into `/dev/fb0` (a cover-art change) made the converter lose the input for a few seconds (red LED, backlight off)
  about every other change: most likely a Pi 3 scanout underflow. The same panel at **30 Hz** (same totals,
  `... 30 0 98632800 1`, 46.4 kHz line rate) has not dropped since. For a mostly static picture 30 Hz shows no
  difference. Before the backlight fix ([backlight-adapter.md](backlight-adapter.md)) these drops were easy to
  miss, because the backlight stayed lit.
  Stop them and draw a pattern (`PI_STOP=... tools/pi/hz_pattern.sh`).
- **Anything that paints a pre-rendered image into `/dev/fb0`** (boot splash, initramfs hooks) has to match the
  new framebuffer size.

## How the scan works

`tools/pi/hztest.sh` appends a `# HZTEST` block to `config.txt` (the last setting wins), reboots cleanly, waits for
ssh, then removes the block again on request. `hz_scan.sh` loops over modes and reads the scaler state with
`tools/ddc_status.py` 5 s and 20 s after each boot, so the panel does not need to be watched. Back up
`config.txt` before you start.

## Sharpness at native resolution

At 1:1 (no scaling) only the horizontal scaler runs (`P0_32` = `01`, scale factors `0FFFFF`), with a 1:1 coefficient
table chosen by the Sharpness setting. The five stock tables (SDK levels 0, 2, 4, 6, 8) are 3-tap kernels
`[12 %, 75 %, 12 %]`, `[8, 85, 8]`, `[2, 96, 2]`, `[−4, 108, −4]`, `[−9, 118, −9]`; none is pixel-exact. The middle one
(flash `0x72A70`, 128 bytes) was replaced by the identity `[0, 1024, 0]`, so Sharpness 0 (the menu now shows −2 … 2)
gives pixel-exact output; checked with 1-px gratings, single-pixel lines and a checkerboard.

For letterbox and pillarbox limits see [aspect-ratio.md](aspect-ratio.md).

