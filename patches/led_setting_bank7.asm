; LED setting (bank 7, after the menu-colour wrapper at 7:FF00): with D9C9 bit 6 set every LED request becomes
; state 0 (both LEDs off). 7:FF26 "CJNE A,#0x0E" -> LJMP GATE. Uses only A, R0, DPTR and CY.
GATE:   MOV R0,A
        MOV DPTR,#0xD9C9
        MOVX A,@DPTR
        ANL A,#0x40
        JZ KEEP
        MOV R0,#0x00
KEEP:   MOV A,R0
        CJNE A,#0x0E,G1
G1:     JNC GRET
        LJMP 0xDF7E             ; original dispatch on A
GRET:   RET
