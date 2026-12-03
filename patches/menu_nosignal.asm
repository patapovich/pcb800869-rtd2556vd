; OSD menu also without a picture (PCB800869, bank 1 free space at 0xFF00).
; Mode states (SysModeGetModeState): 3 active, 4 no support, 5 no signal, 6 power saving.
; MENUGATE replaces LCALL A159 at 1:A09A (menu key in OSD state 0). Return A = 0 -> open the main menu.
;   modes 3/4/5: open. Mode 6: wake the display (SysPowerSetTargetPowerStatus(NORMAL) if status is SAVING) and
;   do not open; a second press opens the menu while the panel shows "no signal".
;   Fake power saving (mode 6 but power status NORMAL, e.g. after the auto switch to the Type-C input):
;   PanelPowerAction(BACKLIGHT_ON) (powers the panel too), arm timer 6 (3 s) so the power-saving chain
;   resumes after the menu closes, and open the menu.
; PSHOOK replaces LCALL FDB9 (OSD off) at 1:79C8 (event "show power saving", timer 6) and 1:79DD (event
;   "go to power saving", timer 7). While a menu is open (DC61:DC62 != 0) it re-arms timer 6 for 3 s and ends
;   the event (1:7A5F clears DC63 and returns), so the menu stays and power saving waits until it is closed.
; Called: A159 (FDB9 + R7 = mode, A = mode ^ 3), 0342 SysPowerGetPowerStatus (R7: 1 off, 2 normal, 3 saving),
;   0F54 SysPowerSetTargetPowerStatus(R7), 03B4 ScalerTimerActiveTimerEvent(R6:R7 ms, R5 event).

MENUGATE:
        LCALL 0xA159
        MOV A,R7
        CJNE A,#0x06,MG1
        LCALL 0x0342
        CJNE R7,#0x03,MGFAKE
        MOV R7,#0x02
        LCALL 0x0F54
MGNO:   LJMP PEND
MG1:    ADD A,#0xFD
        CJNE A,#0x03,MG2
MG2:    JC MGOK
        SJMP MGNO               ; modes 0-2 (and 7/8): remember the press, open later
        RET
MGOK:   CLR A
        RET

PSHOOK:
        MOV DPTR,#0xDC61
        MOVX A,@DPTR
        JNZ PSOPEN
        INC DPTR
        MOVX A,@DPTR
        JNZ PSOPEN
        LJMP 0xFDB9
PSOPEN: POP ACC
        POP ACC
        MOV R5,#0x06
        MOV R7,#0xB8
        MOV R6,#0x0B
        LCALL 0x03B4
        LJMP 0x7A5F

MGFAKE: MOV R7,#0x02
        LCALL 0x048C
        MOV R5,#0x06
        MOV R7,#0xB8
        MOV R6,#0x0B
        LCALL 0x03B4
        CLR A
        RET

; --- v3 (bank 1 0xFFD9): pending "open menu" flag, XDATA DDFE = A5 (unreferenced byte above the highest used, DDC7)
PEND:   MOV DPTR,#0xDDFE
        MOV A,#0xA5
        MOVX @DPTR,A
        MOV A,#0x01
        RET
NSHOOK: LCALL 0x7A78            ; no-signal / no-cable event tail (1:7973): backlight on, then open if pending
        MOV DPTR,#0xDDFE
        MOVX A,@DPTR
        CJNE A,#0xA5,NSR
        CLR A
        MOVX @DPTR,A
        MOV DPTR,#0xDC61
        MOVX @DPTR,A
        INC DPTR
        INC A
        MOVX @DPTR,A
        LCALL 0xE711
        LCALL 0xAE68
NSR:    RET
