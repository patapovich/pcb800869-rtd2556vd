; Pending menu (DDFE = A5) with power status normal:
;   mode 6 (fake power saving: the wake left the mode in power saving, e.g. HDMI without cable) -> MGFAKE
;     1:FF3E (backlight/panel on + timer 6 so power saving resumes after the menu) and open;
;   mode 2 (search), 4 (no support), 5 (no signal) -> backlight/panel on and open;
;   otherwise the v1 code (1:25D7, modes 3-5 without the panel call). Open = v1 sequence at 1:25E9.
; OSD state 0 handler 1:A07A -> LJMP PRE2.
PRE2:   MOV DPTR,#0xDDFE
        MOVX A,@DPTR
        CJNE A,#0xA5,OLD
        LCALL 0x0342            ; R7 = power status
        CJNE R7,#0x02,OLD
        LCALL 0x0F4E            ; R7 = mode state
        MOV A,R7
        CJNE A,#0x06,N6
        LCALL 0xFF3E            ; MGFAKE
        SJMP OPEN
N6:     ADD A,#0xFB             ; mode - 5
        JZ GO
        INC A                   ; mode - 4
        JZ GO
        ADD A,#0x02             ; mode - 2
        JNZ OLD
GO:     MOV R7,#0x02
        LCALL 0x048C            ; PanelPowerAction(BACKLIGHT_ON)
OPEN:   LJMP 0x25E9
OLD:    LJMP 0x25D7
