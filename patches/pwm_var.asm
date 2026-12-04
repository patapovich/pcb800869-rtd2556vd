; Variable software-PWM frequency: K (Timer1 counts per duty step, period = 255 * K) from a 16-entry table by duty >> 4.
; GETK: A = duty -> B = K, A kept.  GETK2: A = 255 - duty -> B = K(duty), A kept.  Clobbers DPTR (the callers reload it).
KTAB:   DB 0x2B, 0x23, 0x12, 0x0F, 0x0F, 0x0F, 0x0F, 0x0F, 0x0F, 0x0F, 0x0F, 0x0F, 0x0F, 0x0F, 0x13, 0x3C
GETK:   PUSH ACC
        MOV DPTR,#{ktab}
        DB 0xC4
        ANL A,#0x0F
        DB 0x93
        MOV B,A
        POP ACC
        RET
GETK2:  DB 0xF4
        LCALL GETK
        DB 0xF4
        RET
