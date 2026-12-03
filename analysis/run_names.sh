#!/bin/bash
W=$(cd "$(dirname "$0")" && pwd)
export JAVA_HOME=${JAVA_HOME:-$(ls -d ~/tools/jdk-25* | head -1)}; export PATH=$JAVA_HOME/bin:$PATH
G=${GHIDRA:-$(ls -d ~/tools/ghidra_12* | head -1)}
for b in 0 1 2 3 4 5 6 7 8; do
  $G/support/analyzeHeadless $W/proj rtd -process ours_b$b.bin -noanalysis -scriptPath $W/ghidra \
    -postScript ApplyNames.java $W/names_ours.tsv -postScript DecompAll.java $W/c 0x26A5 2>&1 | grep -E 'named|decompiled|ERROR'
done
echo ALLDONE
