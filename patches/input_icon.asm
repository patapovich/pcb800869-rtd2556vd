; Input page: the selection icon showed the active port even in Auto. Now: Auto -> icon at the Auto row (Y7),
; fixed -> USB-C (Y3) / HDMI (Y5) as before. 1:D4CE "LCALL 0312" -> LCALL ICON, 1:D4D1 -> SJMP 1:D4E9.
ICON:   LCALL 0x0E4C            ; R7 = scan type
        MOV A,R7
        JZ FIX
        LCALL 0x46E7
        MOV R7,#0x07
        LJMP 0xAF39
FIX:    LCALL 0x0312            ; R7 = input port
        CJNE R7,#0x03,F4
        LCALL 0x46E7
        MOV R7,#0x03
        LJMP 0xAF39
F4:     CJNE R7,#0x04,FRET
        LCALL 0x46E7
        MOV R7,#0x05
        LJMP 0xAF39
FRET:   RET
