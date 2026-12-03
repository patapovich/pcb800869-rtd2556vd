; Keypad scan for the PCB800869 rocker (bank 2 free space 0xFF00; 2:E4F6 RTDKeyScan -> LJMP here).
; Measured ADC1 (FF0A): idle F8, centre 0x10, one side 0x28, other side 0x40. ADC0 (FF09) idle F8, no key.
; Masks as the vendor scan: 0x02 centre (message 0 Menu/Enter), 0x04 (message 1), 0x08 (message 2).
; Removed: <0x08 (power), 0x60-0x90 (Exit) and ADC0<0x20 (message 5): reachable only by voltage transitions
; while the rocker moves, which gave phantom Exit (menu closes) and the opposite direction (cursor jumps).
; Debounce: the vendor/SDK accepts a key when two consecutive scans agree, but after the first raw sample it does
; not call RTDKeyInitial, so the second scan is the next main-loop pass (about 1 ms). Here every raw key sample
; restarts the 10 ms scan timer (RTDKeyInitial 2:FDFB) and a key needs 4 equal samples (D9E2 = counter; the byte of
; the removed backlight-sensor setting).

KEYSCAN:
        CLR A
        MOV R7,A
        MOV DPTR,#0xFF0A
        MOVX A,@DPTR
        CJNE A,#0x08,W1
W1:     JC WDONE                ; < 0x08: nothing
        CJNE A,#0x1D,W2
W2:     JNC W3
        MOV R7,#0x02            ; 0x08..0x1C centre
        SJMP WDONE
W3:     CJNE A,#0x20,W4
W4:     JC WDONE
        CJNE A,#0x31,W5
W5:     JNC W6
        MOV R7,#0x04            ; 0x20..0x30
        SJMP WDONE
W6:     CJNE A,#0x38,W7
W7:     JC WDONE
        CJNE A,#0x49,W8
W8:     JNC WDONE
        MOV R7,#0x08            ; 0x38..0x48
WDONE:  MOV DPTR,#0xDCFB
        MOVX A,@DPTR
        XRL A,R7
        JNZ DIFF
        MOV A,R7
        JZ DIFF
        MOV DPTR,#0xD9E2        ; same key again: count
        MOVX A,@DPTR
        CJNE A,#0x03,C1
C1:     JNC ACCEPT
        INC A
        MOVX @DPTR,A
        LCALL 0xFDFB            ; next sample in 10 ms
        MOV R7,#0x00
        RET
ACCEPT: MOV DPTR,#0xDC65        ; as vendor: re-arm the scan timer unless key repeat is on
        MOVX A,@DPTR
        ANL A,#0x08
        JNZ ACC2
        LCALL 0xFDFB
ACC2:   MOV DPTR,#0xDCFB
        MOVX A,@DPTR
        MOV R7,A
        RET
DIFF:   MOV DPTR,#0xDCFB
        MOV A,R7
        MOVX @DPTR,A
        CLR A
        MOV DPTR,#0xD9E2
        MOVX @DPTR,A
        MOV A,R7
        JZ NOKEY
        LCALL 0xFDFB            ; first raw sample of a key: next sample in 10 ms
NOKEY:  MOV R7,#0x00
        LJMP 0xDF78             ; keypad LED update (vendor does this on every no-key return)
