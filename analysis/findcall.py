import sys
img=sys.argv[1]; d=open(f'{img}.bin','rb').read()
for t in sys.argv[2:]:
    t=int(t,16); pat=bytes([0x12,t>>8,t&0xff]); pat2=bytes([0x02,t>>8,t&0xff])
    hits=[]
    i=d.find(pat)
    while i>=0: hits.append('L%d:%04X'%(i>>16,i&0xffff)); i=d.find(pat,i+1)
    i=d.find(pat2)
    while i>=0: hits.append('J%d:%04X'%(i>>16,i&0xffff)); i=d.find(pat2,i+1)
    print('%04X:'%t,' '.join(hits[:40]))
