"""Cross-bank reachability of FE/FF register writes and port-bit ops from given roots (ours)."""
import sys, glob, collections, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xref import stubs, CFG
from i8051 import L
IMG=sys.argv[1] if len(sys.argv)>1 and not ':' in sys.argv[1] else 'ours'
nb,ca,_=CFG[IMG]
d=open(f'{IMG}.bin','rb').read()
st={v:k for k,v in stubs(IMG).items()}  # stub addr -> (bank,target)
# function bodies from Ghidra funcs tsv not available as ranges -> use linear decode per function: follow code until RET (bounded), collecting calls and writes
def bank_bytes(b): return d[b*0x10000:(b+1)*0x10000]
memo={}
def scan(b,pc):
    """decode function starting at (b,pc): follow branches locally (BFS), collect events"""
    key=(b,pc)
    if key in memo: return memo[key]
    bb=bank_bytes(b); seen=set(); todo=[pc]; calls=set(); ev=[]
    while todo and len(seen)<3000:
        p=todo.pop()
        A=None; DP=None
        while p not in seen and p<0xFFFD:
            seen.add(p); op=bb[p]; n=L[op]; x=bb[p:p+n]
            if op==0x90: DP=(x[1]<<8)|x[2]
            elif op==0xA3 and DP is not None: DP+=1
            elif op==0x74: A=x[1]
            elif op==0xE4: A=0
            elif op==0x04 and A is not None: A=(A+1)&255
            elif op==0xF0 and DP is not None and (DP>>8) in (0xFE,0xFF) and DP!=0xFFFF:
                ev.append(('W%04X'%DP, '?' if A is None else '%02X'%A))
            elif op in (0xC2,0xD2) and x[1]>=0x80 and (x[1]&0xF8) in (0x80,0x90,0xA0,0xB0):
                ev.append(('P%d.%d'%((x[1]>>4)-8,x[1]&7),'1' if op==0xD2 else '0'))
            elif op in (0xE0,): A=None
            if op==0x12 or (op&0x1F)==0x11:
                t=(x[1]<<8)|x[2] if op==0x12 else ((p+2)&0xF800)|((op>>5)<<8)|x[1]
                calls.add(t)
            if op==0x02 or (op&0x1F)==0x01:
                t=(x[1]<<8)|x[2] if op==0x02 else ((p+2)&0xF800)|((op>>5)<<8)|x[1]
                if t in st or t<ca and b!=0: calls.add(t); break
                p=t; continue
            if op==0x80: p=p+2+((x[1]^0x80)-0x80); continue
            if op in (0x22,0x32,0x73): break
            # conditional branches: add target
            if op in (0x40,0x50,0x60,0x70) or (op&0xF0)==0xD0 and op>=0xD8 or op in (0x10,0x20,0x30,0xB4,0xB5,0xD5) or 0xB6<=op<=0xBF:
                rel=x[-1]; todo.append(p+n+((rel^0x80)-0x80))
            p+=n
    memo[key]=(calls,ev); return memo[key]
def resolve(b,t):
    if t in st: return st[t]
    if t<ca: return (0,t)  # common area: analyze in bank 0 copy
    return (b,t)
def reach(roots,maxdepth=12):
    out=collections.OrderedDict(); seen=set(); q=[(r,0,[r]) for r in roots]
    while q:
        (b,a),dep,path=q.pop(0)
        if (b,a) in seen or dep>maxdepth: continue
        seen.add((b,a))
        calls,ev=scan(b,a)
        for e in ev: out.setdefault(e,set()).add('%d:%04X'%(b,a))
        for t in calls:
            if t in (0x05e8,): continue
            q.append((resolve(b,t),dep+1,path+[resolve(b,t)]))
    return out,seen
if __name__=='__main__':
    args=[a for a in sys.argv[1:] if ':' in a]
    roots=[(int(a.split(':')[0]),int(a.split(':')[1],16)) for a in args]
    out,seen=reach(roots)
    print('functions reached',len(seen))
    for (reg,val),fs in sorted(out.items()):
        if reg.startswith('WFF') and reg not in ('WFFF3','WFFF4','WFFF5'): pass
        print('  %s=%s  in %s'%(reg,val,' '.join(sorted(fs))[:120]))
