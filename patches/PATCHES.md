

## Rocker + / − adjusts the brightness on the first press

With the menu closed, the first press of + or − only opened the brightness window, and holding the key did nothing
until it was pressed again: the OSD dispatcher turns key repeat on (`DC65` bit 3) only for keys that arrive while a
menu is already open. `QA` opens the window, turns repeat on and passes the same key to the brightness handler
(state `0x88`, 1:E3E4). Source: [quick_adjust.asm](quick_adjust.asm).

| flash | bank:addr | old | new |
|---|---|---|---|
| `0x1A0E6` | 1:A0E6 | `9b d0` | `ff c6` |
| `0x1FFC6` | 1:FFC6 | `19 bytes` | `19 bytes of code (see sources)` |
