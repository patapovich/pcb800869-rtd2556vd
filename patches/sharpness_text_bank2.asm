; Text lookup (2:80FE) for index >= 0x6E jumped to 2:8794 with no pointer. Indices 0x6E..0x72 -> STR + 3*n.
NEWTXT: MOV A,R7
        ADD A,#0x92
        CJNE A,#0x05,NT1
NT1:    JNC NTX
        MOV B,#0x03
        MUL AB
        ADD A,#0xC0
        PUSH ACC
        LCALL 0x9AE9            ; D8C0 = FF (code space), DPTR = D8C1
        MOV A,#0xFF
        MOVX @DPTR,A
        INC DPTR
        POP ACC
        MOVX @DPTR,A
NTX:    LJMP 0x8794
