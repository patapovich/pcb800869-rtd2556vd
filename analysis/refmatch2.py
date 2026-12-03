"""Second pass: n-gram index matching for functions not matched exactly (refmatch.py)."""
import sys, os, glob, collections, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from refmatch import norm, ref_funcs, H, REF, REFBIN, REFMAP, NAMES
def main():
    ref = open(f'{REF}/{REFBIN}', 'rb').read()
    IMG = os.environ.get('RTDIMG','ours'); CE = {'ours':0x26A5,'lbi':0x2000,'dev':0x26E1}[IMG]
    ours = open(f'{H}/{IMG}.bin', 'rb').read()
    rbank = lambda b: ref[(0 if b == 'C' else b)*0x10000:((0 if b == 'C' else b)+1)*0x10000]
    obank = lambda b: ours[(0 if b == 'C' else b)*0x10000:((0 if b == 'C' else b)+1)*0x10000]
    ent = set()
    for f in glob.glob(f'{H}/out/{IMG}_b*_funcs.tsv'):
        for l in open(f):
            n, e = l.split('\t')[:2]
            b = int(n.split('_b')[1]); a = int(e.split(':')[1], 16)
            ent.add(('C', a) if a < CE else (b, a))
    prev = {}
    for l in list(open(f'{H}/{NAMES}'))[1:]:
        p = l.rstrip('\n').split('\t')
        prev[(p[0] if p[0] == 'C' else int(p[0]), int(p[1], 16))] = p
    N = 4
    toks = {}; idx = collections.defaultdict(set)
    for e in ent:
        t = norm(obank(e[0]), e[1], 3000); toks[e] = t
        for i in range(len(t) - N + 1): idx[tuple(t[i:i+N])].add(e)
    named = {r[2] for r in prev.values()}
    used = set(prev.keys()); res = list(prev.values())
    for rb, ra, name, size in sorted(ref_funcs(), key=lambda r: -r[3]):
        if name in named: continue
        rt = norm(rbank(rb), ra, 3000)
        if len(rt) < 8: continue
        grams = {tuple(rt[i:i+N]) for i in range(len(rt) - N + 1)}
        cnt = collections.Counter()
        for g in grams:
            s = idx.get(g)
            if s and len(s) < 40:
                for e in s: cnt[e] += 1
        best = None
        for e, c in cnt.most_common(8):
            if e in used: continue
            ot = toks[e]
            if not (0.5 < len(ot) / len(rt) < 2.0): continue
            r = difflib.SequenceMatcher(None, ot, rt, autojunk=False).ratio()
            if r >= 0.70 and (best is None or r > best[1]): best = (e, r)
        if best:
            used.add(best[0])
            res.append([str(best[0][0]), '%04X' % best[0][1], name, str(rb), '%04X' % ra, 'ngram', str(round(best[1], 3)), str(len(rt))])
    with open(f'{H}/{NAMES}', 'w') as fo:
        fo.write('our_bank\tour_addr\tname\tref_bank\tref_addr\tmatch\tratio\tn_instr\n')
        for r in sorted(res, key=lambda r: (r[0], r[1])): fo.write('\t'.join(r) + '\n')
    c = collections.Counter(r[5] for r in res)
    print('total named', len(res), dict(c))
main()
