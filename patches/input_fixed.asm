; Vendor "last plugged input wins" (1:F436 -> 1:BDB2 SwitchToPort) only while the scan type is not fixed.
; 1:BDB2 "MOV DPTR,#D87C" -> LJMP AUTOSW (bank 1 free space after LEDCHK). Fixed port (HDMI / USB-C chosen in
; the Input menu): cable events are ignored, also at boot. Auto: the vendor switch runs, and 1:BE49 no longer
; forces the scan type to fixed (5 bytes NOP), so Auto stays Auto.
AUTOSW: MOV A,R7
        PUSH ACC
        LCALL 0x0E4C            ; R7 = scan type (0 = fixed port)
        MOV A,R7
        JNZ GOON
        POP ACC
        RET
GOON:   POP ACC
        MOV R7,A
        MOV DPTR,#0xD87C
        LJMP 0xBDB5
