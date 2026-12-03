; LED colour while the OSD menu is open (bank 7, free space 7:FF00).
; UserInterfaceKeyPadLedControl 7:DF78 -> LJMP LEDW. The requested state is kept in XDATA DDFD; while the menu
; is open (DC61:DC62 != 0) the red states 1 (search), 3 (power saving) and 5 (no-support saving) show as
; 2 (active). LEDAPP re-applies the kept state; bank 1 calls it when the menu opens or closes.
; Uses only A, R0, DPTR and CY, like the original function.
LEDW:   MOV DPTR,#0xDDFD
        MOV A,R7
        MOVX @DPTR,A
LEDAPP: MOV DPTR,#0xDC61
        MOVX A,@DPTR
        MOV R0,A
        INC DPTR
        MOVX A,@DPTR
        ORL A,R0
        MOV R0,A
        MOV DPTR,#0xDDFD
        MOVX A,@DPTR
        CJNE R0,#0x00,OPEN
        SJMP GO
OPEN:   CJNE A,#0x01,O3
        SJMP ACT
O3:     CJNE A,#0x03,O5
        SJMP ACT
O5:     CJNE A,#0x05,GO
ACT:    MOV A,#0x02
GO:     CJNE A,#0x0E,G1
G1:     JNC GRET
        LJMP 0xDF7E             ; original dispatch on A (MOV DPTR,#DF85 ...)
GRET:   RET
