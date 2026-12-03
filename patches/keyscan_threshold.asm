; Count threshold per key (called from KEYSCAN instead of CJNE A,#3): A = count, R7 = key mask.
; Centre (0x02) needs 8 equal samples (~80 ms), the rocker sides 4 (~40 ms). Returns C = (count < limit), A = count.
THR:    MOV R6,A
        MOV A,R7
        CJNE A,#0x02,T1
        MOV A,R6
        CJNE A,#0x07,T2
T2:     RET
T1:     MOV A,R6
        CJNE A,#0x03,T3
T3:     RET
