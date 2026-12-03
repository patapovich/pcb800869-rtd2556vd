
; Open the main menu as soon as the mode settles after a wake / search press (pending flag DDFE = A5),
; instead of waiting for the delayed no-signal OSD event. OSD state 0 handler 1:A07A -> LJMP PRE.
PRE:    MOV DPTR,#0xDDFE
        MOVX A,@DPTR
        CJNE A,#0xA5,PREX
        LCALL 0x0F4E            ; R7 = mode state
        MOV A,R7
        ADD A,#0xFD
        CJNE A,#0x03,P1
P1:     JNC PREX                ; only 3 active, 4 no support, 5 no signal
        CLR A
        MOV DPTR,#0xDDFE
        MOVX @DPTR,A
        MOV DPTR,#0xDC61
        MOVX @DPTR,A
        INC DPTR
        INC A
        MOVX @DPTR,A            ; OSD state 1 = main menu
        LCALL 0xE711
        LJMP 0xAE68
PREX:   MOV DPTR,#0xDC64        ; original first instruction of 1:A07A
        LJMP 0xA07D
