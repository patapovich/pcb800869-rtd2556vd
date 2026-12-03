# Analysis pipeline

Scripts used to reverse-engineer the scaler firmware. Firmware images, Ghidra projects and the
outputs are **not** in the repository (see `.gitignore`). Put your own images here and run the
steps below. Everything is headless Ghidra plus Python 3.

| file | what it does |
|---|---|
| `split_banks.py IMG` | `IMG.bin` → `banks/IMG_bN.bin` + `.entries` (vectors + banked entries reached through `?B_BANKn` stubs) |
| `run_all.sh` | import every bank into Ghidra project `proj/rtd` (8051:BE:16:default) with `Seed.java`, then `ExtWrites.java` (XDATA accesses → `out/*.tsv`), `BitOps.java` and `DecompAll.java` (C per bank → `c/`) |
| `xref.py` | per-image layout (`CFG`: bank count, common-area end, `?B_BANK0` address), bank stubs, callers |
| `load.py` | loads `out/*.tsv` (XDATA access table) |
| `gpioinit.py` | finds the GPIO power-on init (`FFED\|=0x80; FE60=FE61=0xFF` signature) and prints the pin writes |
| `refmatch.py`, `refmatch2.py` | name functions by matching normalised 8051 token sequences against a reference build with a Keil `.m51` map (exact / prefix / 4-gram + difflib). Inputs via `RTDREF`, `RTDREFBIN`, `RTDREFMAP`, `RTDNAMES`, `RTDIMG` |
| `run_names.sh`, `run_dev_names.sh` | apply a names table in Ghidra (`ApplyNames.java`, suffix `_m` = non-exact match) and re-decompile; `run_dev_names.sh` names from two reference builds (`REF_A_DIR/BIN/MAP`, `REF_B_DIR/BIN/MAP`) and merges with `vend2dev.py` results |
| `vend2dev.py` | map functions of one build onto another build (vendor file → board dump) |
| `findcall.py`, `cgrep.py`, `reach.py`, `sim.py` | helpers: raw LCALL/LJMP search, grep over decompiled C per function, cross-bank reachability of FE/FF register writes, straight-line replay of a Ghidra listing (tracks A/DPTR, prints FE/FF writes) |
| `i8051.py` | 8051 instruction length table |
| `edid.py` | quick EDID scan of images |
| `ghidra/*.java` | Ghidra scripts: `Seed`, `ExtWrites`, `BitOps`, `Decomp`, `DecompAll`, `PrintFunc`, `ListRange`, `ApplyNames` |

## Layouts

| image | banks | common area | `?B_BANK0` |
|---|---|---|---|
| `ours` (vendor PCB800869 iPad 3/4 file) | 9 × 64 KB | 0x0000–0x26A5 | 0x01CE (+0x12 per bank) |
| `dev` (this board's flash dump, banks 0–8) | 9 × 64 KB | 0x0000–0x26E1 | 0x01CE |
| `lbi` (Laser Bear RTD2556T file) | 7 × 64 KB | 0x0000–0x2000 | 0x014D |

Bank select is XDATA 0xFFFF (`PBANK_SWITCH`). Keil `?C?CCASE` switch tables are inline after the call:
`addr_hi, addr_lo, value` triplets, ended by `00 00` + default address.

## Run

```
head -c $((9*65536)) flash_dump.bin > dev.bin       # code banks only
python3 split_banks.py dev
JAVA_HOME=/path/to/jdk-25 GHIDRA=/path/to/ghidra_12.x BANKS="banks/dev_b*.bin" ./run_all.sh
```

Ghidra 12.2 needs JDK 25. Without `Seed.java` (vectors + stub targets + "Aggressive Instruction Finder")
headless analysis finds almost nothing in a banked 8051 image.

Function names: match against a compiled reference build of the Realtek scaler SDK that has a Keil map file.
No SDK or reference build is included or linked here. The RL6432 reference builds only name shared kernel/MCU
code reliably on the RL6492-family chip used on this board.
