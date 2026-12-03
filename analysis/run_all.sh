#!/bin/bash
# Re-import all banks with aggressive instruction finder, dump XDATA table + full decompilation.
set -u
W=$(cd "$(dirname "$0")" && pwd)
export JAVA_HOME=${JAVA_HOME:-$(ls -d ~/tools/jdk-25* | head -1)}; export PATH=$JAVA_HOME/bin:$PATH
G=${GHIDRA:-$(ls -d ~/tools/ghidra_12* | head -1)}
mkdir -p $W/c
for f in ${BANKS:-$W/banks/*.bin}; do
  n=$(basename $f .bin); case $n in ours_*) ce=0x26A5;; lbi_*) ce=0x2000;; dev_*) ce=0x26E1;; *) ce=${CE:-0x2000};; esac
  $G/support/analyzeHeadless $W/proj rtd -import $f -loader BinaryLoader -loader-baseAddr 0 -processor 8051:BE:16:default \
    -scriptPath $W/ghidra -preScript Seed.java $W/banks -postScript ExtWrites.java $W/out -postScript BitOps.java $W/out \
    -postScript DecompAll.java $W/c $ce -overwrite 2>&1 | grep -E 'decompiled|ERROR|Exception'
done
echo ALLDONE
