"""Name functions in our RTD2556 firmware by matching against the RL6432 SDK reference build + Keil map."""
import re, sys, os, glob, hashlib, collections, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from i8051 import L
H = os.path.dirname(os.path.abspath(__file__))
# Reference build (not included): directory, image (relative) and Keil .m51 map (relative).
REF = os.environ.get('RTDREF', f'{H}/ref')
REFBIN = os.environ.get('RTDREFBIN', 'reference.bin')
REFMAP = os.environ.get('RTDREFMAP', 'reference.m51')
NAMES = os.environ.get('RTDNAMES', 'names_ours.tsv')

def norm(b, pc, n_max, stop_at_ret=True):
    """normalized token list of up to n_max instructions starting at pc"""
    toks = []
    for _ in range(n_max):
        if pc >= len(b): break
        op = b[pc]; n = L[op]; x = b[pc:pc+n]
        if len(x) < n: break
        t = [op]
        if op in (0x02, 0x12) or (op & 0x1F) in (0x01, 0x11):
            pass                                   # call/jump target masked
        elif op == 0x90:
            imm = (x[1] << 8) | x[2]
            t.append(imm if not (0xC000 <= imm < 0xFE00) else -1)   # mask XRAM variables, keep registers
        elif op in (0x75, 0x85, 0x05, 0x15, 0x25, 0x35, 0x45, 0x55, 0x65, 0x95, 0xB5, 0xC5, 0xD5, 0xE5, 0xF5, 0x42, 0x52, 0x62, 0x43, 0x53, 0x63) or (0x86 <= op <= 0x8F) or (0xA6 <= op <= 0xAF):
            t += [v if v >= 0x80 else -1 for v in x[1:]]  # direct: keep SFR, mask iram vars (approx)
        elif op in (0x10, 0x20, 0x30, 0x72, 0x82, 0x92, 0xA0, 0xA2, 0xB0, 0xB2, 0xC2, 0xD2):
            t.append(x[1] if x[1] >= 0x80 else -1)       # bit addr: keep SFR bits
            t += list(x[2:])
        else:
            t += list(x[1:])
        toks.append(tuple(t))
        if stop_at_ret and op in (0x22, 0x32):
            break
        pc += n
    return toks

def ref_funcs():
    m = open(f'{REF}/{REFMAP}', encoding='latin1').read()
    syms = []
    for bank, addr, name in re.findall(r'^\s+C(\d?):([0-9A-F]{4})H\s+PUBLIC\s+(\S+)', m, re.M):
        syms.append(('C' if bank == '' else int(bank), int(addr, 16), name))
    # sizes: distance to next symbol in same bank space
    by = collections.defaultdict(list)
    for b, a, n in syms: by[b].append((a, n))
    out = []
    for b, lst in by.items():
        lst.sort()
        for i, (a, n) in enumerate(lst):
            nxt = lst[i+1][0] if i+1 < len(lst) else a + 64
            out.append((b, a, n, nxt - a))
    return out

def main():
    ref = open(f'{REF}/{REFBIN}', 'rb').read()
    IMG = os.environ.get('RTDIMG','ours'); CE = {'ours':0x26A5,'lbi':0x2000,'dev':0x26E1}[IMG]
    ours = open(f'{H}/{IMG}.bin', 'rb').read()
    rbank = lambda b: ref[(0 if b == 'C' else b)*0x10000:((0 if b == 'C' else b)+1)*0x10000]
    obank = lambda b: ours[b*0x10000:(b+1)*0x10000]
    # our function entries (Ghidra), common area once
    ent = set()
    for f in glob.glob(f'{H}/out/{IMG}_b*_funcs.tsv'):
        for l in open(f):
            n, e = l.split('\t')[:2]
            b = int(n.split('_b')[1]); a = int(e.split(':')[1], 16)
            ent.add(('C', a) if a < CE else (b, a))
    K = 10
    idx = collections.defaultdict(list)
    cache = {}
    for b, a in ent:
        toks = norm(obank(0 if b == 'C' else b), a, 3000)
        cache[(b, a)] = toks
        if len(toks) >= 4:
            idx[hashlib.md5(repr(toks[:K]).encode()).hexdigest()].append((b, a))
    res = []; used = set()
    for rb, ra, name, size in sorted(ref_funcs(), key=lambda r: -r[3]):
        rt = norm(rbank(rb), ra, 3000)
        if len(rt) < 4: continue
        cands = idx.get(hashlib.md5(repr(rt[:K]).encode()).hexdigest(), [])
        best = None
        for c in cands:
            ot = cache[c]
            if ot == rt: best = (c, 'exact', 1.0); break
            r = difflib.SequenceMatcher(None, ot, rt, autojunk=False).ratio()
            if r >= 0.85 and (best is None or r > best[2]): best = (c, 'fuzzy', r)
        if best and best[0] not in used:
            used.add(best[0])
            res.append((best[0][0], best[0][1], name, rb, ra, best[1], round(best[2], 3), len(rt)))
    with open(f'{H}/{NAMES}', 'w') as fo:
        fo.write('our_bank\tour_addr\tname\tref_bank\tref_addr\tmatch\tratio\tn_instr\n')
        for r in sorted(res, key=lambda r: (str(r[0]), r[1])):
            fo.write('%s\t%04X\t%s\t%s\t%04X\t%s\t%s\t%d\n' % r)
    c = collections.Counter(r[5] for r in res)
    print('ref funcs', len(ref_funcs()), 'our entries', len(ent), 'matched', len(res), dict(c))

if __name__ == '__main__':
    main()
