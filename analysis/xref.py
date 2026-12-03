import re, glob, os, collections, sys
H=os.path.dirname(os.path.abspath(__file__))
CFG={'ours':(9,0x26A5,0x01CE),'lbi':(7,0x2000,0x014D),'dev':(9,0x26E1,0x01CE)}
def stubs(img):
    nb,ca,sw0=CFG[img]; d=open(f'{H}/{img}.bin','rb').read()[:0x10000]
    m={}
    for x in re.finditer(rb'\x90(..)\x02(..)',d[:ca],re.S):
        t=int.from_bytes(x.group(1),'big'); j=int.from_bytes(x.group(2),'big'); k=j-sw0
        if t>=ca and k>=0 and k%0x12==0 and k//0x12<nb: m[(k//0x12,t)]=x.start()
    return m
def callers(img):
    """callee entry (per bank program) -> list of (bank, caller entry)"""
    nb,ca,_=CFG[img]; res=collections.defaultdict(set)
    for b in range(nb):
        for l in open(f'{H}/out/{img}_b{b}_funcs.tsv'):
            n,fe,size,cs=l.rstrip('\n').split('\t')
            e=int(fe.split(':')[1],16)
            for c in cs.split(','):
                if not c: continue
                ce=int(c.split(':')[1],16)
                res[(b if e>=ca else 'C', e)].add(('C' if ce<ca else b, ce))
    return res
def who_calls(img, bank, addr):
    """all callers of banked function (bank,addr), via its stub too"""
    nb,ca,_=CFG[img]; st=stubs(img); cl=callers(img)
    out=set(cl.get((bank,addr),set()))
    s=st.get((bank,addr))
    if s is not None: out|=cl.get(('C',s),set())
    return s, sorted(out, key=str)
if __name__=='__main__':
    img=sys.argv[1]
    for spec in sys.argv[2:]:
        b,a=spec.split(':'); b=b if b=='C' else int(b); a=int(a,16)
        s,c=who_calls(img,b,a)
        print(f'{spec}: stub={s and hex(s)} callers=', ' '.join(f'{x}:{y:04X}' for x,y in c))
