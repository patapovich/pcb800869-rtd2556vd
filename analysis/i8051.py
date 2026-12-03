"""8051 instruction length table."""
def _build():
    L=[1]*256
    for op in range(256):
        hi,lo=op>>4,op&15
        if lo==1: L[op]=2
        elif lo==0: L[op]={0:1,1:3,2:3,3:3,4:2,5:2,6:2,7:2,8:2,9:3,10:2,11:2,12:2,13:2,14:1,15:1}[hi]
        elif lo==2: L[op]={0:3,1:3,2:1,3:1,4:2,5:2,6:2,7:2,8:2,9:2,10:2,11:2,12:2,13:2,14:1,15:1}[hi]
        elif lo==3: L[op]={4:3,5:3,6:3}.get(hi,1)
        elif lo==4: L[op]={2:2,3:2,4:2,5:2,6:2,7:2,9:2,11:3}.get(hi,1)
        elif lo==5: L[op]={7:3,8:3,11:3,13:3,10:1}.get(hi,2)
        else:
            if hi==7 or hi==8 or hi==10: L[op]=2
            elif hi==11: L[op]=3
            elif hi==13: L[op]=1 if lo in (6,7) else 2
            else: L[op]=1
    return L
L=_build()
