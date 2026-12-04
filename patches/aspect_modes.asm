; Aspect modes 16:9 / 5:4 / 1:1 for PCB800869 (RTD2556VD), bank 8 free space at 0x7400.
; Entered from the auto-aspect routine (8:700D, its old "ORIG" branch) with A = D9D4 & 7 = 2..7.
; OSD aspect values (D9D4 bits 0-2): 0 Full, 1 Auto (both handled by auto_aspect at 8:7000),
;   2 16:9 (text 0x5D, was "4:3": on a 4:3 panel that equalled Full), 3 5:4, 4 1:1, 5-7 = Auto.
; Each mode is applied only when the line-buffer frame sync can show it, else the Auto routine runs:
;   DVtotal = inVT * outVH / inVH >= 1553           (SDK ScalerMDomainFSLineBufferDclkDvtotalCheck)
;   line rate = inHF * outVH / inVH <= 101.0 kHz     (panel DCLK ~216 MHz at DHtotal 2128)
;   V blank = (DVtotal - 1536) / line rate <= 2.0 ms (panel goes dark at ~2.6 ms, OK at 1.84 ms)
; Like Auto, it edits g_stMDomainOutputData and returns FULL (R7 = 0) through auto_aspect DONE.
; Input (g_stMDomainInputData): flags DA10 (bit 2 interlace), HFreq DA11 (0.1 kHz), HWidth DA15, VTotal DA1D,
; VHeight DA21. Output: HStart DA29, HWidth DA2B, VStart DA33, VHeight DA35. Panel 2048 x 1536.
; Scratch XDATA DDF4/DDF5 = outHW, DDF6/DDF7 = outVH (above the highest vendor byte DDC7).
; Uses auto_aspect: AUTO 0x7018, DONE 0x712C, SHL1 0x714C, DIV 0x715A.

EXTRA:  MOV A,R0
        PUSH ACC
        MOV A,R1
        PUSH ACC
        MOV A,R2
        PUSH ACC
        MOV A,R3
        PUSH ACC
        MOV A,R4
        PUSH ACC
        MOV A,R5
        PUSH ACC
        MOV A,R6
        PUSH ACC
        PUSH B
        LCALL XWORK
        JC XOK
        POP B
        POP ACC
        MOV R6,A
        POP ACC
        MOV R5,A
        POP ACC
        MOV R4,A
        POP ACC
        MOV R3,A
        POP ACC
        MOV R2,A
        POP ACC
        MOV R1,A
        POP ACC
        MOV R0,A
        LJMP 0x7018
XOK:    LJMP 0x712C

XNO:    CLR C
        RET
XWORK:  ; panel window must be the full 2048 x 1536
        MOV DPTR,#0xDA2B
        MOVX A,@DPTR
        CJNE A,#0x08,XNO
        INC DPTR
        MOVX A,@DPTR
        JNZ XNO
        MOV DPTR,#0xDA35
        MOVX A,@DPTR
        CJNE A,#0x06,XNO
        INC DPTR
        MOVX A,@DPTR
        JNZ XNO
        ; interlaced input (field timing) -> Auto
        MOV DPTR,#0xDA10
        MOVX A,@DPTR
        ANL A,#0x04
        JNZ XNO
        MOV DPTR,#0xD9D4
        MOVX A,@DPTR
        ANL A,#0x07
        CJNE A,#0x02,X1
        ; 16:9 -> 2048 x 1152
        MOV R2,#0x08
        MOV R3,#0x00
        MOV R4,#0x04
        MOV R5,#0x80
        SJMP XSET
X1:     CJNE A,#0x03,X2
        ; 5:4 -> 1920 x 1536
        MOV R2,#0x07
        MOV R3,#0x80
        MOV R4,#0x06
        MOV R5,#0x00
        SJMP XSET
X2:     CJNE A,#0x04,XNO
        ; 1:1 -> input size; it must fit the panel (no downscaling)
        MOV DPTR,#0xDA15
        MOVX A,@DPTR
        MOV R2,A
        INC DPTR
        MOVX A,@DPTR
        MOV R3,A
        MOV DPTR,#0xDA21
        MOVX A,@DPTR
        MOV R4,A
        INC DPTR
        MOVX A,@DPTR
        MOV R5,A
        CLR C
        MOV A,R3
        SUBB A,#0x01
        MOV A,R2
        SUBB A,#0x08
        JNC XNO
        CLR C
        MOV A,R5
        SUBB A,#0x01
        MOV A,R4
        SUBB A,#0x06
        JNC XNO
        ; at least 64 x 64
        MOV A,R2
        JNZ XW1
        MOV A,R3
        ANL A,#0xC0
        JZ XNO
XW1:    MOV A,R4
        JNZ XSET
        MOV A,R5
        ANL A,#0xC0
        JZ XNO
XSET:   MOV DPTR,#0xDDF4
        MOV A,R2
        MOVX @DPTR,A
        INC DPTR
        MOV A,R3
        MOVX @DPTR,A
        INC DPTR
        MOV A,R4
        MOVX @DPTR,A
        INC DPTR
        MOV A,R5
        MOVX @DPTR,A
        LCALL FEAS
        JC XAPP
        RET
XAPP:   ; HStart += ((2048 - outHW) & ~3) / 2, HWidth = outHW
        MOV DPTR,#0xDDF4
        MOVX A,@DPTR
        MOV R2,A
        INC DPTR
        MOVX A,@DPTR
        MOV R3,A
        MOV R6,#0x08
        MOV DPTR,#0xDA29
        LCALL PLACE
        ; VStart += ((1536 - outVH) & ~3) / 2, VHeight = outVH
        MOV DPTR,#0xDDF6
        MOVX A,@DPTR
        MOV R2,A
        INC DPTR
        MOVX A,@DPTR
        MOV R3,A
        MOV R6,#0x06
        MOV DPTR,#0xDA33
        LCALL PLACE
        SETB C
        RET

; PLACE: DPTR = start word (hi, lo), size word follows it; R2:R3 = new size, R6 = panel size high byte (low = 0).
; start += ((R6:00 - R2:R3) & 0xFFFC) / 2, size = R2:R3.
PLACE:  MOV R7,DPL
        CLR C
        CLR A
        SUBB A,R3
        ANL A,#0xFC
        MOV R5,A
        MOV A,R6
        SUBB A,R2
        CLR C
        RRC A
        MOV R4,A
        MOV A,R5
        RRC A
        MOV R5,A
        ; R0:R1 = start + R4:R5
        MOVX A,@DPTR
        MOV R0,A
        INC DPTR
        MOVX A,@DPTR
        ADD A,R5
        MOV R1,A
        MOV A,R0
        ADDC A,R4
        MOV R0,A
        MOV A,R7
        MOV DPL,A
        MOV A,R0
        MOVX @DPTR,A
        INC DPTR
        MOV A,R1
        MOVX @DPTR,A
        INC DPTR
        MOV A,R2
        MOVX @DPTR,A
        INC DPTR
        MOV A,R3
        MOVX @DPTR,A
        RET

; FEAS: C = 1 if the window with height outVH (DDF6) can be frame-synced (see header).
FNO:    CLR C
        RET
FEAS:   MOV DPTR,#0xDA1D
        LCALL RATIO
        MOV A,R4
        JNZ FNO
        MOV A,R5
        JNZ FNO
        ; DVtotal < 4096
        MOV A,R6
        ANL A,#0xF0
        JNZ FNO
        ; full height (outVH = 1536): same DV total as Full, no minimum check
        MOV DPTR,#0xDDF6
        MOVX A,@DPTR
        CJNE A,#0x06,FMIN
        INC DPTR
        MOVX A,@DPTR
        JZ FBLK
FMIN:   ; letterbox: DVtotal >= 1553 (as Auto)
        CLR C
        MOV A,R7
        SUBB A,#0x11
        MOV A,R6
        SUBB A,#0x06
        JC FNO
FBLK:   ; blank lines = DVtotal - 1536 (DVtotal >= 1536)
        CLR C
        MOV A,R6
        SUBB A,#0x06
        JC FNO
        MOV A,R7
        PUSH ACC
        MOV A,R6
        ADD A,#0xFA
        PUSH ACC
        MOV DPTR,#0xDA11
        LCALL RATIO
        POP ACC
        MOV R2,A
        POP ACC
        MOV R3,A
        MOV A,R4
        JNZ FNO
        MOV A,R5
        JNZ FNO
        ; line rate <= 1010 (0.1 kHz)
        CLR C
        MOV A,R7
        SUBB A,#0xF3
        MOV A,R6
        SUBB A,#0x03
        JNC FNO
        ; blank * 5 <= line rate  <=>  blank time <= 2.0 ms
        MOV A,R3
        MOV R1,A
        MOV A,R2
        MOV R0,A
        CLR C
        MOV A,R3
        RLC A
        MOV R3,A
        MOV A,R2
        RLC A
        MOV R2,A
        CLR C
        MOV A,R3
        RLC A
        MOV R3,A
        MOV A,R2
        RLC A
        MOV R2,A
        MOV A,R3
        ADD A,R1
        MOV R3,A
        MOV A,R2
        ADDC A,R0
        MOV R2,A
        CLR C
        MOV A,R7
        SUBB A,R3
        MOV A,R6
        SUBB A,R2
        JC FNO
        SETB C
        RET

; RATIO: DPTR -> 16-bit X; R4:R5:R6:R7 = X * outVH (DDF6) / inVH (DA21). Uses R0-R3, B, DPL.
RATIO:  MOVX A,@DPTR
        MOV R2,A
        INC DPTR
        MOVX A,@DPTR
        MOV R3,A
        MOV DPTR,#0xDDF6
        MOVX A,@DPTR
        MOV R0,A
        INC DPTR
        MOVX A,@DPTR
        MOV R1,A
        LCALL MUL16
        MOV DPTR,#0xDA21
        MOVX A,@DPTR
        MOV R2,A
        INC DPTR
        MOVX A,@DPTR
        MOV R3,A
        LJMP 0x715A

; MUL16: R4:R5:R6:R7 = R2:R3 * R0:R1 (shift and add). Uses B.
MUL16:  CLR A
        MOV R4,A
        MOV R5,A
        MOV R6,A
        MOV R7,A
        MOV B,#0x10
MLOOP:  LCALL 0x714C
        CLR C
        MOV A,R1
        RLC A
        MOV R1,A
        MOV A,R0
        RLC A
        MOV R0,A
        JNC MSKIP
        MOV A,R7
        ADD A,R3
        MOV R7,A
        MOV A,R6
        ADDC A,R2
        MOV R6,A
        MOV A,R5
        ADDC A,#0x00
        MOV R5,A
        MOV A,R4
        ADDC A,#0x00
        MOV R4,A
MSKIP:  DJNZ B,MLOOP
        RET
