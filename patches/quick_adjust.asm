; Rocker +/- with the menu closed: the first press already changes the brightness, and holding it repeats at once.
; The state 0 handler opens the brightness quick adjust (state 0x88) with "MOV R7,A / LJMP 9BD0" at 1:A0E4; now
; QA opens it, turns key repeat on (DC65 bit 3: the OSD dispatcher sets it only for keys pressed while a menu is
; already open) and runs the state 0x88 handler with the same key (DC64 unchanged), so the press adjusts one step
; and a held key keeps adjusting. Other quick-adjust states (volume 0x87 when the audio patch is left out) open as
; before. Free padding at 1:FFC6 (19 bytes).
QA:     CJNE R7,#0x88,QJ
        LCALL 0x9BD0
        MOV DPTR,#0xDC65
        MOVX A,@DPTR
        ORL A,#0x08
        MOVX @DPTR,A
        LJMP 0xE3E4
QJ:     LJMP 0x9BD0
