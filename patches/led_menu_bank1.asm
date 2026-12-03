; Re-apply the LED state when the OSD menu opens or closes (bank 1, free space 1:263D).
; OSD dispatcher 1:74DF "MOV DPTR,#DC61" -> LCALL LEDCHK (returns with DPTR = DC61 as before).
; XDATA DDFC = A5 while the menu-open colour is applied. R0 is saved because the bank 7 code uses it.
LEDCHK: MOV DPTR,#0xDC61
        MOVX A,@DPTR
        MOV B,A
        INC DPTR
        MOVX A,@DPTR
        ORL A,B
        JZ CLOSED
        MOV DPTR,#0xDDFC
        MOVX A,@DPTR
        CJNE A,#0xA5,SETO
        SJMP DONE
SETO:   MOV A,#0xA5
        MOVX @DPTR,A
        SJMP REFR
CLOSED: MOV DPTR,#0xDDFC
        MOVX A,@DPTR
        CJNE A,#0xA5,DONE
        CLR A
        MOVX @DPTR,A
REFR:   PUSH AR0
        LCALL STUB7
        POP AR0
DONE:   MOV DPTR,#0xDC61
        RET
STUB7:  MOV DPTR,#0xFF05        ; bank 7 LEDAPP
        LJMP 0x024C             ; bank 7 call trampoline
