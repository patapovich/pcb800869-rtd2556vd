import sys, re, glob, os
H=os.path.dirname(os.path.abspath(__file__))
def funcs(img):
    for f in sorted(glob.glob(f'{H}/c/{img}_b*.c')):
        txt=open(f).read()
        for part in txt.split('// @@ ')[1:]:
            head,_,body=part.partition('\n')
            name,addr,_,callers=head.split(' ',3)[0],head.split(' ')[1],None,head.split('callers: ')[1] if 'callers: ' in head else ''
            yield name,addr,callers.strip(),body
if __name__=='__main__':
    img=sys.argv[1]; pat=re.compile(sys.argv[2]); full='-f' in sys.argv
    for name,addr,callers,body in funcs(img):
        hits=[l.strip() for l in body.split('\n') if pat.search(l)]
        if hits:
            print(f'{name}:{addr} callers[{callers}]  '+(' ; '.join(hits[:6]) if not full else ''))
            if full: print(body)
