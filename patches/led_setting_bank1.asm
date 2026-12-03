; Other page: LED Off / On row (OSD state 0x3A, the unused language-list state), between Power to USB-C and Reset.
; Rows now: Messages Y3, Aspect Y5, Power to USB-C Y7, LED Y9, Reset Y11, Return Y13 (the window has six rows, as
; the vendor Picture page had). Setting: D9C9 bit 6 = LEDs off (Reset loads 0: LEDs on). Code in the dead rest of
; the old language-list branch (1:7E53..7F02).
; Hooks: 1:6C02 -> LCALL FRM / SJMP 6C16 (row marks), 1:6C5A -> LCALL OTHX (LED label + values),
;        handler table 1:2B50 (state 0x3A) -> LEDH.
FRM:    LCALL 0x433C            ; row 0x0A (LED): value marks like Power to USB-C
        LCALL 0x4161
        MOV R5,#0x14
        MOV R7,#0x0A
        LCALL 0xAF39
        LCALL 0x4343
        LCALL 0x4161
        MOV R5,#0x29
        MOV R7,#0x0A
        LCALL 0xAF39
        LCALL 0x415B            ; rows 0x0C (Reset) and 0x0E (Return): no value marks
        MOV R5,#0x14
        MOV R7,#0x0C
        LCALL 0xAF39
        LCALL 0x415B
        MOV R5,#0x14
        MOV R7,#0x0E
        LJMP 0xAF39
OTHX:   LCALL 0x7E14            ; Messages value
        MOV DPTR,#0xD89C        ; LED label (text 0x22, was "DCR"), row 9
        MOV A,#0x22
        LCALL 0x417D
        MOV R7,#0x09
        LCALL 0x6D66
LEDVAL: MOV DPTR,#0xD9C9        ; value: text 0x51 "Off" when bit 6 set, 0x52 "On" otherwise
        MOVX A,@DPTR
        ANL A,#0x40
        JZ LV0
        MOV A,#0x51
        SJMP LV1
LV0:    MOV A,#0x52
LV1:    LCALL 0x417A
        MOV R3,#0x01
        MOV R5,#0x2D
        MOV R7,#0x09
        LJMP 0x11A0
LEDH:   MOV DPTR,#0xDC64        ; key: 0 OK, 1 up, 2 down, 3 exit
        MOVX A,@DPTR
        JZ LTOG
        DEC A
        JZ LUP
        DEC A
        JZ LDN
        DEC A
        JZ LEX
        RET
LEX:    LJMP 0x7F24             ; same exit as the Messages row
LTOG:   MOV DPTR,#0xD9C9
        MOVX A,@DPTR
        XRL A,#0x40
        MOVX @DPTR,A
        LCALL LEDVAL
        PUSH AR0
        LCALL 0x266B            ; bank 7 LEDAPP: apply now
        POP AR0
        MOV DPTR,#0xDC63        ; save the OSD user data
        MOV A,#0x0D
        MOVX @DPTR,A
        RET
LUP:    LCALL 0x4826
        MOV A,#0x3C             ; Power to USB-C, highlight row 6
        MOVX @DPTR,A
        LCALL 0x4802
        MOV R3,#0x14
        MOV R5,#0x06
        SJMP LHL
LDN:    LCALL 0x4826
        MOV A,#0x35             ; Reset, highlight row 0x0A
        MOVX @DPTR,A
        LCALL 0x4802
        MOV R3,#0x14
        MOV R5,#0x0A
LHL:    MOV R7,#0x0B
        LJMP 0x117C
