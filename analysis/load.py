import glob, collections
def load():
    rows=[]
    for f in glob.glob(__import__('os').path.join(__import__('os').path.dirname(__file__),'out','*_b?.tsv')):
        for l in open(f):
            n,fe,ad,rw,dp,val=l.rstrip('\n').split('\t')
            img,b=n.split('_b'); b=int(b)
            a=int(ad.split(':')[-1],16)
            fe=fe.split(':')[-1]
            common = a < {'ours':0x26A5,'lbi':0x2000,'dev':0x26E1}[img]
            if common and b!=0: continue
            rows.append((img,b if not common else 'C',fe,a,rw,dp,val))
    return rows
