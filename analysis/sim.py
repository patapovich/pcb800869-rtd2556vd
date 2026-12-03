import sys,re
# tiny straight-line simulator: track A, DPTR; print FE/FF/SFR-bit writes in order (stop at RET)
def sim(lines):
    A=None; DP=None; out=[]
    for l in lines:
        m=re.match(r'\s+CODE:(\w+)\s+(.*)',l)
        if not m: continue
        ad,ins=m.groups()
        if ins.startswith('MOV DPTR,#'): DP=int(ins[10:],16)
        elif ins=='INC DPTR' and DP is not None: DP+=1
        elif ins.startswith('MOV A,#'): A=int(ins[7:],16)
        elif ins=='CLR A': A=0
        elif ins=='INC A' and A is not None: A=(A+1)&0xff
        elif ins=='DEC A' and A is not None: A=(A-1)&0xff
        elif ins.startswith('MOVX A,') or ins.startswith('MOV A,') or ins.startswith('ORL A') or ins.startswith('ANL A') or ins.startswith('XRL A'): A=None
        elif ins=='MOVX @DPTR,A':
            if DP is not None and (DP>>8) in (0xFE,0xFF,0x10): out.append('%04X=%s'%(DP,'?' if A is None else '%02X'%A))
        elif re.match(r'(SETB|CLR) 0x[0-9a-f]+$',ins):
            op,b=ins.split(); b=int(b,16)
            if b>=0x80: out.append('SFRbit %s.%d %s'%({0x80:'P0',0x90:'P1',0xa0:'P2',0xb0:'P3'}.get(b&0xf8,hex(b&0xf8)),b&7,'1' if op=='SETB' else '0'))
        elif ins.startswith('LCALL'): out.append(ins)
        elif ins.startswith('RET'): break
    return out
txt=open(sys.argv[1]).read().split('\n')
cur=None; buf=[]
want=set(sys.argv[2:])
blocks={}
for l in txt:
    if l.startswith('===='):
        if cur: blocks[cur]=buf
        cur=l.split('func CODE:')[1].split()[0] if 'CODE:' in l else None; buf=[]
    else: buf.append(l)
if cur: blocks[cur]=buf
for k in want:
    print(k,':',' | '.join(sim(blocks.get(k,[]))))
