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
