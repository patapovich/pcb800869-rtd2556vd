"""Find the Realtek SDK GPIO power-on init (FFED|=0x80; FE60=FE61=0xFF; ...) in raw images and list pin writes."""
import sys
L=[1,2,3,1,1,2,1,1,1,1,1,1,1,1,1,1, 3,2,3,1,1,2,1,1,1,1,1,1,1,1,1,1,
   3,2,1,1,2,2,1,1,1,1,1,1,1,1,1,1, 3,2,1,1,2,2,1,1,1,1,1,1,1,1,1,1,
   2,2,2,3,2,2,1,1,1,1,1,1,1,1,1,1, 2,2,2,3,2,2,1,1,1,1,1,1,1,1,1,1,
   2,2,2,3,2,2,1,1,1,1,1,1,1,1,1,1, 2,2,2,3,2,2,1,1,1,1,1,1,1,1,1,1,
   2,2,2,1,1,3,2,2,2,2,2,2,2,2,2,2, 3,2,2,1,2,2,1,1,1,1,1,1,1,1,1,1,
   2,2,2,1,1,1,2,2,2,2,2,2,2,2,2,2, 2,2,2,1,3,3,3,3,3,3,3,3,3,3,3,3,
   2,2,2,1,1,1,1,1,1,1,1,1,1,1,1,1, 2,2,2,1,1,2,1,1,1,1,1,1,1,1,1,1,
   1,2,1,1,1,1,1,1,1,1,1,1,1,1,1,1, 1,2,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
L[0xA5]=1
SIG=bytes.fromhex('90ffede04480f090fe6074fff0a3f0')
PORT={0x80:'P0',0x90:'P1',0xA0:'P2',0xB0:'P3'}
def run(d,pc,maxn=200):
    A=None; DP=None; out=[]
    for _ in range(maxn):
        op=d[pc]; n=L[op]
        b=d[pc:pc+n]
        if op==0x90: DP=(b[1]<<8)|b[2]
        elif op==0xA3 and DP is not None: DP+=1
        elif op==0x74: A=b[1]
        elif op==0xE4: A=0
        elif op==0x04 and A is not None: A=(A+1)&0xff
        elif op==0x14 and A is not None: A=(A-1)&0xff
        elif op in (0xE0,0x44,0x54,0x64,0xE5,0xEF,0xEE,0xED,0xEC,0xFF): A=None if op!=0xFF else A
        elif op==0xF0:
            if DP is not None and (DP>>8)==0xFE: out.append('FE%02X=%s'%(DP&0xff,'?' if A is None else A))
        elif op in (0xC2,0xD2) and b[1]>=0x80 and (b[1]&0xF8) in PORT:
            out.append('%s.%d=%d'%(PORT[b[1]&0xF8],b[1]&7,1 if op==0xD2 else 0))
        elif op==0x12: out.append('call')
        elif op==0x22: break
        pc+=n
    # compress
    s=[];
    for x in out:
        if x=='call' and s and s[-1]=='call': continue
        s.append(x)
    return ' '.join(x for x in s if x!='call' or True).replace('call','|')
for fn in sys.argv[1:]:
    d=open(fn,'rb').read()
    i=d.find(SIG); hits=[]
    while i>=0: hits.append(i); i=d.find(SIG,i+1)
    print('==',fn.split('/')[-1],'hits:',' '.join('%X'%h for h in hits[:3]))
    if hits: print('   ',run(d,hits[0]))
