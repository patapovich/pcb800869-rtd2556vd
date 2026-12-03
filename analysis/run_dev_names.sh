#!/bin/bash
# SDK naming for the board dump + merge with vendor->dev mapped names, then apply in Ghidra and re-decompile.
W=$(cd "$(dirname "$0")" && pwd); cd $W
# Two reference builds (not included), each: directory, image and Keil map relative to it:
#   REF_A_DIR REF_A_BIN REF_A_MAP   and   REF_B_DIR REF_B_BIN REF_B_MAP
for R in a b; do
  if [ $R = a ]; then export RTDREF=${REF_A_DIR:?} RTDREFBIN=${REF_A_BIN:?} RTDREFMAP=${REF_A_MAP:?}
  else export RTDREF=${REF_B_DIR:?} RTDREFBIN=${REF_B_BIN:?} RTDREFMAP=${REF_B_MAP:?}; fi
  RTDIMG=dev RTDNAMES=names_dev_$R.tsv python3 -I refmatch.py && RTDIMG=dev RTDNAMES=names_dev_$R.tsv python3 -I refmatch2.py
done
python3 -I - <<'PY'
rows={}
def add(b,a,name,src,ratio):
    k=(b,a)
    if k not in rows or src=='manual': rows[k]=(name,src,ratio)
for l in list(open('map_ours_dev.tsv'))[1:]:
    p=l.rstrip('\n').split('\t')
    if p[7]: add(p[2],p[3],p[7],'manual' if '(' in p[7] or p[7] in ('ScalerMcuPwmControl','UserInterfaceKeyPadLedControl','ScalerDebug') else 'vendmap', p[5])
for f in ('names_dev_a.tsv','names_dev_b.tsv'):
    for l in list(open(f))[1:]:
        p=l.rstrip('\n').split('\t'); add(p[0],p[1],p[2],p[5],p[6])
with open('names_dev.tsv','w') as fo:
    fo.write('our_bank\tour_addr\tname\tref_bank\tref_addr\tmatch\tratio\tn_instr\n')
    for (b,a),(n,src,r) in sorted(rows.items()):
        safe=n.replace('(','_').replace(')','').replace(' ','').replace('=','').replace('@','at').replace('+','p').replace('-','_').replace(',','_')
        fo.write(f'{b}\t{a}\t{safe}\t-\t-\t{"exact" if src in ("manual","exact","vendmap") else src}\t{r}\t0\n')
print('names_dev.tsv', len(rows))
PY
export JAVA_HOME=${JAVA_HOME:-$(ls -d ~/tools/jdk-25* | head -1)}; export PATH=$JAVA_HOME/bin:$PATH; G=${GHIDRA:-$(ls -d ~/tools/ghidra_12* | head -1)}
for b in 0 1 2 3 4 5 6 7 8; do
  $G/support/analyzeHeadless $W/proj rtd -process dev_b$b.bin -noanalysis -scriptPath $W/ghidra \
    -postScript ApplyNames.java $W/names_dev.tsv -postScript DecompAll.java $W/c 0x26E1 2>&1 | grep -E 'named|decompiled|ERROR' | grep -v Aggressive
done
echo ALLDONE
