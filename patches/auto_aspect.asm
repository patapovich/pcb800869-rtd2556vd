; Auto aspect for PCB800869 (RTD2556VD), bank 7 free space at 0xFF00.
; Replaces UserInterfaceGetAspectRatioType (7:FC32 -> LJMP NEWTYPE). OSD aspect value (D9D4 bits 0-2):
;   1 = Auto (was 16:9): keep the input picture aspect when the line-buffer frame sync allows it, else Full
;   0 = Full: stretch; but an input wider than 4:3 that can be letterboxed is letterboxed (such inputs have so many
;       lines that plain Full would exceed the DV total / DCLK limits and end in "No Support", with no way to reach
;       the menu). No pillarbox in Full.
;   2, 3 = fixed 4:3 / 5:4 as before (_ASPECT_RATIO_FIXED); 4 = Full (plain)
; Auto edits g_stMDomainOutputData itself (like the SDK FIXED path) and returns _ASPECT_RATIO_FULL (R7 = 0),
; so UserCommonAdjustAspectRatio (5:C1AB) changes nothing more.
; Input (vendor g_stMDomainInputData): HWidth DA15, VTotal DA1D, VHeight DA21.
; Output (g_stMDomainOutputData): HStart DA29, HWidth DA2B, VStart DA33, VHeight DA35. Panel 2048 x 1536.
; Letterbox only if the frame-sync DV total inVT * newVH / inVH ~ (inVT << 11) / inHW >= 1553
; (SDK ScalerMDomainFSLineBufferDclkDvtotalCheck; native 1545 lines passes, 1200 fails). Registers R0-R6, B saved.

NEWTYPE:
        MOV DPTR,#0xD9D4
        MOVX A,@DPTR
        ANL A,#0x07
        JZ AUTO
        CJNE A,#0x01,ORIG
        SJMP AUTO
ORIG:   DEC A
        ADD A,#0xFD
        JNC RFIX
        MOV R7,#0x00
        RET
RFIX:   MOV R7,#0x01
        RET

AUTO:   MOV A,R0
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
        LCALL WORK
        LJMP DONE
WRET:   RET
WORK:   ; panel window must be the full 2048 x 1536
        MOV DPTR,#0xDA2B
        MOVX A,@DPTR
        CJNE A,#0x08,WRET
        INC DPTR
        MOVX A,@DPTR
        JNZ WRET
        MOV DPTR,#0xDA35
        MOVX A,@DPTR
        CJNE A,#0x06,WRET
        INC DPTR
        MOVX A,@DPTR
        JNZ WRET
        ; R4:R5 = input V height, must be >= 577 (SD and interlaced fields stay Full)
        MOV DPTR,#0xDA21
        MOVX A,@DPTR
        MOV R4,A
        INC DPTR
        MOVX A,@DPTR
        MOV R5,A
        CLR C
        MOV A,R5
        SUBB A,#0x41
        MOV A,R4
        SUBB A,#0x02
        JC WRET
        ; R2:R3 = input H width, must be >= 640
        MOV DPTR,#0xDA15
        MOVX A,@DPTR
        MOV R2,A
        INC DPTR
        MOVX A,@DPTR
        MOV R3,A
        CLR C
        MOV A,R3
        SUBB A,#0x80
        MOV A,R2
        SUBB A,#0x02
        JC WRET
        ; newVH = (inVH << 11) / inHW, multiple of 4
        MOV A,R5
        MOV R6,A
        MOV A,R4
        MOV R5,A
        MOV R4,#0x00
        MOV R7,#0x00
        LCALL SHL3
        LCALL DIV
        MOV A,R7
        ANL A,#0xFC
        MOV R7,A
        ; newVH >= 1520: not wider than 4:3, try pillarbox
        CLR C
        MOV A,R7
        SUBB A,#0xF0
        MOV A,R6
        SUBB A,#0x05
        JNC PILLAR
        MOV A,R6
        PUSH ACC
        MOV A,R7
        PUSH ACC
        ; est = (inVT << 11) / inHW = frame-sync DV total after letterbox
        MOV DPTR,#0xDA1D
        MOVX A,@DPTR
        MOV R5,A
        INC DPTR
        MOVX A,@DPTR
        MOV R6,A
        MOV R4,#0x00
        MOV R7,#0x00
        LCALL SHL3
        LCALL DIV
        CLR C
        MOV A,R7
        SUBB A,#0x11
        MOV A,R6
        SUBB A,#0x06
        POP ACC
        MOV R7,A
        POP ACC
        MOV R6,A
        JC LRET
        ; VStart += (1536 - newVH) / 2, VHeight = newVH
        CLR C
        CLR A
        SUBB A,R7
        MOV R5,A
        MOV A,#0x06
        SUBB A,R6
        MOV R4,A
        CLR C
        MOV A,R4
        RRC A
        MOV R4,A
        MOV A,R5
        RRC A
        MOV R5,A
        MOV DPTR,#0xDA34
        MOVX A,@DPTR
        ADD A,R5
        MOVX @DPTR,A
        MOV DPTR,#0xDA33
        MOVX A,@DPTR
        ADDC A,R4
        MOVX @DPTR,A
        MOV DPTR,#0xDA35
        MOV A,R6
        MOVX @DPTR,A
        INC DPTR
        MOV A,R7
        MOVX @DPTR,A
LRET:   RET
PRET:   RET
PILLAR: ; Full (value 0): no pillarbox
        MOV DPTR,#0xD9D4
        MOVX A,@DPTR
        ANL A,#0x07
        JZ PRET
        ; newHW = (3 * inHW << 9) / inVH, multiple of 4
        MOV A,R3
        ADD A,R3
        MOV R6,A
        MOV A,R2
        ADDC A,R2
        MOV R5,A
        MOV A,R6
        ADD A,R3
        MOV R6,A
        MOV A,R5
        ADDC A,R2
        MOV R5,A
        MOV R4,#0x00
        MOV R7,#0x00
        LCALL SHL1
        MOV DPTR,#0xDA21
        MOVX A,@DPTR
        MOV R2,A
        INC DPTR
        MOVX A,@DPTR
        MOV R3,A
        LCALL DIV
        MOV A,R7
        ANL A,#0xFC
        MOV R7,A
        ; newHW >= 2032: 4:3 already, Full
        CLR C
        MOV A,R7
        SUBB A,#0xF0
        MOV A,R6
        SUBB A,#0x07
        JNC PRET2
        ; HStart += (2048 - newHW) / 2, HWidth = newHW
        CLR C
        CLR A
        SUBB A,R7
        MOV R5,A
        MOV A,#0x08
        SUBB A,R6
        MOV R4,A
        CLR C
        MOV A,R4
        RRC A
        MOV R4,A
        MOV A,R5
        RRC A
        MOV R5,A
        MOV DPTR,#0xDA2A
        MOVX A,@DPTR
        ADD A,R5
        MOVX @DPTR,A
        MOV DPTR,#0xDA29
        MOVX A,@DPTR
        ADDC A,R4
        MOVX @DPTR,A
        MOV DPTR,#0xDA2B
        MOV A,R6
        MOVX @DPTR,A
        INC DPTR
        MOV A,R7
        MOVX @DPTR,A
PRET2:  RET
DONE:   POP B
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
        MOV R7,#0x00
        RET

; R4:R5:R6:R7 <<= 3 (or 1)
SHL3:   LCALL SHL1
        LCALL SHL1
SHL1:   CLR C
        MOV A,R7
        RLC A
        MOV R7,A
        MOV A,R6
        RLC A
        MOV R6,A
        MOV A,R5
        RLC A
        MOV R5,A
        MOV A,R4
        RLC A
        MOV R4,A
        RET

; R4:R5:R6:R7 = R4:R5:R6:R7 / R2:R3 (restoring, 32 steps); remainder R0:R1; uses B, DPL
DIV:    CLR A
        MOV R0,A
        MOV R1,A
        MOV B,#0x20
DLOOP:  LCALL SHL1
        MOV A,R1
        RLC A
        MOV R1,A
        MOV A,R0
        RLC A
        MOV R0,A
        CLR C
        MOV A,R1
        SUBB A,R3
        MOV DPL,A
        MOV A,R0
        SUBB A,R2
        JC DSKIP
        MOV R0,A
        MOV R1,DPL
        INC R7
DSKIP:  DJNZ B,DLOOP
        RET
