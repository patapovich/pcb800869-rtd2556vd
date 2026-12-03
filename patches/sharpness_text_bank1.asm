; Sharpness shown as -2..2 (level 0..4 in D9D2 bits 3-5; level 2 = pixel-exact identity 1:1 table).
; Text indices 0x6E..0x72 = "-2" "-1" " 0" " 1" " 2" (bank 2 lookup extension). Bank 1 free 0x2601.
SHPP:   LCALL SHPT              ; Picture page row value (was number at row 0x0B, column 0x2D)
        MOV R5,#0x2D
        MOV R7,#0x0B
        SJMP SHPD
SHPA:   LCALL SHPT              ; adjust view (was number at row 8, column 0x33)
        MOV R5,#0x33
        MOV R7,#0x08
        SJMP SHPD
SHPB:   LCALL SHPT              ; slider view (was number at row 0x0F, column 0x15)
        MOV R5,#0x15
        MOV R7,#0x0F
SHPD:   MOV R3,#0x01
        LJMP 0x11A0
SHPT:   LCALL 0x4450            ; A = level 0..4
        ADD A,#0x6E
        MOV DPTR,#0xD89C
        LJMP 0x4560             ; D89C = text, colour 0x10, language page 0
