#!/usr/bin/env python3
"""m4_sparc_fronttail.py -- plan 940 (M4-SPARC-10, D252, D253): the front-range tail [0xf0005f48, 0xf000885c) of the SPARC kernel (30
symbols, 10,516 B: libc 11, _memmove, the millicode .mul .umul .udiv .div .urem .rem, .stret2/4/8, __ip_* 8, multiply_check) and the 16 B
__data item at 0xf010a7c0 that multiply_check uses, as one assembly file generated from the original bytes by the SPARC v7 decoder here
(canonical mnemonics, explicit immediate/register forms, L<addr> local labels, %hi/%lo for the address pairs), compiled with the kernel libc
command line (m3p939-cc) inside a copy of m3p939-stage, one object compared with __TEXT,__text pinned at 0xf0005f48 and __DATA,__data at
0xf010a7c0.  Iterations pNN (at most 8): stage 08_build/runs/tools/m4p940-pNN-stage, run m4p940-sparc-pNN.  07 unchanged; nothing accepted.
The generated text is a reconstruction from the original bytes, not recovered original source.
  python3 10_tools/reconstruction/m4_sparc_fronttail.py gen OUT.s | stage NN SOURCE | cmd NN | compare NN RECORD.json | diff NN
"""
import sys, os, json, hashlib, collections, shutil, struct, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
from m5_sparc_vmkern import obj_symbols

A, B = 0xf0005f48, 0xf000885c
TEXT_SIZE = B - A
DATA, DATA_SIZE = 0xf010a7c0, 16
SYMS = [('_abs', 0xf0005f48), ('_bcmp', 0xf0005f5c), ('_memcmp', 0xf0006138), ('_memset', 0xf000637c), ('.mul', 0xf00063e4), ('.umul', 0xf0006500),
        ('.udiv', 0xf0006600), ('.div', 0xf0006608), ('.urem', 0xf00068a0), ('.rem', 0xf00068a8), ('.stret4', 0xf0006b40), ('.stret8', 0xf0006b40),
        ('.stret2', 0xf0006b80), ('__ip_umul', 0xf0006bc0), ('__ip_mul', 0xf0006be4), ('__ip_umulcc', 0xf0006c08), ('__ip_mulcc', 0xf0006c48),
        ('__ip_udiv', 0xf0006ca4), ('__ip_div', 0xf0006ce0), ('__ip_udivcc', 0xf0006d7c), ('__ip_divcc', 0xf0006dd4), ('multiply_check', 0xf0006f88),
        ('_memcpy', 0xf00072a0), ('_strlen', 0xf0007438), ('_strcpy', 0xf0007528), ('_strncpy', 0xf000791c), ('_ffs', 0xf0007fac),
        ('_memmove', 0xf0007fd0), ('_strcmp', 0xf00081ac), ('_strncmp', 0xf00084e8)]
EXTERNAL = {0xf0003170: '_sys_trap'}
DATA_LABEL = 'Ldata'
REL = 'src/machdep/i386/libc/sparclib.s'
BASE = '08_build/runs/tools/m3p939-stage'
BASE_RUN = '08_build/runs/m3p939-cc'
KOUT = 'stage/V939__L2_010__strchr.o'
KSRC = 'src/src/machdep/i386/libc/strchr.c'
FP_BASE = '08_build/artifacts/m3p939/tools-post.txt'
MAX_ITER = 8
REG = ['%g0', '%g1', '%g2', '%g3', '%g4', '%g5', '%g6', '%g7', '%o0', '%o1', '%o2', '%o3', '%o4', '%o5', '%sp', '%o7',
       '%l0', '%l1', '%l2', '%l3', '%l4', '%l5', '%l6', '%l7', '%i0', '%i1', '%i2', '%i3', '%i4', '%i5', '%fp', '%i7']
COND = ['n', 'e', 'le', 'l', 'leu', 'cs', 'neg', 'vs', 'a', 'ne', 'g', 'ge', 'gu', 'cc', 'pos', 'vc']
ALU = {0x00: 'add', 0x01: 'and', 0x02: 'or', 0x03: 'xor', 0x04: 'sub', 0x05: 'andn', 0x06: 'orn', 0x07: 'xnor', 0x08: 'addx', 0x0c: 'subx',
       0x10: 'addcc', 0x11: 'andcc', 0x12: 'orcc', 0x13: 'xorcc', 0x14: 'subcc', 0x15: 'andncc', 0x16: 'orncc', 0x17: 'xnorcc', 0x18: 'addxcc',
       0x1c: 'subxcc', 0x20: 'taddcc', 0x21: 'tsubcc', 0x22: 'taddcctv', 0x23: 'tsubcctv', 0x24: 'mulscc', 0x25: 'sll', 0x26: 'srl', 0x27: 'sra',
       0x3c: 'save', 0x3d: 'restore'}
MEM = {0x00: 'ld', 0x01: 'ldub', 0x02: 'lduh', 0x03: 'ldd', 0x04: 'st', 0x05: 'stb', 0x06: 'sth', 0x07: 'std', 0x09: 'ldsb', 0x0a: 'ldsh',
       0x0d: 'ldstub', 0x0f: 'swap'}
STORE = {0x04, 0x05, 0x06, 0x07}
RDREG = {0x28: '%y', 0x29: '%psr', 0x2a: '%wim', 0x2b: '%tbr'}
WRREG = {0x30: '%y', 0x31: '%psr', 0x32: '%wim', 0x33: '%tbr'}


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m4_sparc_fronttail.py) ----
def simm13(x):
    v = x & 0x1fff
    return v - 0x2000 if v & 0x1000 else v


def label(a):
    return 'L%08x' % a


def operand2(x):
    """the second source: %reg (i = 0) or a signed 13-bit immediate (i = 1), spelled so that it assembles to the same i bit."""
    if (x >> 13) & 1:
        return '%d' % simm13(x)
    return REG[x & 31]


def address(x):
    """[rs1+rs2] (i = 0) or [rs1+simm] / [rs1-simm] (i = 1): always both parts, so the i bit is explicit."""
    rs1 = REG[(x >> 14) & 31]
    if (x >> 13) & 1:
        v = simm13(x)
        return '%s%s%d' % (rs1, '+' if v >= 0 else '-', abs(v))
    return '%s+%s' % (rs1, REG[x & 31])


def decode(x, pc):
    """(text, kind, target): kind in insn, branch, call, sethi; target = the absolute address of a branch/call, or imm22 << 10 for sethi.
    Raises ValueError for words outside the SPARC v7 integer set used here."""
    op = x >> 30
    if op == 1:
        t = (pc + ((x & 0x3fffffff) << 2)) & 0xffffffff
        return 'call', 'call', t
    rd = (x >> 25) & 31
    if op == 0:
        op2 = (x >> 22) & 7
        if op2 == 4:
            imm = x & 0x3fffff
            if rd == 0 and imm == 0:
                return 'nop', 'insn', None
            return 'sethi', 'sethi', imm << 10
        if op2 == 2:
            d = x & 0x3fffff
            d = d - 0x400000 if d & 0x200000 else d
            cond, an = (x >> 25) & 15, (x >> 29) & 1
            return 'b%s%s' % (COND[cond], ',a' if an else ''), 'branch', (pc + 4 * d) & 0xffffffff
        raise ValueError('format 2 op2 %d at %#x' % (op2, pc))
    op3 = (x >> 19) & 0x3f
    rs1 = REG[(x >> 14) & 31]
    if op == 2:
        if op3 in ALU:
            return '%s %s,%s,%s' % (ALU[op3], rs1, operand2(x), REG[rd]), 'insn', None
        if op3 in RDREG:
            assert (x >> 14) & 31 == 0 and x & 0x3fff == 0, hex(x)
            return 'rd %s,%s' % (RDREG[op3], REG[rd]), 'insn', None
        if op3 in WRREG:
            assert rd == 0, hex(x)
            return 'wr %s,%s,%s' % (rs1, operand2(x), WRREG[op3]), 'insn', None
        if op3 == 0x38:
            return 'jmpl %s,%s' % (address(x), REG[rd]), 'insn', None
        if op3 == 0x39:
            assert rd == 0, hex(x)
            return 'rett %s' % address(x), 'insn', None
        if op3 == 0x3a:
            cond = (x >> 25) & 15
            assert (x >> 29) & 1 == 0, hex(x)
            return 't%s %s' % (COND[cond], address(x)), 'insn', None
        raise ValueError('format 3 op3 %#x at %#x' % (op3, pc))
    if op3 in MEM:
        if op3 in STORE:
            return '%s %s,[%s]' % (MEM[op3], REG[rd], address(x)), 'insn', None
        return '%s [%s],%s' % (MEM[op3], address(x), REG[rd]), 'insn', None
    raise ValueError('memory op3 %#x at %#x' % (op3, pc))


def generate(words, syms=SYMS, external=EXTERNAL):
    """the assembly text for words (a list of 32-bit words from A): every in-range branch/call target and every in-range sethi/or address gets
    an L<addr> label; an out-of-range branch must be one of the external names; a sethi whose value is a kernel address (0xf0000000-0xf0200000)
    must be followed by or rd,simm13,rd and becomes %hi/%lo of a code label or of the data label."""
    n = len(words)
    end = A + 4 * n
    dec = [decode(words[i], A + 4 * i) for i in range(n)]
    targets, pairs = set(), {}
    for i, (t, k, tg) in enumerate(dec):
        pc = A + 4 * i
        if k in ('branch', 'call'):
            if A <= tg < end:
                targets.add(tg)
            else:
                assert tg in external, ('outside target', hex(pc), hex(tg))
        if k == 'sethi' and 0xf0000000 <= tg < 0xf0200000:
            y = words[i + 1]
            rd = (words[i] >> 25) & 31
            assert y >> 30 == 2 and (y >> 19) & 0x3f == 0x02 and (y >> 25) & 31 == rd and (y >> 14) & 31 == rd and (y >> 13) & 1, hex(pc)
            full = tg + simm13(y)
            if A <= full < end:
                targets.add(full)
                pairs[i] = label(full)
            else:
                assert full == DATA, ('address pair not the data item', hex(pc), hex(full))
                pairs[i] = DATA_LABEL
    names = collections.defaultdict(list)
    for nm, a in syms:
        names[a].append(nm)
    out = ['! sparclib.s -- the SPARC kernel library leaves [0xf0005f48, 0xf000885c) and the 16-byte data item at 0xf010a7c0 of multiply_check:',
           '! a reconstruction generated from the original SPARC mach_kernel bytes by 10_tools/reconstruction/m4_sparc_fronttail.py (plan 940,',
           '! D024, D237, D252, D253); project text, not recovered original source.  Canonical instruction forms; L<address> labels name the',
           '! original addresses.',
           '\t.text', '\t.align 2']
    for nm, a in syms:
        out.append('\t.globl %s' % nm)
    for i, (t, k, tg) in enumerate(dec):
        pc = A + 4 * i
        for nm in names.get(pc, []):
            out.append('%s:' % nm)
        if pc in targets:
            out.append('%s:' % label(pc))
        x = words[i]
        rd = REG[(x >> 25) & 31]
        if k == 'sethi':
            txt = 'sethi %%hi(%s),%s' % (pairs[i] if i in pairs else '0x%x' % tg, rd)
        elif i - 1 in pairs:
            txt = 'or %s,%%lo(%s),%s' % (rd, pairs[i - 1], rd)
        elif k in ('branch', 'call'):
            txt = '%s %s' % (t, label(tg) if A <= tg < end else external[tg])
        else:
            txt = t
        out.append('\t%s\t! %08x %08x' % (txt, pc, x))
    out += ['\t.data', '\t.align 3', '%s:\t! 0x%08x, used by multiply_check' % (DATA_LABEL, DATA)] + ['\t.long 0'] * (DATA_SIZE // 4)
    return '\n'.join(out) + '\n'


def vid(nn):
    assert re.match(r'^[0-9]{2}$', nn) and 1 <= int(nn) <= MAX_ITER, nn
    return 'p' + nn


def stage(nn):
    return '08_build/runs/tools/m4p940-%s-stage' % vid(nn)


def rid(nn):
    return 'm4p940-sparc-%s' % vid(nn)


def out(nn):
    return 'P940%s__sparclib.o' % vid(nn)


def cmdfile(nn):
    return '08_build/runs/tools/%s.cmd' % rid(nn)


def fp(nn):
    return ('08_build/artifacts/m4p940/%s-tools-pre.txt' % vid(nn), '08_build/artifacts/m4p940/%s-tools-post.txt' % vid(nn))


def kernel_line(run_cmd_lines, nn):
    """the m3p939-cc strchr compile line with the source and the output name changed (each once)."""
    k = [l for l in run_cmd_lines if l.startswith('RUN ') and l.endswith(' -o ' + KOUT)]
    assert len(k) == 1 and k[0].count(KSRC) == 1
    c = k[0].replace(KSRC, 'src/' + REL).replace(KOUT, 'stage/' + out(nn))
    assert W.dep_line(k[0]) in run_cmd_lines
    return c


def gates(ob, syms):
    """MH_OBJECT, SPARC big-endian; exactly __TEXT,__text 10516 (align <= 2) and __DATA,__data 16 (align <= 3); non-STABS symbols exactly
    the 30 external definitions at their offsets and the undefined _sys_trap; no local symbol."""
    secs = [(s['segname'], s['sectname'], s['size'], s['align']) for s in ob['sections']]
    g = collections.OrderedDict()
    g['mh_object'] = ob['filetype'] == 1
    g['sparc_big_endian'] = ob['cputype'] == 14 and ob['endian'] in ('big', '>')
    g['sections_ok'] = (len(secs) == 2 and secs[0][:3] == ('__TEXT', '__text', TEXT_SIZE) and secs[0][3] <= 2
                        and secs[1][:3] == ('__DATA', '__data', DATA_SIZE) and secs[1][3] <= 3)
    want = sorted([(n, 'SECT', '__text', True, a - A) for n, a in SYMS] + [('_sys_trap', 'UNDF', None, True, 0)])
    g['symbols_ok'] = sorted(syms) == want
    return g


def judge(global_ok, run_state, g, l1, data_equal):
    if not global_ok or run_state == 'bad':
        return dict(status='invalid', supported=False)
    if run_state == 'compile failed':
        return dict(status='compile failed', supported=False)
    if not all(g.values()):
        return dict(status='not supported (gate)', supported=False)
    tf = [x for x in l1['functions'] if x['section'] == '__TEXT,__text']
    spans = sorted({a for n, a in SYMS})
    sup = (l1['verdict'] == 'OBJECT_MATCH' and l1['reasons'] == [] and data_equal and len(tf) == len(spans) == 29
           and [x['image_range'][0] for x in tf] == spans
           and all(x['verdict'] == 'MATCH' and not x['bytes'] and not x['refs_differ'] and not x['refs_unverified'] for x in tf))
    return dict(status='supported' if sup else 'not supported', supported=sup)


# ---- file parts ----
def original_words(O):
    d = O.img.read(A, TEXT_SIZE)
    return [struct.unpack('>I', d[k:k + 4])[0] for k in range(0, TEXT_SIZE, 4)]


def original_ok(O):
    starts = sorted({a for n, a in SYMS})
    return (all(O.single(n) == a for n, a in SYMS) and O.extent(starts[-1]) == B - starts[-1]
            and all(O.extent(starts[j]) == starts[j + 1] - starts[j] for j in range(len(starts) - 1))
            and O.single('_sys_trap') == 0xf0003170 and O.img.read(DATA, DATA_SIZE) == bytes(DATA_SIZE) and O.single('_dk_ndrive') == DATA + DATA_SIZE)


def cmd_gen(outp):
    assert not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    assert original_ok(O)
    t = generate(original_words(O))
    open(outp, 'w').write(t)
    print(outp, sha(outp), t.count('\n'), 'lines')


def base_check():
    w = P.walk(BASE)
    m = json.load(open(BASE + '.manifest.json'))
    assert w == {e[0]: e[2] for e in m['files']} and m['plan'] == 939 and REL not in w, 'base stage'
    return w


def stage_check(nn):
    bw = base_check()
    m = json.load(open(stage(nn) + '.manifest.json'))
    w = P.walk(stage(nn))
    assert set(w) == set(bw) | {REL} and all(w[k] == bw[k] for k in bw)
    assert m == dict(plan=940, iteration=vid(nn), base=BASE, stage=stage(nn), added={REL: w[REL]}, source=m['source']) and sha(m['source'][0]) == w[REL] == m['source'][1]
    return w


def cmd_stage(nn, src):
    base_check()
    st = stage(nn)
    assert not os.path.exists(st) and src.startswith('scratch/p940/iter/%s/' % vid(nn)) and src.endswith('/sparclib.s'), (st, src)
    shutil.copytree(BASE, st, symlinks=False)
    d = os.path.join(st, REL)
    shutil.copyfile(src, d)
    os.chmod(d, 0o644)
    json.dump(dict(plan=940, iteration=vid(nn), base=BASE, stage=st, added={REL: sha(d)}, source=[src, sha(src)]), open(st + '.manifest.json', 'w'), indent=1)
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
        f.write('# plan 940 (%s): the generated sparclib.s of %s, -M then compile with the kernel libc line of %s\n' % (vid(nn), stage(nn), BASE_RUN))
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
    S['source'] = dict(sha256=hashlib.sha256(src.encode()).hexdigest(), lines=src.count('\n'), word_directives=len(re.findall(r'^\s*\.word\b', src, re.M)),
                       generated_equal=src == generate(original_words(O)))
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok')) and S['source']['word_directives'] == 0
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
        g = gates(ob, syms)
        u['gates'] = g
        u['word_diffs'] = word_diffs(O, d, ob) if ob['sections'] and ob['sections'][0]['sectname'] == '__text' else None
        ds = [s for s in ob['sections'] if s['sectname'] == '__data']
        u['data_equal'] = len(ds) == 1 and d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] == O.img.read(DATA, DATA_SIZE)
        c = O.mod.compare(O.img, p, {'__TEXT,__text': A, '__DATA,__data': DATA}, None, {'__TEXT,__text'})
        u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'],
                       functions=[dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                                       bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for x in c['functions']])
        u.update(judge(S['global_ok'], state, g, u['l1'], u['data_equal']))
    else:
        u.update(judge(S['global_ok'], state if state != 'ok' else 'bad', None, None, None))
    R['unit'] = u
    S[vid(nn)] = R
    S['status'], S['supported'] = u['status'], u['supported']
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', os.path.join(BASE_RUN, 'run.cmd'), FP_BASE] + list(fp(nn)) + [stage(nn) + '.manifest.json', os.path.join(stage(nn), REL),
                                                                                                   cmdfile(nn), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected')]
    if pub:
        files.append(os.path.join(rdir, 'output.manifest'))
    json.dump(dict(plan=940, decisions=['D252', 'D253'], iteration=vid(nn), stage_base=BASE, stage=stage(nn), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_fronttail.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py',
                                                                  'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the assembly is a reconstruction generated from the original '
                          'bytes (D253), not recovered source; the 16-byte __data size is this candidate\'s choice, not a fact of the original allocation',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], source=S['source'], run_state=state, status=u['status'], stderr=u['stderr'][:600], gates=u.get('gates'),
                          sections=u.get('sections'), relocations=u.get('relocations'), data_equal=u.get('data_equal'), l1=u.get('l1', {}).get('verdict'),
                          word_diffs=(len(u['word_diffs']), u['word_diffs'][:12]) if u.get('word_diffs') is not None else None), indent=1))


def cmd_diff(nn):
    """the first differing words with the original and object decoding (iteration aid, not evidence)."""
    import macho_obj
    O = P.OrigImg('sparc')
    p = os.path.join('08_build/runs', rid(nn), 'out', out(nn))
    d = open(p, 'rb').read()
    ob = macho_obj.parse(d)
    t = ob['sections'][0]
    iw = original_words(O)
    for k in word_diffs(O, d, ob)[:40]:
        w = struct.unpack('>I', d[t['offset'] + k:t['offset'] + k + 4])[0]
        print('%08x obj %08x %-34s orig %08x %s' % (A + k, w, decode(w, A + k)[0], iw[k // 4], decode(iw[k // 4], A + k)[0]))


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
