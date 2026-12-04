# Firmware patches

Sources and a byte list of the changes made to this board's firmware. **The addresses are for this board build**
(dumped 2026-12-03); other PCB800869 builds differ ([../docs/firmware.md](../docs/firmware.md)). No firmware image is
included: make your own backup and work from it.

- [CHANGES.md](CHANGES.md): what the patches change, by feature
- [manifest.json](manifest.json): the changes for [`../tools/rtd_patcher.py`](../tools/rtd_patcher.py), grouped by feature, new bytes plus a
  SHA-256 of the original bytes ([how to patch your board](../docs/patching.md))
- [PATCHES.md](PATCHES.md): every change, in the order written, as flash offset, old and new bytes
- [asm8051.py](asm8051.py): minimal two-pass 8051 assembler for the instructions these patches use
- [emu8051.py](emu8051.py): minimal 8051 emulator used to test the new code with the firmware calls stubbed
- [dis8051.py](dis8051.py): compact 8051 disassembler (full opcode table) used to check the written bytes

| source | location | purpose |
|---|---|---|
| [auto_aspect.asm](auto_aspect.asm) | 8:7000, from 7:FC32 | Aspect Full / Auto ([../docs/aspect-ratio.md](../docs/aspect-ratio.md)) |
| [aspect_fix.asm](aspect_fix.asm) | 8:75C0, from 8:7032 | Auto / Full: a full-height window that is too fast for the panel is shown smaller instead of No Support |
| [aspect_modes.asm](aspect_modes.asm) | 8:7400, from 8:700D; text 2:266B | Aspect 16:9 / 5:4 / 1:1, Auto when the timing cannot show them |
| [keyscan.asm](keyscan.asm), [keyscan_threshold.asm](keyscan_threshold.asm) | 2:FF00, 2:FF90, from 2:E4F6 | keypad scan and debounce ([../docs/keypad.md](../docs/keypad.md)) |
| [menu_nosignal.asm](menu_nosignal.asm) | 1:FF00 (tail at 1:FFD9) | menu key and power saving ([../docs/osd-menu.md](../docs/osd-menu.md)) |
| [menu_fastopen.asm](menu_fastopen.asm) | 1:25D7, from 1:A07A | open the menu when the mode settles; DCR off |
| [input_auto.asm](input_auto.asm) | 1:FF4E | Input page Auto row and draw |
| [sharpness_text_bank1.asm](sharpness_text_bank1.asm), [sharpness_text_bank2.asm](sharpness_text_bank2.asm) | 1:2601, 2:FF70 | Sharpness -2 … 2 |
| [led_menu_bank7.asm](led_menu_bank7.asm), [led_menu_bank1.asm](led_menu_bank1.asm) | 7:FF00 from 7:DF78, 1:263D from 1:74DF | LED shows the active colour while the menu is open |
| [input_fixed.asm](input_fixed.asm) | 1:2671, from 1:BDB2 | a fixed input (HDMI / USB-C) is no longer switched by cable events ([../docs/usb-c.md](../docs/usb-c.md)) |
| [input_icon.asm](input_icon.asm) | 1:2686, from 1:D4CE | Input page icon on Auto when auto scan is on |
| [menu_fastopen_v4.asm](menu_fastopen_v4.asm) | 1:26AE, from 1:A07A | menu opens at once while searching, without signal, or in fake power saving |
| [messages_menu.lst](messages_menu.lst) (listing) | 1:7E03, hooks 1:6C5A, 1:79E7, 1:79CB, 1:FFE2 | Other → Messages Off/On for the input-name / no-signal messages |
| [led_setting_bank1.asm](led_setting_bank1.asm), [led_setting_bank7.asm](led_setting_bank7.asm) | 1:7E53 (state 0x3A, hooks 1:6C02, 1:6C5A), 7:FF2F from 7:FF26 | Other → LED Off/On; brightness changes keep the Messages bit |
| [quick_adjust.asm](quick_adjust.asm) | 1:FFC6 from 1:A0E5 | rocker + / − with the menu closed adjusts the brightness on the first press, repeat while held |
| – (bytes only) | 7:FE5A, 7:FE61, 7:FE68, 7:FE6F, 2:D0C9, 2:D110, 3:E5F1, 3:E93A, 2:F119, 3:EFB5, 3:AA7B, 2:F252, 5:DDF9, 3:C572, 5:ECDC, 3:D767 | panel power-sequence delays per the panel datasheet, four frame waits and the interlace double check skipped, panel and backlight kept on through a mode change, 20 ms active wait, 70 ms HDMI packet-detect wait ([../docs/refresh-and-native-mode.md](../docs/refresh-and-native-mode.md)) |
| [pwm_var.asm](pwm_var.asm) | 2:26A8, 3:26B1, 7:266B, from x:2631 / x:2642 | variable software-PWM frequency (K table by duty) |
| [backlight_pwm.lst](backlight_pwm.lst) (listing) | ISR in all banks, 25D7 in banks 2/3/7, 3:FF00, 8:7180, 8:7200, 1:FFC0 | software PWM on the backlight enable, brightness = backlight, coalesced saves ([../docs/backlight-adapter.md](../docs/backlight-adapter.md)) |

Writing: build the 4 KB sector from your own current flash content, then
`tools/rtd_isp_write.py patch SECTOR new.bin orig.bin` (it refuses if the flash differs from `orig.bin`, verifies,
and restores the original on a verify failure). Write new code blocks before the hooks that jump to them.
