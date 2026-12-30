# Patch list

Every patch written to the board, in order, as byte changes against the 2026-12-03 board dump plus the
earlier patches. `B:XXXX` = bank B address XXXX; flash offset = `B*0x10000 + XXXX`. Code blocks longer than 24 bytes are
given by their source file. **The addresses are for this board build only** (see [../docs/firmware.md](../docs/firmware.md)).

Temporary debug-port patches (used for live XDATA reads and reverted) are not listed; see [../docs/ddc-i2c.md](../docs/ddc-i2c.md).

## Hide the input-name message

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x179EF` | 1:79EF | `70` | `80` |

## D-clock floor 190 -> 50 MHz

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x7F073` | 7:F073 | `30 7e e6 7d 02` | `50 7e c3 7d 00` |

## eDP MSA ignore

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x19892` | 1:9892 | `64 40 70` | `23 00 60` |

## Hide "Power Saving"

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x179CB` | 1:79CB | `7f 08 12 5c 2f` | `00 00 00 00 00` |

## Hide "No Signal" / "No Cable"

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x17975` | 1:7975 | `75` | `78` |

## Aspect Full/Auto (menu row, list, text, auto routine)

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x87000` | 8:7000 | `367 bytes` | `367 bytes of code/data (see sources)` |
| `0x7FC33` | 7:FC33 | `d9 d4 e0 54 07` | `70 00 02 02 5e` |
| `0x155D3` | 1:55D3 | `03` | `28` |
| `0x1560A` | 1:560A | `ef 64 01 4e 70 09 90 dc` | `90 dc 5b e4 f0 a3 f0 22` |
| `0x16C2B` | 1:6C2B | `e0` | `10` |
| `0x16D46` | 1:6D46 | `e0` | `10` |
| `0x17F16` | 1:7F16 | `3c` | `36` |
| `0x17F1E` | 1:7F1E | `06` | `04` |
| `0x1B138` | 1:B138 | `74 5d 12` | `02 b1 5f` |
| `0x1C295` | 1:C295 | `39` | `36` |
| `0x1C29D` | 1:C29D | `02` | `04` |
| `0x24E3E` | 2:4E3E | `59 bytes` | `59 bytes of code/data (see sources)` |

## Full letterboxes when stretch cannot fit

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x87006` | 8:7006 | `372 bytes` | `372 bytes of code/data (see sources)` |

## Sharpness level 2 = identity 1:1 table

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x72A90` | 7:2A90 | `95 bytes` | `95 bytes of code/data (see sources)` |

## Menu key without a picture + power-saving postpone

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x1FF00` | 1:FF00 | `62 bytes` | `62 bytes of code/data (see sources)` |
| `0x1A09B` | 1:A09B | `a1 59` | `ff 00` |
| `0x179C9` | 1:79C9 | `fd b9` | `ff 21` |
| `0x179DE` | 1:79DE | `fd b9` | `ff 21` |

## Backlight Sensor row removed, Aspect arrow colour, fake-PS wake

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x1F418` | 1:F418 | `15 f0 90 d8 88 14 12 48 07 12 4d a3` | `14 f0 12 48 02 00 00 00 00 12 4d b8` |
| `0x1FE4E` | 1:FE4E | `01` | `ff` |
| `0x1FF0C` | 1:FF0C | `05` | `31` |
| `0x1FF3E` | 1:FF3E | `ff ff ff ff ff ff ff ff ff ff ff ff ff ff ff ff` | `7f 02 12 04 8c 7d 06 7f b8 7e 0b 12 03 b4 e4 22` |
| `0x185DB` | 1:85DB | `12 44` | `80 0b` |
| `0x1861D` | 1:861D | `43 3c` | `41 5b` |
| `0x18629` | 1:8629 | `12 43` | `80 0b` |
| `0x1867B` | 1:867B | `90 d8` | `80 0b` |
| `0x18690` | 1:8690 | `0b` | `09` |
| `0x186F9` | 1:86F9 | `90 d9` | `80 10` |
| `0x1B6C7` | 1:B6C7 | `0a` | `08` |
| `0x1B835` | 1:B835 | `15 f0 90 d8 88 14 12 48 07` | `16 f0 12 48 02 00 00 00 00` |
| `0x16B9E` | 1:6B9E | `e0` | `10` |

## Input page with Auto Select; no forced auto scan

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x1FF4E` | 1:FF4E | `139 bytes` | `139 bytes of code/data (see sources)` |
| `0x12B12` | 1:2B12 | `a9 69` | `ff 4e` |
| `0x1793A` | 1:793A | `12 7a 7e` | `00 00 00` |
| `0x1795E` | 1:795E | `12 7a 7e` | `00 00 00` |
| `0x1AAD7` | 1:AAD7 | `07` | `09` |
| `0x1AAE1` | 1:AAE1 | `06` | `08` |
| `0x1ABC0` | 1:ABC0 | `2e` | `25` |
| `0x1D500` | 1:D500 | `12 41 78` | `02 ff a7` |
| `0x1E9CD` | 1:E9CD | `27` | `25` |
| `0x1E9D5` | 1:E9D5 | `07` | `09` |
| `0x1E9DF` | 1:E9DF | `05` | `07` |
| `0x1E9E9` | 1:E9E9 | `04` | `06` |
| `0x1E9F8` | 1:E9F8 | `07` | `09` |

## Input page: short "Auto" label

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x1FFAB` | 1:FFAB | `2c` | `5c` |
| `0x1FFB5` | 1:FFB5 | `36 bytes` | `36 bytes of code/data (see sources)` |

## Keypad scan rewrite (windows + 4-sample debounce)

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x2FF00` | 2:FF00 | `111 bytes` | `111 bytes of code/data (see sources)` |
| `0x2E4F6` | 2:E4F6 | `e4 ff fe` | `02 ff 00` |

## Pending menu-open flag after wake

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x1FF12` | 1:FF12 | `74 01 22` | `02 ff d9` |
| `0x1FF1C` | 1:FF1C | `74 01` | `80 f4` |
| `0x1FFD9` | 1:FFD9 | `35 bytes` | `35 bytes of code/data (see sources)` |
| `0x17974` | 1:7974 | `7a 78` | `ff e2` |

## Open the menu as soon as the mode settles

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x125D7` | 1:25D7 | `42 bytes` | `42 bytes of code/data (see sources)` |
| `0x1A07A` | 1:A07A | `90 dc 64` | `02 25 d7` |

## Sharpness shown as -2..2

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x2FF70` | 2:FF70 | `29 bytes` | `29 bytes of code/data (see sources)` |
| `0x2FFC0` | 2:FFC0 | `ff ff ff ff ff ff ff ff ff ff ff ff ff ff` | `08 0d ff 08 0c ff 01 0b ff 01 0c ff 01 0d` |
| `0x12601` | 1:2601 | `41 bytes` | `41 bytes of code/data (see sources)` |
| `0x28116` | 2:8116 | `87 94` | `ff 70` |
| `0x13A77` | 1:3A77 | `40 80` | `26 13` |
| `0x13B0D` | 1:3B0D | `40 80` | `26 13` |
| `0x153D5` | 1:53D5 | `58 2f` | `26 13` |
| `0x15485` | 1:5485 | `58 37` | `26 0a` |
| `0x16931` | 1:6931 | `41 eb 7d 2d 7f 0b 12 11 94` | `26 01 00 00 00 00 00 00 00` |

## Picture page: Eco and DCR rows removed, DCR forced off

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x125FB` | 1:25FB | `90 dc 64 02 a0 7d` | `02 26 30 00 00 00` |
| `0x12607` | 1:2607 | `0b` | `07` |
| `0x12630` | 1:2630 | `ff ff ff ff ff ff ff ff ff ff ff ff ff` | `90 d9 d4 e0 54 ef f0 90 dc 64 02 a0 7d` |
| `0x1676F` | 1:676F | `12 44` | `80 0b` |
| `0x1677C` | 1:677C | `12 44` | `80 0b` |
| `0x167BE` | 1:67BE | `43 3c` | `41 5b` |
| `0x167CA` | 1:67CA | `12 43` | `80 0b` |
| `0x167D8` | 1:67D8 | `43 3c` | `41 5b` |
| `0x167E4` | 1:67E4 | `12 43` | `80 0b` |
| `0x167FE` | 1:67FE | `12 43` | `80 0b` |
| `0x16818` | 1:6818 | `12 43` | `80 0b` |
| `0x1687E` | 1:687E | `18` | `0c` |
| `0x16887` | 1:6887 | `90 d8 9c 74 22 12 41 7d 7f 09 12 69 4b 90 d8` | `12 41 78 7d 15 7f 09 12 69 53 00 00 00 80 15` |
| `0x168EF` | 1:68EF | `90 d9` | `80 39` |
| `0x1B9A0` | 1:B9A0 | `10` | `0f` |
| `0x1C1F7` | 1:C1F7 | `0e` | `0d` |
| `0x1C1FF` | 1:C1FF | `08` | `04` |
| `0x1C20E` | 1:C20E | `0c` | `08` |
| `0x1D030` | 1:D030 | `0a` | `06` |
| `0x1D710` | 1:D710 | `0c` | `08` |
| `0x1F04A` | 1:F04A | `0a` | `06` |

## Centre key 8 samples

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x2FF3C` | 2:FF3C | `b4 03 00` | `12 ff 90` |
| `0x2FF90` | 2:FF90 | `ff ff ff ff ff ff ff ff ff ff ff ff ff ff ff` | `fe ef b4 02 05 ee b4 07 00 22 ee b4 03 00 22` |

## Sharpness adjust highlight row

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x1C1B5` | 1:C1B5 | `0a` | `06` |
| `0x1C1CE` | 1:C1CE | `11 94` | `26 0a` |

>> manifest note: the `edid` group now applies the corrected EDID with audio kept (and deep colour cleared);
>> the `edid_noaudio` group, owned by the `audio` feature, removes the audio blocks. The tables below record the
>> original flashing order.

## EDID without audio

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x258DB` | 2:58DB | `28 f1` | `20 b1` |
| `0x258ED` | 2:58ED | `92 bytes` | `92 bytes of code/data (see sources)` |
| `0x25958` | 2:5958 | `4d` | `53` |
| `0x259DB` | 2:59DB | `28 f1` | `20 b1` |
| `0x259ED` | 2:59ED | `92 bytes` | `92 bytes of code/data (see sources)` |
| `0x25A58` | 2:5A58 | `4d` | `53` |

## Audio page removed, + opens brightness

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x16B84` | 1:6B84 | `08` | `06` |
| `0x18BE1` | 1:8BE1 | `08` | `06` |
| `0x19167` | 1:9167 | `08` | `06` |
| `0x1A016` | 1:A016 | `05` | `06` |
| `0x1A024` | 1:A024 | `06` | `04` |
| `0x1A032` | 1:A032 | `04` | `62` |
| `0x1A041` | 1:A041 | `74` | `22` |
| `0x1A0C7` | 1:A0C7 | `87` | `88` |
| `0x1AEEA` | 1:AEEA | `7b ff` | `80 0c` |
| `0x1AF02` | 1:AF02 | `08` | `06` |
| `0x1AF10` | 1:AF10 | `0a` | `08` |
| `0x1AF1E` | 1:AF1E | `0c` | `0a` |
| `0x1B60F` | 1:B60F | `0a` | `08` |
| `0x1C95E` | 1:C95E | `08` | `06` |
| `0x1D496` | 1:D496 | `0a` | `08` |
| `0x1F648` | 1:F648 | `08` | `06` |
| `0x1F657` | 1:F657 | `12 48 26 74 03 f0 02 b1 a6` | `02 f2 e3 00 00 00 00 00 00` |
| `0x1F678` | 1:F678 | `0c` | `0a` |
| `0x1F6E9` | 1:F6E9 | `03 f0 02 b1 a6` | `04 f0 02 6b 79` |

## "TypecCharge" label -> "Power to USB-C"

Text 0x64 (12 language copies, `FF`-separated). The font has no "w" glyph of its own; `4B 4C` is the two-cell "w".
English copy: `29 43 4b 4c 39 46 01 48 43 01 2e 2c 1b 08 1c` = "Power to USB-C"; the other 11 copies "USB-C".

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x2515E` | 2:515E | `83 bytes` | `83 bytes of text (see above)` |
| `0x251B2` | 2:51B2 | `29 bytes` | `29 bytes of text (see above)` |

## Corrected EDID (range, timings, size, name)

Both copies (Type-C at `0x25859`, HDMI at `0x25959`); generated by `tools/edid_patch.py`, content in
[../docs/edid.md](../docs/edid.md).

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x2586E` | 2:586E | `3c 22` | `14 0f` |
| `0x2587C` | 2:587C | `a5 4b` | `21 08` |
| `0x25883` | 2:5883 | `71 4f` | `01 01` |
| `0x25889` | 2:5889 | `77 80` | `81 40` |
| `0x2588F` | 2:588F | `14 50 00 96` | `0f 4d 00 50` |
| `0x25897` | 2:5897 | `30` | `10` |
| `0x2589B` | 2:589B | `55 50 21` | `c5 93 00` |
| `0x258B8` | 2:58B8 | `54 59 50 45 43 0a 20 20 20` | `4c 50 30 39 37 51 58 31 0a` |
| `0x258CA` | 2:58CA | `38 56 1e 71 1e` | `17 3c 0f 5f 14` |
| `0x258D8` | 2:58D8 | `36` | `3d` |
| `0x258F4` | 2:58F4 | `3d` | `2d` |
| `0x258F9` | 2:58F9 | `02 3a` | `58 4d` |
| `0x258FF` | 2:58FF | `2d 40` | `a4 41` |
| `0x25903` | 2:5903 | `25 00 55 50 21` | `35 00 c5 93 00` |
| `0x25917` | 2:5917 | `55 50 21` | `c5 93 00` |
| `0x25929` | 2:5929 | `55 50 21` | `c5 93 00` |
| `0x2593B` | 2:593B | `55 50 21` | `c5 93 00` |
| `0x25958` | 2:5958 | `53` | `2a` |
| `0x2596E` | 2:596E | `3c 22` | `14 0f` |
| `0x2597C` | 2:597C | `a5 4b` | `21 08` |
| `0x25983` | 2:5983 | `71 4f` | `01 01` |
| `0x25989` | 2:5989 | `77 80` | `81 40` |
| `0x2598F` | 2:598F | `14 50 00 96` | `0f 4d 00 50` |
| `0x25997` | 2:5997 | `30` | `10` |
| `0x2599B` | 2:599B | `55 50 21` | `c5 93 00` |
| `0x259B8` | 2:59B8 | `48 44 4d 49 0a 20 20 20 20` | `4c 50 30 39 37 51 58 31 0a` |
| `0x259CA` | 2:59CA | `38 56 1e 71 1e` | `17 3c 0f 5f 14` |
| `0x259D8` | 2:59D8 | `bc` | `80` |
| `0x259F4` | 2:59F4 | `3d` | `2d` |
| `0x259F9` | 2:59F9 | `02 3a` | `58 4d` |
| `0x259FF` | 2:59FF | `2d 40` | `a4 41` |
| `0x25A03` | 2:5A03 | `25 00 55 50 21` | `35 00 c5 93 00` |
| `0x25A17` | 2:5A17 | `55 50 21` | `c5 93 00` |
| `0x25A29` | 2:5A29 | `55 50 21` | `c5 93 00` |
| `0x25A3B` | 2:5A3B | `55 50 21` | `c5 93 00` |
| `0x25A58` | 2:5A58 | `53` | `2a` |

## LED colour while the menu is open

[led_menu_bank7.asm](led_menu_bank7.asm) at 7:FF00 (hook 7:DF78), [led_menu_bank1.asm](led_menu_bank1.asm) at 1:263D (hook 1:74DF).

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x1263D` | 1:263D | `52 bytes` | `52 bytes of code (see sources)` |
| `0x174DF` | 1:74DF | `90 dc 61` | `12 26 3d` |
| `0x7DF78` | 7:DF78 | `ef b4 0e` | `02 ff 00` |
| `0x7FF00` | 7:FF00 | `47 bytes` | `47 bytes of code (see sources)` |

## Type-C: U3 mode off (4 DP lanes)

U3-mode getter 7:FC7A (`D9DD` bit 0) always returns U3 OFF: pin assignments C/E only, multi-function not preferred. (A first attempt changed 7:FB9F, a different getter; it was reverted, so only the net change is listed.)

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x7FC85` | 7:FC85 | `54` | `74` |

## Type-C: DP 1.2 (HBR2)

DP-version getter 7:EEFE returns 1.2 for the default setting: DPCD `0x0001` = `0x14` (HBR2) instead of `0x0A` (HBR).

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x7EF20` | 7:EF20 | `11` | `12` |

## Fixed input holds; vendor "last plugged wins" only in Auto

[input_fixed.asm](input_fixed.asm) at 1:2671 (hook 1:BDB2); 1:BE49 no longer forces the scan type to fixed.

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x12671` | 1:2671 | `ff ff ff ff ff ff ff ff ff ff ff ff ff ff ff ff ff ff ff ff ff` | `ef c0 e0 12 0e 4c ef 70 03 d0 e0 22 d0 e0 ff 90 d8 7c 02 bd b5` |
| `0x1BDB2` | 1:BDB2 | `90 d8 7c` | `02 26 71` |
| `0x1BE49` | 1:BE49 | `e4 ff 12 0c 42` | `00 00 00 00 00` |

## Input page icon shows Auto

[input_icon.asm](input_icon.asm) at 1:2686 (hook 1:D4CE).

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x12686` | 1:2686 | `40 bytes` | `40 bytes of code (see sources)` |
| `0x1D4CF` | 1:D4CF | `03 12 bf 03` | `26 86 80 16` |

## Menu opens at once during the search / no signal / fake power saving

[menu_fastopen_v4.asm](menu_fastopen_v4.asm) at 1:26AE; the OSD state 0 hook 1:A07A now jumps there (it falls back to the earlier code at 1:25D7).

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x126AE` | 1:26AE | `47 bytes` | `47 bytes of code (see sources)` |
| `0x1A07B` | 1:A07B | `25 d7` | `26 ae` |

## "TypeC" input label -> "USB-C"

Text 0x67, 12 language copies (`2d 4e 44 39 1c` -> `2e 2c 1b 08 1c`).

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x24FC5` | 2:4FC5 | `2d 4e 44 39` | `2e 2c 1b 08` |
| `0x24FCB` | 2:4FCB | `2d 4e 44 39` | `2e 2c 1b 08` |
| `0x24FD1` | 2:4FD1 | `2d 4e 44 39` | `2e 2c 1b 08` |
| `0x24FD7` | 2:4FD7 | `2d 4e 44 39` | `2e 2c 1b 08` |
| `0x24FDD` | 2:4FDD | `2d 4e 44 39` | `2e 2c 1b 08` |
| `0x24FE3` | 2:4FE3 | `2d 4e 44 39` | `2e 2c 1b 08` |
| `0x24FE9` | 2:4FE9 | `2d 4e 44 39` | `2e 2c 1b 08` |
| `0x24FEF` | 2:4FEF | `2d 4e 44 39` | `2e 2c 1b 08` |
| `0x24FF5` | 2:4FF5 | `2d 4e 44 39` | `2e 2c 1b 08` |
| `0x24FFB` | 2:4FFB | `2d 4e 44 39` | `2e 2c 1b 08` |
| `0x25001` | 2:5001 | `2d 4e 44 39` | `2e 2c 1b 08` |
| `0x25007` | 2:5007 | `2d 4e 44 39` | `2e 2c 1b 08` |

## PWM0 at 20 kHz (no effect)

Written before the adapter was understood. PWM0 reaches no pin in this build, so these change nothing; they are still
in the flash. (A PWM0 polarity patch at 3:F7D8 written at the same time is replaced by the brightness hook below.)

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x2D153` | 2:D153 | `68 7c 01` | `20 7c 4e` |
| `0x2D1A1` | 2:D1A1 | `68 7c 01` | `20 7c 4e` |
| `0x7E355` | 7:E355 | `f0 7c 00` | `20 7c 4e` |

## Backlight: software PWM on BL_EN, brightness = backlight, saves coalesced

Net change against the state after the USB-C label patch. Sources and comments:
[backlight_pwm.lst](backlight_pwm.lst); background: [../docs/backlight-adapter.md](../docs/backlight-adapter.md).
Needs the R4 bridge on the YKLZJB-V2 adapter.

Timer1 interrupt, identical in all nine banks (vector 0x001B, gaps 0x0016 and 0x0026, the unused Timer1 stub at
0x00C7, padding at 0x1EF2):

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x00016` | 0:0016 | `ff ff ff ff ff 02 00 c7 ff ff ff ff ff` | `c0 83 80 0c ff c2 8f c0 e0 c0 82 80 f3` |
| `0x00026` | 0:0026 | `ff ff ff ff ff` | `90 ff 4b 01 c7` |
| `0x000C7` | 0:00C7 | `26 bytes` | `26 bytes of code/data (see sources)` |
| `0x01EF2` | 0:1EF2 | `ff ff ff ff ff ff ff ff ff` | `d2 bb d0 83 d0 82 d0 e0 32` |
| `0x10016` | 1:0016 | `ff ff ff ff ff 02 00 c7 ff ff ff ff ff` | `c0 83 80 0c ff c2 8f c0 e0 c0 82 80 f3` |
| `0x10026` | 1:0026 | `ff ff ff ff ff` | `90 ff 4b 01 c7` |
| `0x100C7` | 1:00C7 | `26 bytes` | `26 bytes of code/data (see sources)` |
| `0x11EF2` | 1:1EF2 | `ff ff ff ff ff ff ff ff ff` | `d2 bb d0 83 d0 82 d0 e0 32` |
| `0x20016` | 2:0016 | `ff ff ff ff ff 02 00 c7 ff ff ff ff ff` | `c0 83 80 0c ff c2 8f c0 e0 c0 82 80 f3` |
| `0x20026` | 2:0026 | `ff ff ff ff ff` | `90 ff 4b 01 c7` |
| `0x200C7` | 2:00C7 | `26 bytes` | `26 bytes of code/data (see sources)` |
| `0x21EF2` | 2:1EF2 | `ff ff ff ff ff ff ff ff ff` | `d2 bb d0 83 d0 82 d0 e0 32` |
| `0x30016` | 3:0016 | `ff ff ff ff ff 02 00 c7 ff ff ff ff ff` | `c0 83 80 0c ff c2 8f c0 e0 c0 82 80 f3` |
| `0x30026` | 3:0026 | `ff ff ff ff ff` | `90 ff 4b 01 c7` |
| `0x300C7` | 3:00C7 | `26 bytes` | `26 bytes of code/data (see sources)` |
| `0x31EF2` | 3:1EF2 | `ff ff ff ff ff ff ff ff ff` | `d2 bb d0 83 d0 82 d0 e0 32` |
| `0x40016` | 4:0016 | `ff ff ff ff ff 02 00 c7 ff ff ff ff ff` | `c0 83 80 0c ff c2 8f c0 e0 c0 82 80 f3` |
| `0x40026` | 4:0026 | `ff ff ff ff ff` | `90 ff 4b 01 c7` |
| `0x400C7` | 4:00C7 | `26 bytes` | `26 bytes of code/data (see sources)` |
| `0x41EF2` | 4:1EF2 | `ff ff ff ff ff ff ff ff ff` | `d2 bb d0 83 d0 82 d0 e0 32` |
| `0x50016` | 5:0016 | `ff ff ff ff ff 02 00 c7 ff ff ff ff ff` | `c0 83 80 0c ff c2 8f c0 e0 c0 82 80 f3` |
| `0x50026` | 5:0026 | `ff ff ff ff ff` | `90 ff 4b 01 c7` |
| `0x500C7` | 5:00C7 | `26 bytes` | `26 bytes of code/data (see sources)` |
| `0x51EF2` | 5:1EF2 | `ff ff ff ff ff ff ff ff ff` | `d2 bb d0 83 d0 82 d0 e0 32` |
| `0x60016` | 6:0016 | `ff ff ff ff ff 02 00 c7 ff ff ff ff ff` | `c0 83 80 0c ff c2 8f c0 e0 c0 82 80 f3` |
| `0x60026` | 6:0026 | `ff ff ff ff ff` | `90 ff 4b 01 c7` |
| `0x600C7` | 6:00C7 | `26 bytes` | `26 bytes of code/data (see sources)` |
| `0x61EF2` | 6:1EF2 | `ff ff ff ff ff ff ff ff ff` | `d2 bb d0 83 d0 82 d0 e0 32` |
| `0x70016` | 7:0016 | `ff ff ff ff ff 02 00 c7 ff ff ff ff ff` | `c0 83 80 0c ff c2 8f c0 e0 c0 82 80 f3` |
| `0x70026` | 7:0026 | `ff ff ff ff ff` | `90 ff 4b 01 c7` |
| `0x700C7` | 7:00C7 | `26 bytes` | `26 bytes of code/data (see sources)` |
| `0x71EF2` | 7:1EF2 | `ff ff ff ff ff ff ff ff ff` | `d2 bb d0 83 d0 82 d0 e0 32` |
| `0x80016` | 8:0016 | `ff ff ff ff ff 02 00 c7 ff ff ff ff ff` | `c0 83 80 0c ff c2 8f c0 e0 c0 82 80 f3` |
| `0x80026` | 8:0026 | `ff ff ff ff ff` | `90 ff 4b 01 c7` |
| `0x800C7` | 8:00C7 | `26 bytes` | `26 bytes of code/data (see sources)` |
| `0x81EF2` | 8:1EF2 | `ff ff ff ff ff ff ff ff ff` | `d2 bb d0 83 d0 82 d0 e0 32` |

Library (banks 2, 3, 7; bank 3 also holds the save deferral) and the backlight on/off hooks:

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x225D7` | 2:25D7 | `148 bytes` | `148 bytes of code/data (see sources)` |
| `0x2D0E4` | 2:D0E4 | `90 fe 23 74 01 f0` | `12 25 d7 00 00 00` |
| `0x2D13D` | 2:D13D | `e4 90 fe 23 f0` | `12 25 e2 00 00` |
| `0x2D15B` | 2:D15B | `e4 90 fe 23 f0` | `12 25 e2 00 00` |
| `0x2D17A` | 2:D17A | `90 fe 23 74 01 f0` | `12 25 d7 00 00 00` |
| `0x325D7` | 3:25D7 | `217 bytes` | `217 bytes of code/data (see sources)` |
| `0x725D7` | 7:25D7 | `148 bytes` | `148 bytes of code/data (see sources)` |
| `0x7D795` | 7:D795 | `90 fe 23 04 f0` | `12 25 d7 00 00` |

Brightness = backlight (UserAdjustBrightness, PWM0 duty writer, DDC/CI VCP 0x10 set and get, duty table, freeze /
resume):

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x3DD7C` | 3:DD7C | `90 d8 7d` | `02 ff 3d` |
| `0x3F7D8` | 3:F7D8 | `c3 74 ff 9f ff 90 ff 4a ef f0 22` | `02 ff 2d ef f0 02 26 07 00 00 00` |
| `0x3FF00` | 3:FF00 | `221 bytes` | `221 bytes of code/data (see sources)` |
| `0x832EB` | 8:32EB | `90 d8 8e` | `02 71 80` |
| `0x85712` | 8:5712 | `90 d9 c9` | `02 72 00` |
| `0x87180` | 8:7180 | `30 bytes` | `30 bytes of code/data (see sources)` |
| `0x87200` | 8:7200 | `38 bytes` | `38 bytes of code/data (see sources)` |
| `0x87230` | 8:7230 | `100 bytes` | `100 bytes of code/data (see sources)` |

Brightness/contrast saves coalesced, BL_EN held during saves (main-loop dispatcher call 1:FE46):

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x1FE47` | 1:FE47 | `78 dc` | `ff c0` |
| `0x1FFC0` | 1:FFC0 | `ff ff ff ff ff ff` | `90 26 6b 02 02 04` |

The PWM period factor K (84, about 341 Hz) was the immediate of the two `MOV B,#K` at 2631 and 2642
in banks 2, 3 and 7 (now a table, see "Variable PWM frequency" below). The duty table at 3:FF4A (101 bytes, percent → duty /255):
13 14 14 15 16 17 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 34 35 36 38 39 40 42 43 45 46 48 49 51 53 54 56 58 60
62 63 65 67 69 71 73 76 78 80 82 84 87 89 91 94 96 99 102 104 107 110 112 115 118 121 124 127 130 133 136 139 143 146
149 153 156 160 163 167 170 174 178 182 185 189 193 197 201 206 210 214 218 223 227 232 236 241 245 250 255.
4:FF00–FF6B holds an earlier, unused variant; nothing calls it.

## DDC/CI brightness not saved

A VCP 0x10 set no longer posts the brightness save (a flash save stalls the MCU and blinks the software-PWM backlight).

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x87197` | 8:7197 | `90` | `22` |

## Other page: Messages Off / On

The Language row becomes "Messages"; the setting (`D9C9` bit 7) gates the input-name, Power Saving, No Signal and No
Cable messages. Listing: [messages_menu.lst](messages_menu.lst). The backlight code (3:FF20) now leaves `D9C9` alone.

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x16C5B` | 1:6C5B | `43 27 70 07 12` | `7e 14 02 6d 35` |
| `0x179CB` | 1:79CB | `00 00 00` | `12 7e 3d` |
| `0x179E7` | 1:79E7 | `90 dc 61 e0 70 02 a3 e0 80 6e` | `12 7e 2f 50 73 00 00 00 00 00` |
| `0x17E05` | 1:7E05 | `d0 e0 ff 54 0f fd 7c 00` | `c9 e0 64 80 f0 12 7e 14` |
| `0x17E0F` | 1:7E0F | `68 bytes` | `68 bytes of code/data (see sources)` |
| `0x1FFE3` | 1:FFE3 | `7a 78` | `7e 48` |
| `0x24032` | 2:4032 | `25 35 42 3b 49 35 3b 39` | `26 39 47 47 35 3b 39 47` |
| `0x24F5F` | 2:4F5F | `1e 42 3b 40 3d 47 3c` | `28 3a 3a ff 28 42 01` |
| `0x3FF20` | 3:FF20 | `c9 e4 f0 a3 ef f0` | `ca ef f0 00 00 00` |

## Other page: LED Off / On, and Messages kept after brightness changes

A new "LED" row between Power to USB-C and Reset; Reset and Return move down one row (the window has six rows, like
the vendor Picture page). The row is OSD state `0x3A` (the unused language-list state) and uses text `0x22` (was
"DCR", now "LED"). The setting is `D9C9` bit 6 (set = LEDs off); the bank 7 LED wrapper turns every LED request into
state 0 (both LEDs off) while it is set. Sources: [led_setting_bank1.asm](led_setting_bank1.asm) (1:7E53, the
dead rest of the language-list code), [led_setting_bank7.asm](led_setting_bank7.asm) (7:FF2F).

Bug fix in the same change: leaving the brightness adjust (1:DB8E) wrote the old brightness word to `D9C9:D9CA`,
which cleared the Messages bit after every brightness change in the menu. That writer and three other vendor
backlight-word writers (1:4BC0, 1:5408, 1:DA12) now leave `D9C9` alone and write only `D9CA`.

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x12B51` | 1:2B51 | `ce 07` | `7e ab` |
| `0x14BC4` | 1:4BC4 | `f0` | `00` |
| `0x1540C` | 1:540C | `f0` | `00` |
| `0x16C03` | 1:6C03 | `41 5b 7d 14` | `7e 53 80 0f` |
| `0x16C4A` | 1:6C4A | `09` | `0b` |
| `0x16C56` | 1:6C56 | `0b` | `0d` |
| `0x16C5C` | 1:6C5C | `14` | `81` |
| `0x17E53` | 1:7E53 | `164 bytes` | `164 bytes of code (see sources)` |
| `0x17F0F` | 1:7F0F | `0a` | `0c` |
| `0x1C2A4` | 1:C2A4 | `35` | `3a` |
| `0x1DA12` | 1:DA12 | `f0` | `00` |
| `0x1DB92` | 1:DB92 | `f0` | `00` |
| `0x1F5FE` | 1:F5FE | `3c` | `3a` |
| `0x1F606` | 1:F606 | `06` | `08` |
| `0x1F615` | 1:F615 | `0a` | `0c` |
| `0x1F75E` | 1:F75E | `08` | `0a` |
| `0x23570` | 2:3570 | `1d 1c 2b` | `25 1e 1d` |
| `0x7FF26` | 7:FF26 | `b4 0e 00` | `02 ff 2f` |
| `0x7FF2F` | 7:FF2F | `21 bytes` | `21 bytes of code (see sources)` |

## Rocker + / − adjusts the brightness on the first press

With the menu closed, the first press of + or − only opened the brightness window, and holding the key did nothing
until it was pressed again: the OSD dispatcher turns key repeat on (`DC65` bit 3) only for keys that arrive while a
menu is already open. `QA` opens the window, turns repeat on and passes the same key to the brightness handler
(state `0x88`, 1:E3E4). Source: [quick_adjust.asm](quick_adjust.asm).

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x1A0E6` | 1:A0E6 | `9b d0` | `ff c6` |
| `0x1FFC6` | 1:FFC6 | `19 bytes` | `19 bytes of code (see sources)` |

## Aspect 16:9 / 5:4 / 1:1

The Aspect list shows the vendor's five values again (Full, Auto, 16:9, 5:4, 1:1): the option list draws all rows
and up / down step through 0 … 4, which undoes the two-value toggle of "Aspect Full/Auto". Text `0x5D` (the vendor's
"4:3", which on this 4:3 panel equals Full) points to a new "16:9" block at 2:266B. Values 2 … 7 of the auto-aspect
routine jump to `EXTRA` (8:7400), which sets the 16:9, 5:4 or 1:1 window only when the line-buffer frame sync can show
it and otherwise runs Auto. Source: [aspect_modes.asm](aspect_modes.asm).

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x155D3` | 1:55D3 | `28` | `03` |
| `0x1560A` | 1:560A | `90 dc 5b e4 f0 a3 f0 22` | `ef 64 01 4e 70 09 90 dc` |
| `0x1B138` | 1:B138 | `02 b1 5f` | `74 5d 12` |
| `0x2266B` | 2:266B | `60 bytes` | `0c 11 15 14 ff` × 12 ("16:9" in the 12 language copies) |
| `0x2872E` | 2:872E | `4e` | `26` |
| `0x28732` | 2:8732 | `7a` | `6b` |
| `0x8700D` | 8:700D | `14 24 fd` | `02 74 00` |
| `0x87400` | 8:7400 | `446 bytes` | `446 bytes of code (see sources)` |

## Panel power-sequence delays as in the LBI firmware

T3 (picture → backlight on) is a blocking delay after every mode change and a timer after panel power-on; T6 is
the minimum panel-off time, T1 the delay from panel power to the eDP link. Values from the LBI firmware for the same
panel.

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x7FE5B` | 7:FE5B | `32` | `0a` |
| `0x7FE69` | 7:FE69 | `58 7e 02` | `64 7e 00` |
| `0x2D0CA` | 2:D0CA | `58 7e 02` | `64 7e 00` |
| `0x2D111` | 2:D111 | `4c 7e 04` | `58 7e 02` |

## Backlight on through a mode change, 20 ms wait before active

`SysModeSetFreeRun` (3:E5C6) switched the eDP backlight off whenever the D-clock changed; the jump now always skips
that call. `SysJudgeGetActiveWaitTime` (3:E91B) returns 20 ms instead of 100 ms for HDMI, DVI and DP.

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x3E5F1` | 3:E5F1 | `60` | `80` |
| `0x3E93B` | 3:E93B | `64` | `14` |

## Panel kept powered through a mode change

`UserCommonInterfaceOsdResetProc` (2:F116) and `SysModeSetUpDisplayInitialization` (3:EFAF) called `PANEL_OFF` (this
build has no `_PANEL_POW_SEQ_FAST_MODE`); both calls are skipped.

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x2F119` | 2:F119 | `40` | `80` |
| `0x3EFB5` | 3:EFB5 | `40` | `80` |

## HDMI packet-detect wait 70 ms

`ScalerTMDSRx3HdmiPacketDetect` waited 130 ms (SDK: three frames at 23 Hz for the deep-colour depth update).

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x3AA7C` | 3:AA7C | `82` | `46` |

## EDID: no deep colour

Both EDIDs (HDMI at 2:5859, USB-C at 2:5959): HDMI VSDB flags byte `0x38` (DC_36bit, DC_30bit, DC_Y444) → `0x00`,
extension checksum adjusted.

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x258F3` | 2:58F3 | `38` | `00` |
| `0x25958` | 2:5958 | `2a` | `62` |
| `0x259F3` | 2:59F3 | `38` | `00` |
| `0x25A58` | 2:5A58 | `2a` | `62` |

## Panel delays per the LP097QX1 datasheet

On top of the LBI values above: T3 (picture → backlight, LGD T8 ≥ 200 ms) 100 → 200 ms, T2 (HPD wait, LGD T2 ≤ 200 ms)
100 → 200 ms, T4 (backlight off → video off, LGD T9 ≥ 200 ms) 20 → 200 ms.

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x7FE62` | 7:FE62 | `64` | `c8` |
| `0x7FE69` | 7:FE69 | `64` | `c8` |
| `0x7FE70` | 7:FE70 | `14` | `c8` |
| `0x2D0CA` | 2:D0CA | `64` | `c8` |

## Four frame waits skipped in the display setting

`MOV R7,#20h; LCALL 06F0` (`ScalerTimerWaitForEvent(_EVENT_DEN_STOP)`) → `MOV R7,#20h; SETB C; NOP; NOP` (the wait's
"event seen" result). They only kept a table load out of the visible frame.

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x2F254` | 2:F254 | `12 06 f0` | `d3 00 00` |
| `0x5DDFB` | 5:DDFB | `12 06 f0` | `d3 00 00` |
| `0x3C574` | 3:C574 | `12 06 f0` | `d3 00 00` |
| `0x5ECDE` | 5:ECDE | `12 06 f0` | `d3 00 00` |

## Interlace double check skipped

`SysJudgeCheckStatus` (3:D752) ran `ScalerMeasureInterlaceCheck` (3:AD98, two IVS waits) again after the display setting
and reset to search if the result changed. The VGA-only skip is now unconditional; the double-check flag is still
cleared (3:D78A).

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x3D767` | 3:D767 | `60 21` | `80 21` |

## Variable PWM frequency

The reload calculation (x:262F in banks 2, 3 and 7) took K = 84 for every duty. `MOV B,#54h` at x:2631 and x:2642
now call `GETK` / `GETK2`, which take K from a 16-entry table by duty >> 4 (ON pulse ≥ 75 µs, OFF ≥ 41 µs, else
1.91 kHz). Source: [pwm_var.asm](pwm_var.asm), 36 bytes per bank.

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x22631` | 2:2631 | `75 f0 54` | `12 26 b8` |
| `0x22642` | 2:2642 | `75 f0 54` | `12 26 c6` |
| `0x226A8` | 2:26A8 | `36 bytes` | `36 bytes of code/data (see sources)` |
| `0x32631` | 3:2631 | `75 f0 54` | `12 26 c1` |
| `0x32642` | 3:2642 | `75 f0 54` | `12 26 cf` |
| `0x326B1` | 3:26B1 | `36 bytes` | `36 bytes of code/data (see sources)` |
| `0x72631` | 7:2631 | `75 f0 54` | `12 26 7b` |
| `0x72642` | 7:2642 | `75 f0 54` | `12 26 89` |
| `0x7266B` | 7:266B | `36 bytes` | `36 bytes of code/data (see sources)` |

## Auto / Full: smaller window instead of No Support

The auto-aspect exit `LJMP DONE` (8:7032) jumps to `NDONE` (8:75C0): a full-height window whose output line rate is
above 101.0 kHz is shrunk to the largest height the frame sync can show, same shape, centred. Source:
[aspect_fix.asm](aspect_fix.asm).

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x87033` | 8:7033 | `71 2c` | `75 c0` |
| `0x875C0` | 8:75C0 | `203 bytes` | `203 bytes of code (see sources)` |

## Volatile status-register writes (no blink at settings saves)

The seven `JNB 20h.7` (SST flag) branches of the vendor's status-register write functions in bank 4 are NOPed, so
every write takes the EWSR path (`FF60` type `0x88` / `0x90`, opcode from `FF63` = `50h`): on the ZB25VQ80 a volatile
status-register write.

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x4F431` | 4:F431 | `30 07 05` | `00 00 00` |
| `0x4F442` | 4:F442 | `30 07 05` | `00 00 00` |
| `0x4F693` | 4:F693 | `30 07 05` | `00 00 00` |
| `0x4F938` | 4:F938 | `30 07 05` | `00 00 00` |
| `0x4F952` | 4:F952 | `30 07 05` | `00 00 00` |
| `0x4FA7A` | 4:FA7A | `30 07 05` | `00 00 00` |
| `0x4FAD5` | 4:FAD5 | `30 07 05` | `00 00 00` |
