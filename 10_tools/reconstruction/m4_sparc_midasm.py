#!/usr/bin/env python3
"""m4_sparc_midasm.py -- plan 945 (M4-SPARC-15, D258): the assembly block of the SPARC middle range [0xf0094940, 0xf00976e4) (11,684 B;
224 symbols at 210 places: _save_context .. wu_chk_flt) as one assembly file generated from the original bytes.  The plan 942 decoder and
address-pair rule (m4_sparc_locore, not changed) plus: FP loads/stores (ld/ldd/st/std with %fN, %fsr, %fq), swapa, the five text strings
as .ascii/.byte, the four zero words as .long 0, a use scan that follows the fall-through of a conditional Bicc, FP memory ops writing no
integer register, and a relocation-site gate.  Compiled with the kernel libc line (m3p943-cc) in a copy of m3p943-stage; one object compared
with __TEXT,__text pinned at 0xf0094940.  Iterations pNN (at most 8).  07 unchanged.
  python3 10_tools/reconstruction/m4_sparc_midasm.py gen OUT.s | stage NN SOURCE | cmd NN | compare NN RECORD.json | diff NN
"""
import sys, os, json, hashlib, collections, shutil, struct, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_fronttail as F
import m4_sparc_locore as LC
from m5_sparc_vmkern import obj_symbols

A, B = 0xf0094940, 0xf00976e4
TEXT_SIZE = B - A
NSYMS, NPLACES = 224, 210
FIRST, NEXT = '_save_context', '_checksum_16'
STRINGS = [(0xf0095004, 49, 3), (0xf00950cc, 49, 3), (0xf0095508, 40, 0), (0xf0095530, 41, 0), (0xf0095559, 38, 1)]   # (start, bytes with NUL, zero padding after)
ZERO_WORDS = (0xf0094b0c, 0xf0095038, 0xf009503c, 0xf0096b1c)
KMIN, KMAX = LC.KMIN, LC.KMAX
REL = 'src/machdep/sparc/midasm.s'
BASE = '08_build/runs/tools/m3p943-stage'
BASE_RUN = '08_build/runs/m3p943-cc'
KOUT = 'stage/V943__L2_010__strchr.o'
KSRC = 'src/src/machdep/i386/libc/strchr.c'
FP_BASE = '08_build/artifacts/m3p943/tools-post.txt'
MAX_ITER = 8
FREG = ['%%f%d' % k for k in range(32)]
FPMEM = {0x20: 'ld', 0x21: 'ld', 0x23: 'ldd', 0x24: 'st', 0x25: 'st', 0x26: 'std', 0x27: 'std'}
FPSTORE = {0x24, 0x25, 0x26, 0x27}
RT_PAIR, RT_HI22, RT_LO10, RT_WDISP22, RT_WDISP30 = 1, 2, 3, 4, 5


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m4_sparc_midasm.py) ----
def fpreg(x):
    """the FP operand of an FP load/store: %fN, %fsr or %fq (rd must be 0 for the last two; even N for ldd/std)."""
    op3, rd = (x >> 19) & 0x3f, (x >> 25) & 31
    if op3 in (0x21, 0x25):
        assert rd == 0, ('%fsr with rd != 0', hex(x))
        return '%fsr'
    if op3 == 0x26:
        assert rd == 0, ('%fq with rd != 0', hex(x))
        return '%fq'
    if op3 in (0x23, 0x27):
        assert rd % 2 == 0, ('odd double FP register', hex(x))
    return FREG[rd]


def decode(x, pc):
    """the plan 942 decoder plus FP loads/stores and swapa ([rs1+rs2]asi; the i bit must be 0)."""
    if x >> 30 == 3:
        op3 = (x >> 19) & 0x3f
        if op3 in FPMEM:
            f = fpreg(x)
            return ('%s %s,[%s]' % (FPMEM[op3], f, F.address(x)) if op3 in FPSTORE else '%s [%s],%s' % (FPMEM[op3], F.address(x), f)), 'insn', None
        if op3 == 0x1f:
            assert (x >> 13) & 1 == 0, hex(x)
            return 'swapa [%s+%s]%d,%s' % (F.REG[(x >> 14) & 31], F.REG[x & 31], (x >> 5) & 0xff, F.REG[(x >> 25) & 31]), 'insn', None
    return LC.decode(x, pc)


def writes(x):
    """the integer registers an instruction writes: FP loads/stores write none, swapa writes rd, otherwise the plan 942 rule."""
    if x >> 30 == 3:
        op3 = (x >> 19) & 0x3f
        if op3 in FPMEM:
            return set()
        if op3 == 0x1f:
            return {(x >> 25) & 31}
    return LC.writes(x)


def stops(x):
    """a control transfer after whose delay slot the use scan stops: call, jmpl, rett, Ticc, and ba/bn (Bicc/FBfcc/CBccc with cond a or n);
    a conditional branch lets the scan go on along the fall-through path."""
    if x >> 30 == 0 and (x >> 22) & 7 in (2, 6, 7):
        return (x >> 25) & 15 in (0, 8)
    return LC.is_cti(x)


def uses_of(words, i, data=frozenset()):
    """the indices after sethi i that use its register as rs1 with an immediate: stop before the instruction after the delay slot of a
    stopping control transfer, after an instruction that writes the register (a use that also writes it is still a use), or at a data word."""
    r = (words[i] >> 25) & 31
    out, cti = [], None
    for j in range(i + 1, min(i + 9, len(words))):
        if j in data or (cti is not None and j > cti + 1):
            break
        y = words[j]
        if y >> 30 in (2, 3) and (y >> 14) & 31 == r and (y >> 13) & 1:
            out.append(j)
        if r in writes(y):
            break
        if stops(y) and cti is None:
            cti = j
    return out


def data_words():
    """{word index: ('zero',) or ('strings', [(start, bytes, pad), ...])}: the first word of each string run carries the run."""
    runs = []
    for s, n, pad in STRINGS:
        e = s + n + pad
        if runs and runs[-1][1] == s:
            runs[-1][1] = e
            runs[-1][2].append((s, n, pad))
        else:
            runs.append([s, e, [(s, n, pad)]])
    out = {}
    for s, e, ss in runs:
        assert s % 4 == 0 and e % 4 == 0, (hex(s), hex(e))
        out[(s - A) // 4] = ('strings', ss)
        for k in range((s - A) // 4 + 1, (e - A) // 4):
            out[k] = ('cont',)
    for z in ZERO_WORDS:
        assert (z - A) // 4 not in out
        out[(z - A) // 4] = ('zero',)
    return out


def ascii_text(b):
    """the .ascii operand of printable bytes plus newlines (\\ and " escaped)."""
    out = []
    for c in b:
        if c == 10:
            out.append('\\n')
        elif c in (0x22, 0x5c):
            out.append('\\' + chr(c))
        else:
            assert 0x20 <= c <= 0x7e, c
            out.append(chr(c))
    return '"%s"' % ''.join(out)


def plan_refs(words, ext_syms, data):
    """{index: text} for the address-pair words and the branch/call words; labels; the undefined names; the expected relocation sites
    {byte offset: type}; the number of pair uses.  ext_syms: (sorted addresses, {address: [names in symbol-table order]}) outside [A, B)."""
    addrs, order = ext_syms
    n = len(words)
    end = A + 4 * n
    str_starts = {s for s, _, _ in STRINGS}
    labels, texts, undef, relocs, pair_count = set(), {}, set(), {}, 0

    def target(x):
        if A <= x < end:
            k = (x - A) // 4
            assert x in str_starts or (x % 4 == 0 and k not in data), ('in-range target not an instruction or string start', hex(x))
            labels.add(x)
            return F.label(x)
        nm, off = LC.name_at(addrs, order, x)
        undef.add(nm)
        return nm if off == 0 else '%s+%d' % (nm, off)

    for i in range(n):
        if i in data:
            continue
        x = words[i]
        t, k, tg = decode(x, A + 4 * i)
        if k in ('branch', 'call'):
            texts[i] = '%s %s' % (t, target(tg))
            if not (A <= tg < end):
                relocs[4 * i] = RT_WDISP30 if k == 'call' else RT_WDISP22
        if k == 'sethi' and KMIN <= tg < KMAX:
            us = uses_of(words, i, data)
            rd = F.REG[(x >> 25) & 31]
            if not us:
                texts[i] = 'sethi %%hi(0x%x),%s' % (tg, rd)                      # a constant, no immediate use
                continue
            first = None
            for j in us:
                y = words[j]
                full = tg + F.simm13(y)
                assert full & ~0x3ff == tg and F.simm13(y) == full & 0x3ff, ('use is not %lo', hex(A + 4 * j))
                T = target(full)
                first = first or T
                rs1 = F.REG[(y >> 14) & 31]
                rdy = F.REG[(y >> 25) & 31]
                op, op3 = y >> 30, (y >> 19) & 0x3f
                if op == 2 and op3 == 0x38:
                    texts[j] = 'jmpl %s+%%lo(%s),%s' % (rs1, T, rdy)
                elif op == 2 and op3 in F.ALU:
                    texts[j] = '%s %s,%%lo(%s),%s' % (F.ALU[op3], rs1, T, rdy)
                elif op == 3 and op3 in F.MEM:
                    texts[j] = ('%s %s,[%s+%%lo(%s)]' % (F.MEM[op3], rdy, rs1, T) if op3 in LC.STORE else '%s [%s+%%lo(%s)],%s' % (F.MEM[op3], rs1, T, rdy))
                elif op == 3 and op3 in FPMEM:
                    f = fpreg(y)
                    texts[j] = ('%s %s,[%s+%%lo(%s)]' % (FPMEM[op3], f, rs1, T) if op3 in FPSTORE else '%s [%s+%%lo(%s)],%s' % (FPMEM[op3], rs1, T, f))
                else:
                    raise AssertionError(('use kind', hex(A + 4 * j), hex(y)))
                assert 4 * j not in relocs, hex(A + 4 * j)
                relocs[4 * j] = RT_LO10
                pair_count += 1
            texts[i] = 'sethi %%hi(%s),%s' % (first, rd)
            relocs[4 * i] = RT_HI22
    return texts, labels, undef, relocs, pair_count


def generate(words, ext_syms, syms):
    """(source, undefined names, expected relocation sites, pair uses).  syms: [(name, address)] of the original symbols in [A, B)."""
    data = data_words()
    for k, v in data.items():
        if v == ('zero',):
            assert words[k] == 0, hex(A + 4 * k)
    texts, labels, undef, relocs, pairs = plan_refs(words, ext_syms, data)
    names = collections.defaultdict(list)
    for nm, a in syms:
        names[a].append(nm)
    str_starts = {s for s, _, _ in STRINGS}
    inside = {A + 4 * k for k, v in data.items() if v[0] != 'zero'}                   # words of the string runs
    for a in set(names) | labels:                                                    # a name or label inside a run only at a string start
        assert not any(w <= a < w + 4 for w in inside) or a in str_starts, ('name or label inside a string run', hex(a))
    raw = b''.join(struct.pack('>I', w) for w in words)
    out = ['! midasm.s -- the assembly block of the SPARC middle range [0xf0094940, 0xf00976e4): context save and load, bcopy and bzero,',
           '! hardware block copy, FPU handling, spl, setjmp and longjmp, MMU and physical access, window overflow and underflow: a',
           '! reconstruction generated from the original SPARC mach_kernel bytes by 10_tools/reconstruction/m4_sparc_midasm.py (plan 945,',
           '! D024, D237, D258); project text, not recovered original source.  Canonical instruction forms; L<address> labels name the',
           '! original addresses; five text strings and four zero words are data.',
           '\t.text', '\t.align 2']
    out += ['\t.globl %s' % nm for nm, a in syms]
    for i, x in enumerate(words):
        pc = A + 4 * i
        d = data.get(i)
        if d == ('cont',):
            continue
        if d and d[0] == 'strings':
            for s, n, pad in d[1]:
                out += ['%s:' % nm for nm in names.get(s, [])]
                if s in labels:
                    out.append('%s:' % F.label(s))
                b = raw[s - A:s - A + n]
                assert b[-1] == 0 and 0 not in b[:-1] and raw[s - A + n:s - A + n + pad] == bytes(pad), hex(s)
                out.append('\t.ascii %s\t! %08x string' % (ascii_text(b[:-1]), s))
                out += ['\t.byte 0'] * (1 + pad)
            continue
        out += ['%s:' % nm for nm in names.get(pc, [])]
        if pc in labels:
            out.append('%s:' % F.label(pc))
        if d == ('zero',):
            out.append('\t.long 0x0\t! %08x zero word' % pc)
            continue
        txt = texts.get(i)
        if txt is None:
            txt, k, tg = decode(x, pc)
            if k == 'sethi':                                                   # a constant sethi (no kernel address): the value as %hi
                txt = 'sethi %%hi(0x%x),%s' % (tg, F.REG[(x >> 25) & 31])
            assert k not in ('branch', 'call'), hex(pc)
        out.append('\t%s\t! %08x %08x' % (txt, pc, x))
    return '\n'.join(out) + '\n', undef, relocs, pairs


def block_syms(O):
    """[(name, address)] of the original non-STABS SECT symbols in [A, B), by address then symbol-table order."""
    s = [(y['value'], k, y['name']) for k, y in enumerate(O.img.o['symbols']) if not y['stab'] and y['kind'] == 'SECT' and A <= y['value'] < B]
    return [(n, a) for a, k, n in sorted(s)]


def ext_symbols(O):
    """(sorted addresses, {address: [names in symbol-table order]}) of the original non-STABS SECT symbols outside [A, B)."""
    order = collections.OrderedDict()
    for y in O.img.o['symbols']:
        if not y['stab'] and y['kind'] == 'SECT' and not (A <= y['value'] < B):
            order.setdefault(y['value'], []).append(y['name'])
    return sorted(order), order


def vid(nn):
    assert re.match(r'^[0-9]{2}$', nn) and 1 <= int(nn) <= MAX_ITER, nn
    return 'p' + nn


def stage(nn):
    return '08_build/runs/tools/m4p945-%s-stage' % vid(nn)


def rid(nn):
    return 'm4p945-sparc-%s' % vid(nn)


def out(nn):
    return 'P945%s__midasm.o' % vid(nn)


def cmdfile(nn):
    return '08_build/runs/tools/%s.cmd' % rid(nn)


def fp(nn):
    return ('08_build/artifacts/m4p945/%s-tools-pre.txt' % vid(nn), '08_build/artifacts/m4p945/%s-tools-post.txt' % vid(nn))


def kernel_line(run_cmd_lines, nn):
    k = [l for l in run_cmd_lines if l.startswith('RUN ') and l.endswith(' -o ' + KOUT)]
    assert len(k) == 1 and k[0].count(KSRC) == 1
    c = k[0].replace(KSRC, 'src/' + REL).replace(KOUT, 'stage/' + out(nn))
    assert W.dep_line(k[0]) in run_cmd_lines
    return c


def reloc_sites(ob):
    """{byte offset: type} of the non-PAIR relocations of the object's __text, and whether every site has exactly one."""
    rs = [r for s in ob['sections'] if s['sectname'] == '__text' for r in s['relocs'] if r.get('type') != RT_PAIR]
    sites = collections.Counter(r['address'] for r in rs)
    return {r['address']: r['type'] for r in rs}, all(v == 1 for v in sites.values())


def gates(ob, syms, undef, want_relocs, block):
    secs = [(s['segname'], s['sectname'], s['size'], s['align']) for s in ob['sections']]
    g = collections.OrderedDict()
    g['mh_object'] = ob['filetype'] == 1
    g['sparc_big_endian'] = ob['cputype'] == 14 and ob['endian'] in ('big', '>')
    g['sections_ok'] = len(secs) == 1 and secs[0][:3] == ('__TEXT', '__text', TEXT_SIZE) and secs[0][3] <= 2
    want = sorted([(n, 'SECT', '__text', True, a - A) for n, a in block] + [(u, 'UNDF', None, True, 0) for u in undef])
    g['symbols_ok'] = sorted(syms) == want
    got, single = reloc_sites(ob)
    g['relocations_ok'] = single and got == want_relocs
    return g


def judge(global_ok, run_state, g, l1, block):
    if not global_ok or run_state == 'bad':
        return dict(status='invalid', supported=False)
    if run_state == 'compile failed':
        return dict(status='compile failed', supported=False)
    if not all(g.values()):
        return dict(status='not supported (gate)', supported=False)
    tf = [x for x in l1['functions'] if x['section'] == '__TEXT,__text']
    starts = sorted({a for n, a in block})
    ends = starts[1:] + [B]
    sup = (l1['verdict'] == 'OBJECT_MATCH' and l1['reasons'] == [] and len(tf) == len(starts) == NPLACES
           and [list(x['image_range']) for x in tf] == [[a, b] for a, b in zip(starts, ends)]
           and all(x['verdict'] == 'MATCH' and not x['bytes'] and not x['refs_differ'] and not x['refs_unverified'] for x in tf))
    return dict(status='supported' if sup else 'not supported', supported=sup)


# ---- file parts ----
def original_words(O):
    d = O.img.read(A, TEXT_SIZE)
    return [struct.unpack('>I', d[k:k + 4])[0] for k in range(0, TEXT_SIZE, 4)]


def original_ok(O):
    bs = block_syms(O)
    starts = sorted({a for n, a in bs})
    return (len(bs) == NSYMS and len(starts) == NPLACES and starts[0] == A and bs[0] == (FIRST, A) and O.single(NEXT) == B
            and all(a % 4 == 0 for a in starts) and not any(n.startswith('L') for n, a in bs)
            and all(O.extent(starts[j]) == starts[j + 1] - starts[j] for j in range(len(starts) - 1)) and O.extent(starts[-1]) == B - starts[-1])


def generated(O):
    return generate(original_words(O), ext_symbols(O), block_syms(O))


def cmd_gen(outp):
    assert not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    assert original_ok(O)
    t, undef, relocs, pairs = generated(O)
    open(outp, 'w').write(t)
    print(outp, sha(outp), t.count('\n'), 'lines; undefined', len(undef), 'pairs (uses)', pairs, 'relocation sites', len(relocs),
          dict(collections.Counter(relocs.values())))


def base_check():
    w = P.walk(BASE)
    m = json.load(open(BASE + '.manifest.json'))
    assert w == {e[0]: e[2] for e in m['files']} and m['plan'] == 943 and REL not in w, 'base stage'
    return w


def stage_check(nn):
    bw = base_check()
    m = json.load(open(stage(nn) + '.manifest.json'))
    w = P.walk(stage(nn))
    assert set(w) == set(bw) | {REL} and all(w[k] == bw[k] for k in bw)
    assert m == dict(plan=945, iteration=vid(nn), base=BASE, stage=stage(nn), added={REL: w[REL]}, source=m['source']) and sha(m['source'][0]) == w[REL] == m['source'][1]
    return w


def cmd_stage(nn, src):
    base_check()
    st = stage(nn)
    assert not os.path.exists(st) and src.startswith('scratch/p945/iter/%s/' % vid(nn)) and src.endswith('/midasm.s'), (st, src)
    shutil.copytree(BASE, st, symlinks=False)
    d = os.path.join(st, REL)
    assert not os.path.exists(d)
    shutil.copyfile(src, d)
    os.chmod(d, 0o644)
    json.dump(dict(plan=945, iteration=vid(nn), base=BASE, stage=st, added={REL: sha(d)}, source=[src, sha(src)]), open(st + '.manifest.json', 'w'), indent=1)
    stage_check(nn)
    print('stage', st, sha(d))


def commands(nn):
    c = kernel_line(open(os.path.join(BASE_RUN, 'run.cmd')).read().split('\n'), nn)
    return [W.dep_line(c), c], ['EXPECT ' + out(nn)]


def cmd_cmd(nn):
    stage_check(nn)
    runs, exps = commands(nn)
    p = cmdfile(nn)
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 945 (%s): the generated midasm.s of %s, -M then compile with the kernel libc line of %s\n' % (vid(nn), stage(nn), BASE_RUN))
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def run_info(nn, runs, exps):
    rdir = os.path.join('08_build/runs', rid(nn))
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [rid(nn), str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    ent = {l.split(' ')[2][4:]: (l.split(' ')[0], int(l.split(' ')[1])) for l in exp.split('\n') if l and l.split(' ')[2].startswith('src/')}
    chk['src_is_stage'] = ent == {k: (h, os.path.getsize(os.path.join(stage(nn), k))) for k, h in P.walk(stage(nn)).items()}
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(V.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == stage(nn)
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(cmdfile(nn)).read().split('\n')[1:-1] == runs + exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    base = os.path.join(rdir, 'out' if pub else 'stage')
    status = [l.split() for l in open(os.path.join(base, '_log', 'status')).read().splitlines()]
    chk['status_lines'] = V.status_ok(status, len(runs))
    failed = chk['status_lines'] and status[1][1] != '0'
    if pub:
        man = {l.split(' ')[2]: (l.split(' ')[0], int(l.split(' ')[1])) for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n') if l.strip()}
        outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
        chk['output_manifest'] = (not failed and sorted(x[len('stage/'):] for x in man) == [x for x in outset if x != 'run.json']
                                  and all((sha(os.path.join(rdir, 'out', x[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', x[len('stage/'):]))) == man[x] for x in man)
                                  and 'stage/' + out(nn) in man)
    ok = all(chk.values())
    state = 'ok' if ok and pub and not failed else ('compile failed' if chk['status_lines'] and status[0][1] == '0' and failed else 'bad')
    return rdir, pub, base, status, chk, state


def word_diffs(O, d, ob):
    t = ob['sections'][0]
    rs = set(r['address'] for r in t['relocs'] if 'address' in r)
    ow = [struct.unpack('>I', d[t['offset'] + k:t['offset'] + k + 4])[0] for k in range(0, min(t['size'], TEXT_SIZE), 4)]
    iw = original_words(O)
    return [4 * k for k in range(min(len(ow), len(iw))) if ow[k] != iw[k] and 4 * k not in rs]


def cmd_compare(nn, outp):
    import macho_obj
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    try:
        stage_check(nn)
        S['stage_ok'] = True
    except (AssertionError, KeyError):
        S['stage_ok'] = False
    f2 = [open(x).read() for x in fp(nn)]
    S['fingerprints_ok'] = f2[0] == f2[1] == open(FP_BASE).read()
    S['original_ok'] = original_ok(O)
    src = open(os.path.join(stage(nn), REL)).read()
    block = block_syms(O)
    gen, undef, want_relocs, pairs = generated(O)
    S['source'] = dict(sha256=hashlib.sha256(src.encode()).hexdigest(), lines=src.count('\n'), word_directives=len(re.findall(r'^\s*\.word\b', src, re.M)),
                       generated_equal=src == gen, undefined=sorted(undef), pair_uses=pairs,
                       relocation_sites=dict(sorted(collections.Counter(want_relocs.values()).items())))
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok')) and S['source']['word_directives'] == 0 and S['source']['generated_equal']
    runs, exps = commands(nn)
    rdir, pub, base, status, chk, state = run_info(nn, runs, exps)
    R = collections.OrderedDict(run=rid(nn), stage=stage(nn), published=pub, status=status, run_checks=chk, run_state=state)
    u = collections.OrderedDict()
    p = os.path.join(base, out(nn))
    u['stderr'] = open(os.path.join(base, '_log', '01.err'), 'rb').read().decode('latin1')
    if state == 'ok' and os.path.isfile(p):
        d = open(p, 'rb').read()
        ob = macho_obj.parse(d)
        syms = obj_symbols(ob)
        u['object'] = [p, sha(p)]
        u['sections'] = [[s['segname'], s['sectname'], s['size'], s['align']] for s in ob['sections']]
        u['symbols'] = sorted(syms)
        u['relocations'] = dict(collections.Counter('%s%s%s' % (r.get('type'), 's' if r.get('scattered') else '', 'x' if r.get('extern') else '')
                                                    for s in ob['sections'] for r in s['relocs']))
        got, single = reloc_sites(ob)
        u['relocation_sites'] = dict(missing=sorted(k for k in want_relocs if k not in got)[:40], extra=sorted(k for k in got if k not in want_relocs)[:40],
                                     wrong_type=sorted(k for k in got if k in want_relocs and got[k] != want_relocs[k])[:40], single=single)
        g = gates(ob, syms, undef, want_relocs, block)
        u['gates'] = g
        u['word_diffs'] = word_diffs(O, d, ob) if ob['sections'] and ob['sections'][0]['sectname'] == '__text' else None
        c = O.mod.compare(O.img, p, {'__TEXT,__text': A}, None, {'__TEXT,__text'})
        u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'],
                       functions=[dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                                       bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for x in c['functions']])
        u.update(judge(S['global_ok'], state, g, u['l1'], block))
    else:
        u.update(judge(S['global_ok'], state if state != 'ok' else 'bad', None, None, block))
    R['unit'] = u
    S[vid(nn)] = R
    S['status'], S['supported'] = u['status'], u['supported']
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', os.path.join(BASE_RUN, 'run.cmd'), FP_BASE] + list(fp(nn)) + [stage(nn) + '.manifest.json', os.path.join(stage(nn), REL),
                                                                                                   cmdfile(nn), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected')]
    if pub:
        files.append(os.path.join(rdir, 'output.manifest'))
    json.dump(dict(plan=945, decisions=['D258'], iteration=vid(nn), stage_base=BASE, stage=stage(nn), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_midasm.py', 'm4_sparc_locore.py', 'm4_sparc_fronttail.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py',
                                                                  'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the assembly is a reconstruction generated from the original '
                          'bytes (D258), not recovered source; the block is a chosen unit (plan 944), not a proven original object boundary; the file name and '
                          'place, the original file division and the owners of the outside data are not fixed here',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], source={k: v for k, v in S['source'].items() if k != 'undefined'}, undefined=len(undef), run_state=state,
                          status=u['status'], stderr=u['stderr'][:800], gates=u.get('gates'), sections=u.get('sections'), relocations=u.get('relocations'),
                          relocation_sites=u.get('relocation_sites'), l1=u.get('l1', {}).get('verdict'),
                          word_diffs=(len(u['word_diffs']), u['word_diffs'][:12]) if u.get('word_diffs') is not None else None), indent=1))


def cmd_diff(nn):
    import macho_obj
    O = P.OrigImg('sparc')
    p = os.path.join('08_build/runs', rid(nn), 'out', out(nn))
    d = open(p, 'rb').read()
    ob = macho_obj.parse(d)
    t = ob['sections'][0]
    iw = original_words(O)
    data = data_words()
    for k in word_diffs(O, d, ob)[:40]:
        w = struct.unpack('>I', d[t['offset'] + k:t['offset'] + k + 4])[0]
        print('%08x obj %08x orig %08x %s' % (A + k, w, iw[k // 4], 'data' if k // 4 in data else decode(iw[k // 4], A + k)[0]))


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'gen':
        cmd_gen(a[1])
    elif len(a) == 3 and a[0] == 'stage':
        cmd_stage(a[1], a[2])
    elif len(a) == 2 and a[0] == 'cmd':
        cmd_cmd(a[1])
    elif len(a) == 3 and a[0] == 'compare':
        cmd_compare(a[1], a[2])
    elif len(a) == 2 and a[0] == 'diff':
        cmd_diff(a[1])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
