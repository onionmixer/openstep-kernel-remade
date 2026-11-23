#!/usr/bin/env python3
"""m4_sparc_locore.py -- plan 942 (M4-SPARC-12, D255): the SPARC kernel front [0xf0002000, 0xf0005248) (trap table _scb, start, trap and window
handling; 32 symbols, 12,872 B) as one assembly file generated from the original bytes, using the plan 940 decoder (m4_sparc_fronttail, not
changed) plus ASI loads/stores, the 16 data words at 0xf0003000-0xf000303f as .long, and general address pairs (every kernel-address sethi and
the instructions that use its register with an immediate become %hi(T) / %lo(T); T = this file's label inside the range, else the original
symbol at or below the address (the first alias in symbol-table order) plus a distance).  Compiled with the kernel libc line (m3p941-cc) in a
copy of m3p941-stage; one object compared with __TEXT,__text pinned at 0xf0002000.  Iterations pNN (at most 8).  07 unchanged.
  python3 10_tools/reconstruction/m4_sparc_locore.py gen OUT.s | stage NN SOURCE | cmd NN | compare NN RECORD.json | diff NN
"""
import sys, os, json, hashlib, collections, shutil, struct, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_fronttail as F
from m5_sparc_vmkern import obj_symbols

A, B = 0xf0002000, 0xf0005248
TEXT_SIZE = B - A
DATA_WORDS = (0xf0003000, 0xf0003040)
SYMS = [('_scb', 0xf0002000), ('_start', 0xf0002000), ('_zeros', 0xf0003000), ('_trapinfo', 0xf0003020), ('_romp', 0xf0003030), ('_dvec', 0xf0003034),
        ('_bootops', 0xf0003038), ('_nwindows', 0xf000303c), ('entry', 0xf0003040), ('_return_with_state', 0xf0003144), ('_sys_trap', 0xf0003170),
        ('sys_trap', 0xf0003170), ('st_chk_flt', 0xf0003434), ('sys_rtt', 0xf00034a0), ('sr_chk_flt', 0xf00035e0), ('syscall', 0xf00038c4),
        ('machcall', 0xf00038ec), ('fault', 0xf0003914), ('interrupt', 0xf00039bc), ('level10', 0xf0004e70), ('_flush_windows', 0xf0004e98),
        ('_reset_windows', 0xf0004ecc), ('_flush_user_windows', 0xf0004efc), ('_trash_user_windows', 0xf0004f4c), ('_montrap', 0xf00050ec),
        ('_trap_ff_tcode', 0xf0005160), ('_trap_fe_tcode', 0xf0005170), ('mon_breakpoint_vec', 0xf00051c8), ('_kadb_tcode', 0xf00051d8),
        ('_set_auxioreg', 0xf00051e8), ('_get_mmu_entry', 0xf0005238), ('_get_iommu_entry', 0xf0005240)]
KMIN, KMAX = 0xf0000000, 0xf0200000
REL = 'src/machdep/sparc/locore.s'
BASE = '08_build/runs/tools/m3p941-stage'
BASE_RUN = '08_build/runs/m3p941-cc'
KOUT = 'stage/V941__L2_010__strchr.o'
KSRC = 'src/src/machdep/i386/libc/strchr.c'
FP_BASE = '08_build/artifacts/m3p941/tools-post.txt'
MAX_ITER = 8
ASI_OPS = {0x10: 'lda', 0x11: 'lduba', 0x12: 'lduha', 0x13: 'ldda', 0x14: 'sta', 0x15: 'stba', 0x16: 'stha', 0x17: 'stda', 0x19: 'ldsba', 0x1a: 'ldsha'}
ASI_STORE = {0x14, 0x15, 0x16, 0x17}
STORE = {0x04, 0x05, 0x06, 0x07}


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m4_sparc_locore.py) ----
def decode(x, pc):
    """the plan 940 decoder plus the alternate-space loads/stores ([rs1+rs2]asi; the i bit must be 0)."""
    if x >> 30 == 3 and (x >> 19) & 0x3f in ASI_OPS:
        op3 = (x >> 19) & 0x3f
        assert (x >> 13) & 1 == 0, hex(x)
        adr = '[%s+%s]%d' % (F.REG[(x >> 14) & 31], F.REG[x & 31], (x >> 5) & 0xff)
        rd = F.REG[(x >> 25) & 31]
        return ('%s %s,%s' % (ASI_OPS[op3], rd, adr) if op3 in ASI_STORE else '%s %s,%s' % (ASI_OPS[op3], adr, rd)), 'insn', None
    return F.decode(x, pc)


def writes(x):
    """the integer registers an instruction writes (for the use scan)."""
    op = x >> 30
    rd = (x >> 25) & 31
    if op == 1:
        return {15}
    if op == 0:
        return {rd} if (x >> 22) & 7 == 4 else set()
    if op == 2:
        op3 = (x >> 19) & 0x3f
        return set() if op3 in (0x30, 0x31, 0x32, 0x33, 0x39, 0x3a) else {rd}
    op3 = (x >> 19) & 0x3f
    if op3 in STORE or op3 in ASI_STORE:
        return set()
    return {rd, rd + 1} if op3 in (0x03, 0x13) else {rd}


def is_cti(x):
    op = x >> 30
    return op == 1 or (op == 0 and (x >> 22) & 7 in (2, 6, 7)) or (op == 2 and (x >> 19) & 0x3f in (0x38, 0x39, 0x3a))


def uses_of(words, i):
    """the indices after sethi i that use its register as rs1 with an immediate, in straight-line order: stop before the instruction after a
    control transfer's delay slot, and after an instruction that writes the register (a use that also writes it is still a use)."""
    r = (words[i] >> 25) & 31
    out, cti = [], None
    for j in range(i + 1, min(i + 9, len(words))):
        if cti is not None and j > cti + 1:
            break
        y = words[j]
        if y >> 30 in (2, 3) and (y >> 14) & 31 == r and (y >> 13) & 1:
            out.append(j)
        if r in writes(y):
            break
        if is_cti(y) and cti is None:
            cti = j
    return out


def name_at(syms_sorted, alias_order, x):
    """the original symbol at or below x (the first alias in symbol-table order) and the distance."""
    v = max(a for a in syms_sorted if a <= x)
    return alias_order[v][0], x - v


def plan_refs(words, ext_syms):
    """{index: text} for the address-pair words and the branch/call words, and the undefined name set.  ext_syms: (sorted addresses,
    {address: [names in symbol-table order]}) of the original symbols outside the range."""
    addrs, order = ext_syms
    n = len(words)
    end = A + 4 * n
    data = set(range((DATA_WORDS[0] - A) // 4, (DATA_WORDS[1] - A) // 4))
    labels, texts, undef, pair_count = set(), {}, set(), 0

    def target(x):
        if A <= x < end:
            assert x % 4 == 0, ('in-range target not word-aligned', hex(x))
            labels.add(x)
            return F.label(x)
        nm, off = name_at(addrs, order, x)
        undef.add(nm)
        return nm if off == 0 else '%s+%d' % (nm, off)

    for i in range(n):
        if i in data:
            continue
        x = words[i]
        t, k, tg = decode(x, A + 4 * i)
        if k in ('branch', 'call'):
            texts[i] = '%s %s' % (t, target(tg))
        if k == 'sethi' and KMIN <= tg < KMAX:
            us = uses_of(words, i)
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
                    texts[j] = ('%s %s,[%s+%%lo(%s)]' % (F.MEM[op3], rdy, rs1, T) if op3 in STORE else '%s [%s+%%lo(%s)],%s' % (F.MEM[op3], rs1, T, rdy))
                else:
                    raise AssertionError(('use kind', hex(A + 4 * j), hex(y)))
                pair_count += 1
            texts[i] = 'sethi %%hi(%s),%s' % (first, rd)
    return texts, labels, undef, pair_count


def generate(words, ext_syms, syms=SYMS):
    texts, labels, undef, pairs = plan_refs(words, ext_syms)
    names = collections.defaultdict(list)
    for nm, a in syms:
        names[a].append(nm)
    data = set(range((DATA_WORDS[0] - A) // 4, (DATA_WORDS[1] - A) // 4))
    out = ['! locore.s -- the SPARC kernel front [0xf0002000, 0xf0005248): the trap table _scb, start, trap and window handling: a',
           '! reconstruction generated from the original SPARC mach_kernel bytes by 10_tools/reconstruction/m4_sparc_locore.py (plan 942,',
           '! D024, D237, D255); project text, not recovered original source.  Canonical instruction forms; L<address> labels name the',
           '! original addresses; the words 0xf0003000-0xf000303f are data.',
           '\t.text', '\t.align 2']
    out += ['\t.globl %s' % nm for nm, a in syms]
    for i, x in enumerate(words):
        pc = A + 4 * i
        out += ['%s:' % nm for nm in names.get(pc, [])]
        if pc in labels:
            out.append('%s:' % F.label(pc))
        if i in data:
            out.append('\t.long 0x%x\t! %08x data' % (x, pc))
            continue
        txt = texts.get(i)
        if txt is None:
            txt, k, tg = decode(x, pc)
            if k == 'sethi':                                                   # a constant sethi (no kernel address): the value as %hi
                txt = 'sethi %%hi(0x%x),%s' % (tg, F.REG[(x >> 25) & 31])
            assert k not in ('branch', 'call'), hex(pc)
        out.append('\t%s\t! %08x %08x' % (txt, pc, x))
    return '\n'.join(out) + '\n', undef, pairs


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
    return '08_build/runs/tools/m4p942-%s-stage' % vid(nn)


def rid(nn):
    return 'm4p942-sparc-%s' % vid(nn)


def out(nn):
    return 'P942%s__locore.o' % vid(nn)


def cmdfile(nn):
    return '08_build/runs/tools/%s.cmd' % rid(nn)


def fp(nn):
    return ('08_build/artifacts/m4p942/%s-tools-pre.txt' % vid(nn), '08_build/artifacts/m4p942/%s-tools-post.txt' % vid(nn))


def kernel_line(run_cmd_lines, nn):
    k = [l for l in run_cmd_lines if l.startswith('RUN ') and l.endswith(' -o ' + KOUT)]
    assert len(k) == 1 and k[0].count(KSRC) == 1
    c = k[0].replace(KSRC, 'src/' + REL).replace(KOUT, 'stage/' + out(nn))
    assert W.dep_line(k[0]) in run_cmd_lines
    return c


def gates(ob, syms, undef):
    secs = [(s['segname'], s['sectname'], s['size'], s['align']) for s in ob['sections']]
    g = collections.OrderedDict()
    g['mh_object'] = ob['filetype'] == 1
    g['sparc_big_endian'] = ob['cputype'] == 14 and ob['endian'] in ('big', '>')
    g['sections_ok'] = len(secs) == 1 and secs[0][:3] == ('__TEXT', '__text', TEXT_SIZE) and secs[0][3] <= 2
    want = sorted([(n, 'SECT', '__text', True, a - A) for n, a in SYMS] + [(u, 'UNDF', None, True, 0) for u in undef])
    g['symbols_ok'] = sorted(syms) == want
    return g


def judge(global_ok, run_state, g, l1):
    if not global_ok or run_state == 'bad':
        return dict(status='invalid', supported=False)
    if run_state == 'compile failed':
        return dict(status='compile failed', supported=False)
    if not all(g.values()):
        return dict(status='not supported (gate)', supported=False)
    tf = [x for x in l1['functions'] if x['section'] == '__TEXT,__text']
    spans = sorted({a for n, a in SYMS})
    sup = (l1['verdict'] == 'OBJECT_MATCH' and l1['reasons'] == [] and len(tf) == len(spans) == 30 and [x['image_range'][0] for x in tf] == spans
           and all(x['verdict'] == 'MATCH' and not x['bytes'] and not x['refs_differ'] and not x['refs_unverified'] for x in tf))
    return dict(status='supported' if sup else 'not supported', supported=sup)


# ---- file parts ----
def original_words(O):
    d = O.img.read(A, TEXT_SIZE)
    return [struct.unpack('>I', d[k:k + 4])[0] for k in range(0, TEXT_SIZE, 4)]


def original_ok(O):
    starts = sorted({a for n, a in SYMS})
    return (all(O.single(n) == a for n, a in SYMS) and O.single('_index') == B and O.text['addr'] == A
            and all(O.extent(starts[j]) == starts[j + 1] - starts[j] for j in range(len(starts) - 1)) and O.extent(starts[-1]) == B - starts[-1])


def generated(O):
    return generate(original_words(O), ext_symbols(O))


def cmd_gen(outp):
    assert not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    assert original_ok(O)
    t, undef, pairs = generated(O)
    open(outp, 'w').write(t)
    print(outp, sha(outp), t.count('\n'), 'lines; undefined', len(undef), 'pairs (uses)', pairs)


def base_check():
    w = P.walk(BASE)
    m = json.load(open(BASE + '.manifest.json'))
    assert w == {e[0]: e[2] for e in m['files']} and m['plan'] == 941 and REL not in w, 'base stage'
    return w


def stage_check(nn):
    bw = base_check()
    m = json.load(open(stage(nn) + '.manifest.json'))
    w = P.walk(stage(nn))
    assert set(w) == set(bw) | {REL} and all(w[k] == bw[k] for k in bw)
    assert m == dict(plan=942, iteration=vid(nn), base=BASE, stage=stage(nn), added={REL: w[REL]}, source=m['source']) and sha(m['source'][0]) == w[REL] == m['source'][1]
    return w


def cmd_stage(nn, src):
    base_check()
    st = stage(nn)
    assert not os.path.exists(st) and src.startswith('scratch/p942/iter/%s/' % vid(nn)) and src.endswith('/locore.s'), (st, src)
    shutil.copytree(BASE, st, symlinks=False)
    d = os.path.join(st, REL)
    os.makedirs(os.path.dirname(d), exist_ok=True)
    shutil.copyfile(src, d)
    os.chmod(d, 0o644)
    json.dump(dict(plan=942, iteration=vid(nn), base=BASE, stage=st, added={REL: sha(d)}, source=[src, sha(src)]), open(st + '.manifest.json', 'w'), indent=1)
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
        f.write('# plan 942 (%s): the generated locore.s of %s, -M then compile with the kernel libc line of %s\n' % (vid(nn), stage(nn), BASE_RUN))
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
    gen, undef, pairs = generated(O)
    S['source'] = dict(sha256=hashlib.sha256(src.encode()).hexdigest(), lines=src.count('\n'), word_directives=len(re.findall(r'^\s*\.word\b', src, re.M)),
                       generated_equal=src == gen, undefined=sorted(undef), pair_uses=pairs)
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
        g = gates(ob, syms, undef)
        u['gates'] = g
        u['word_diffs'] = word_diffs(O, d, ob) if ob['sections'] and ob['sections'][0]['sectname'] == '__text' else None
        c = O.mod.compare(O.img, p, {'__TEXT,__text': A}, None, {'__TEXT,__text'})
        u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'],
                       functions=[dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                                       bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for x in c['functions']])
        u.update(judge(S['global_ok'], state, g, u['l1']))
    else:
        u.update(judge(S['global_ok'], state if state != 'ok' else 'bad', None, None))
    R['unit'] = u
    S[vid(nn)] = R
    S['status'], S['supported'] = u['status'], u['supported']
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', os.path.join(BASE_RUN, 'run.cmd'), FP_BASE] + list(fp(nn)) + [stage(nn) + '.manifest.json', os.path.join(stage(nn), REL),
                                                                                                   cmdfile(nn), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected')]
    if pub:
        files.append(os.path.join(rdir, 'output.manifest'))
    json.dump(dict(plan=942, decisions=['D255'], iteration=vid(nn), stage_base=BASE, stage=stage(nn), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_locore.py', 'm4_sparc_fronttail.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_vmkern.py',
                                                                  'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the assembly is a reconstruction generated from the original '
                          'bytes (D255), not recovered source; the initial image only (startup code rewrites trap-table entries at run time); the trap-table '
                          'alignment, file name and place, and the owners of the outside data are not fixed here',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], source={k: v for k, v in S['source'].items() if k != 'undefined'}, undefined=len(undef), run_state=state,
                          status=u['status'], stderr=u['stderr'][:800], gates=u.get('gates'), sections=u.get('sections'), relocations=u.get('relocations'),
                          l1=u.get('l1', {}).get('verdict'), word_diffs=(len(u['word_diffs']), u['word_diffs'][:12]) if u.get('word_diffs') is not None else None), indent=1))


def cmd_diff(nn):
    import macho_obj
    O = P.OrigImg('sparc')
    p = os.path.join('08_build/runs', rid(nn), 'out', out(nn))
    d = open(p, 'rb').read()
    ob = macho_obj.parse(d)
    t = ob['sections'][0]
    iw = original_words(O)
    for k in word_diffs(O, d, ob)[:40]:
        w = struct.unpack('>I', d[t['offset'] + k:t['offset'] + k + 4])[0]
        print('%08x obj %08x orig %08x %s' % (A + k, w, iw[k // 4], decode(iw[k // 4], A + k)[0] if not (DATA_WORDS[0] <= A + k < DATA_WORDS[1]) else 'data'))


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
