import sys
HDR=bytes.fromhex('00ffffffffffff00')
def mfg(b): v=(b[0]<<8)|b[1]; return ''.join(chr(((v>>s)&31)+64) for s in (10,5,0))
def parse(e):
    out=[]; name=''; rng=''
    for i in range(54,126,18):
        dsc=e[i:i+18]
        if dsc[0:3]==b'\0\0\0':
            t=dsc[3]
            if t==0xFC: name=dsc[5:18].split(b'\n')[0].decode('latin1').strip()
            if t==0xFD: rng='V %d-%d Hz, H %d-%d kHz, maxclk %d MHz'%(dsc[5],dsc[6],dsc[7],dsc[8],dsc[9]*10)
        else:
            pc=((dsc[1]<<8)|dsc[0])*10
            ha=dsc[2]|((dsc[4]&0xF0)<<4); hb=dsc[3]|((dsc[4]&0x0F)<<8)
            va=dsc[5]|((dsc[7]&0xF0)<<4); vb=dsc[6]|((dsc[7]&0x0F)<<8)
            if pc: out.append('%dx%d@%.1f'%(ha,va,pc*1000/((ha+hb)*(va+vb))))
    ext=e[126]
    fs=''
    if ext and len(e)>=256 and e[128]==2:
        c=e[128:256]; dtd=c[2]; i=4
        while i<dtd:
            tag=c[i]>>5; ln=c[i]&31; blk=c[i+1:i+1+ln]
            if tag==3 and blk[:3]==bytes([0x1A,0x00,0x00]): fs='AMD FreeSync VSDB: range %d-%d Hz'%(blk[5],blk[6]) if ln>=7 else 'AMD VSDB'
            i+=1+ln
    return mfg(e[8:10]), name, rng, out, ext, fs
for fn in sys.argv[1:]:
    d=open(fn,'rb').read(); i=d.find(HDR); seen=set()
    print('==',fn.split('/')[-1])
    while i>=0:
        e=d[i:i+256]
        if e[:128] not in seen:
            seen.add(e[:128]); m,n,r,t,x,fs=parse(e)
            print('  @%X %s "%s" %s | DTD %s | ext=%d %s'%(i,m,n,r,','.join(t),x,fs))
        i=d.find(HDR,i+1)
