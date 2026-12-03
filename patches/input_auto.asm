; Input page with Auto Select (PCB800869, bank 1 free space after MENUGATE/PSHOOK/MGFAKE, from 0xFF4E).
; Rows: USB-C (Y3, state 0x26), HDMI (Y5, 0x27), Auto Select (Y7, 0x25, vendor-hidden SDK row), Return (Y9, 0x2E).
; Highlight row = Y - 1. Cursor icon at column 0x15: 4910 + F39E erases at the old Y, 4896 + AF39 draws at the new Y.
; Scan type (DAFF bits 1-4): 0E4C get, 0C42 set; 0 = fixed port, 1 = auto. The no-signal / no-cable OSD events
; no longer force auto (their LCALL 7A7E is removed), so HDMI / USB-C stay fixed; Auto Select (state 0x25 enter,
; original 1:A969) sets auto.

AUTOROW:                        ; state 0x25 handler (table entry 1:2B11)
        MOV DPTR,#0xDC64
        MOVX A,@DPTR
        CJNE A,#0x01,AR2
        LCALL 0x4826            ; up -> HDMI (0x27)
        MOV A,#0x27
        MOVX @DPTR,A
        LCALL 0x4910
        MOV R5,#0x15
        MOV R7,#0x07
        LCALL 0xF39E
        LCALL 0x4896
        MOV R5,#0x15
        MOV R7,#0x05
        LCALL 0xAF39
        LCALL 0x4802
        MOV R3,#0x14
        MOV R5,#0x04
        MOV R7,#0x0B
        LJMP 0x117C
AR2:    CJNE A,#0x02,AR3
        LCALL 0x4826            ; down -> Return (0x2E)
        MOV A,#0x2E
        MOVX @DPTR,A
        LCALL 0x4910
        MOV R5,#0x15
        MOV R7,#0x07
        LCALL 0xF39E
        LCALL 0x4896
        MOV R5,#0x15
        MOV R7,#0x09
        LCALL 0xAF39
        LCALL 0x4802
        MOV R3,#0x14
        MOV R5,#0x08
        MOV R7,#0x0B
        LJMP 0x117C
AR3:    LJMP 0xA969             ; enter / back: original Auto Select handler

NEWDRAW:                        ; tail of the Input page draw (1:D500 LJMP here). The Input window is narrow:
                                ; short label "Auto" (text 0x5C, the renamed aspect 16:9 slot), no value column.
        MOV DPTR,#0xD89C
        MOV A,#0x5C             ; "Auto"
        LCALL 0x4560
        MOV R7,#0x07
        LCALL 0xD50D            ; label at Y7, column 0x17
        LCALL 0x4178            ; "Return"
        MOV R3,#0x01
        MOV R5,#0x17
        MOV R7,#0x09
        LJMP 0x11A0             ; label at Y9
