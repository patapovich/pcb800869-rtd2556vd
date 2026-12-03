# Backlight: the YKLZJB-V2 adapter

## Problem

On "no signal" the PCB800869 goes to power saving (red LED), but the panel backlight stays lit.

## What the converter does

The board firmware does switch the backlight off: `UserCommonInterfacePanelPowerAction` (board build bank 2
`0xD09E`) drives `FE23` (pin 79, active-low BL_EN) high, and `ScalerMcuPwmControl` (bank 0 `0x6F1F`) disables PWM0
and releases the PWM pins (`FF48 &= 0xC0`, `FFF2 |= 0x3F`). The vendor configuration keeps PWM0 off in power save
and power down (`_PWM0_PSAV_EN` / `_PWM0_PDOW_EN` off).

## What the adapter does: nothing with either signal

Tested on the running converter:

- Power saving (BL_EN off, PWM released): the backlight stays on.
- DDC/CI `setvcp 10 0` with the OSD "Backlight sensor" off: the value sticks (Get VCP returns 0, firmware PWM
  30/255), and the brightness does not change at all.
- With "Backlight sensor" on, the firmware rewrites PWM0 from the light-sensor ADC every loop, which explains
  earlier contradictory tests.

So the YKLZJB-V2 boost converter ignores both the scaler's BL_EN and its PWM. Its enable input is evidently
strapped on. No firmware patch on the converter can turn the backlight off.

## Proposed hardware mod (not done yet)

![YKLZJB-V2 test points](images/yklzjb-v2-test-points.jpg)

1. Use continuity measurements to find which boost-IC pin is EN and how it is strapped. R5 (0 Ω) looks like the EN
   strap; R4 is unpopulated.
2. Remove the strap. Drive EN from a Raspberry Pi GPIO (e.g. GPIO17) through 1 kΩ, with 100 kΩ from EN to GND so
   the backlight is off while the Pi boots. Connect the grounds.
3. On the Pi, set the pin to output high at boot (`gpio=17=op,dh`) and switch it with the kiosk's display on/off
   commands.

Measure the EN voltage and the IC pinout before wiring anything: the adapter runs the boost from the panel supply.
