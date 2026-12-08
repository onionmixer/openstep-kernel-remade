#!/usr/bin/env python3
"""m4_sparc_cdm.py -- plan 995 (M4-SPARC-65, D332): byte probe of the sparc-354 fragment (plan 990.5): the console configuration
_cninit, _consconfig, _findcons, _set_keyclick, text [0xf00b1c0c, 0xf00b20d4) 1,224 B, data [0xf011d158, 0xf011d1d5) (strings and one
static halfword), and the SBus DMA channel _dmaidentify, _dmaattach, _dma_alloc, _dma_free, _dmaintr, text [0xf00b20d4, 0xf00b2388) 692 B,
data [0xf011d1d8, 0xf011d2a0) (_ndma_map, _dma_ops with two pointer words into the text, strings, one static byte).  Four units are added to a
copy of m3p994-stage and compiled with the plan 947 SPARC line of the x86 G1X machdep.c line with the source moved there (-M and compile per
unit), one run m4p995-sparc-pNN: src/bsd/dev/sparc/consdma.c (both; form C1), consconf.c (console; C2), dma.c (DMA; C2, C3) and
src/machdep/i386/consplus.c (the 07 SPARC cons.c bytes + the console part; C3, text from _cnopen).  The files are composed from one head and two
bodies (compose).  Each unit is judged with the plan 986 checks (m4_sparc_fbm.py's pure functions, the unit lent under its own name): sections
exactly __text and an ordinary __data; the text definitions are the unit's functions at their relative places, all external; the external
data symbols exactly the unit's; local data symbols recorded, none with an image name; the __data relocations exactly the unit's pointer words;
external undefined symbols only with names defined in the original image, COMMON only with original names; no external relocation designating
a local; every local relocation target inside its section; alignment of the pinned places; the __data length inside the unit's range with the
original's rest zero and the bytes outside the relocation fields equal to the original; L1 (__TEXT,__text and __DATA,__data at the unit's
original places) OBJECT_MATCH with every function MATCH; the -M and compile stderr empty.  A form is supported when all its units are.  The
COMMON sizes are recorded and checked against the original __common spacing (commons_ok; plan 995.4 claim 15, not a gate).  07 unchanged;
SPARC only; nothing is accepted here.  The file, structure, field, macro and static names are provisional; the original file division is not
decided by this probe.
  python3 10_tools/reconstruction/m4_sparc_cdm.py stage NN | cmd NN | collect-ok NN COLLECT_OUTPUT | compare NN RECORD.json
"""
import sys, os, json, hashlib, collections, re, shutil, bisect

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
import m4_sparc_mdc as MDC
import m4_sparc_fbm as FBM
from m5_sparc_vmkern import obj_symbols

BASE = '08_build/runs/tools/m3p994-stage'
BASE_SHA = 'beb1a83983888ab2b8bab8e29b32ef144fd09f32a665c7fe7af36e6ce5b856a1'   # = the plan 994 record's pin (asserted in base_sha)
G1X_SHA = FBM.G1X_SHA
FP_BASE = '08_build/artifacts/m3p994/tools-post.txt'
REC994 = ('09_validation/reconstruction/m4-sparc-kdp-adopt-20261207.json', '559d3c9a')
MAX_ITER = 12                                       # plan 995.2
X86_SRC = FBM.X86_SRC
X86_OUT = FBM.X86_OUT
CONS07 = ('07_kernel/v183.34/sparc/src/machdep/i386/cons.c', '040a57cb98e2c2e37311603e9c1072a0a900277d2d66e77bab7c485ce18c62ca')


def _seq(a0, pairs):
    out, a = [], a0
    for n, s in pairs:
        out.append((n, a, s))
        a += s
    return out


F_K = _seq(0xf00b1870, [('_cnopen', 428), ('_cnread', 80), ('_cnwrite', 80), ('_cnioctl', 208), ('_cnselect', 80), ('_cngetc', 20),
                        ('_cnputc', 28)])                       # the accepted cons.c (plan 950), only for the C3 unit
F_C = _seq(0xf00b1c0c, [('_cninit', 132), ('_consconfig', 692), ('_findcons', 260), ('_set_keyclick', 140)])
F_D = _seq(0xf00b20d4, [('_dmaidentify', 60), ('_dmaattach', 336), ('_dma_alloc', 176), ('_dma_free', 108), ('_dmaintr', 12)])
FUNCS = F_C + F_D
TK, T0, TM, T1 = 0xf00b1870, 0xf00b1c0c, 0xf00b20d4, 0xf00b2388
D0, DM, D1 = 0xf011d158, 0xf011d1d8, 0xf011d2a0
RIGHT = '_mmread'                                   # at T1
DLEFT = ('_nchrdev', 0xf011d154)                    # 4 bytes, ends at D0
DRIGHT = '_av_opstab'                               # at D1
DATA_SYMS = [('_ndma_map', 0xf011d1d8), ('_dma_ops', 0xf011d1dc)]
STRINGS = [(0xf011d158, b'zs\0'), (0xf011d160, b'zs\0'), (0xf011d168, b'no keyboard found\0'), (0xf011d180, b'options\0'),
           (0xf011d188, b'zs\0'), (0xf011d190, b'keyboard\0'), (0xf011d1a0, b'flags\0'), (0xf011d1a8, b'keyboard-click?\0'),
           (0xf011d1b8, b'No "%s" property\n\0'), (0xf011d1d0, b'true\0'), (0xf011d210, b'dma\0'),
           (0xf011d218, b'dma%d: No space for dma_map structure\n\0'), (0xf011d240, b'dma%d: bad unit number\n\0'),
           (0xf011d258, b'dma%d: bad register specification\n\0'), (0xf011d280, b'dma%d: unable to map registers\n\0')]
STATICS = [(0xf011d17a, b'\xff\xff'), (0xf011d214, b'\0')]   # the findcons halfword (-1) and the dmaattach unit byte (0)
WORDS = [(0xf011d1d8, 0), (0xf011d1dc, 1)]           # _ndma_map = 0, _dma_ops revision 1
TEXT_PTRS = {0xf011d1e0: '_dmaidentify', 0xf011d1e4: '_dmaattach'}
COMMON_NAMES = ['_cons', '_cons_tp', '_zs_tty', '_mousedev', '_fbdev', '_rconsdev', '_consdev', '_top_devinfo', '_options_devinfo',
                '_keyclick', '_dma_map']
MARK = '/* end of the shared head */\n'


def expect_data(single):
    """the original [D0, D1) built from STRINGS, STATICS, WORDS and TEXT_PTRS (single(name) = its image address), zero elsewhere."""
    b = bytearray(D1 - D0)
    parts = [(a, s) for a, s in STRINGS + STATICS] + [(a, v.to_bytes(4, 'big')) for a, v in WORDS] + \
        [(a, single(n).to_bytes(4, 'big')) for a, n in TEXT_PTRS.items()]
    used = set()
    for a, s in parts:
        assert D0 <= a and a + len(s) <= D1
        r = set(range(a - D0, a - D0 + len(s)))
        assert not (r & used), hex(a)
        used |= r
        b[a - D0:a - D0 + len(s)] = s
    return bytes(b)


def _unit(key, rel, funcs, data, dmin, dmax, defs):
    """defs: [(name, image address)] of the external data symbols inside [data, data + dmax) (plan 986 form, this module's TEXT_PTRS)."""
    return dict(key=key, rel=rel, funcs=funcs, data=data, dmin=dmin, dmax=dmax,
                data_defs=[(n, 'SECT', '__data', True, a - data) for n, a in defs],
                ptrs=sorted(a - data for a in TEXT_PTRS if data <= a < data + dmax),
                ptr_text={a - data: n for a, n in TEXT_PTRS.items() if data <= a < data + dmax})


U = collections.OrderedDict([
    ('cdall', _unit('A', 'src/bsd/dev/sparc/consdma.c', F_C + F_D, D0, 328, 328, DATA_SYMS)),
    ('ccf', _unit('C', 'src/bsd/dev/sparc/consconf.c', F_C, D0, 125, 128, [])),
    ('dma', _unit('D', 'src/bsd/dev/sparc/dma.c', F_D, DM, 200, 200, DATA_SYMS)),
    ('cplus', _unit('P', 'src/machdep/i386/consplus.c', F_K + F_C, D0, 125, 128, [])),
])
FORMS = collections.OrderedDict([('C1', ['cdall']), ('C2', ['ccf', 'dma']), ('C3', ['cplus', 'dma'])])

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def vid(nn):
    assert re.match(r'^[0-9]{2}$', nn) and 1 <= int(nn) <= MAX_ITER, nn
    return 'p' + nn


stage = lambda nn: '08_build/runs/tools/m4p995-%s-stage' % vid(nn)
rid = lambda nn: 'm4p995-sparc-%s' % vid(nn)
cand = lambda nn, u: 'scratch/p995/iter/%s/%s' % (vid(nn), os.path.basename(U[u]['rel']))
out = lambda nn, u: 'P995%s__%s__%s.o' % (vid(nn), U[u]['key'], u)
collect_path = lambda nn: 'scratch/p995/collect-%s.out' % vid(nn)
fp = lambda nn: ('08_build/artifacts/m4p995/%s-tools-pre.txt' % vid(nn), '08_build/artifacts/m4p995/%s-tools-post.txt' % vid(nn))


class _FbmView:
    """FBM's pure judgement functions read FBM.U[u]; the unit u is lent to them under its own name for the call only."""
    def __init__(self, u):
        self.u = u

    def __enter__(self):
        assert self.u in U and self.u not in FBM.U
        FBM.U[self.u] = U[self.u]
        return FBM

    def __exit__(self, *a):
        del FBM.U[self.u]


# ---- pure parts (tested by test_m4_sparc_lem.py) ----
def commands_from(g1x_text, nn):
    """[dep, compile] per unit, [EXPECT] per unit: the SPARC line of the x86 G1X machdep.c line, source moved (the plan 986 loop)."""
    G = [l for l in g1x_text.split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    m = [l for l in G if (' -c %s ' % X86_SRC) in l]
    assert len(m) == 1 and m[0].endswith(' -o ' + X86_OUT), m
    a = m[0].split()
    runs, exps = [], []
    for u in U:
        xl = MDC.sparc_x_line(m[0], out(nn, u))
        b = xl.split()
        assert len(a) == len(b) and [i for i in range(len(a)) if a[i] != b[i]] == [3, 35, len(a) - 1]
        w = list(b)
        w[w.index('-c') + 1] = 'src/' + U[u]['rel']
        comp = ' '.join(w)
        assert [i for i in range(len(a)) if a[i] != w[i]] == [3, 35, a.index('-c') + 1, len(a) - 1]
        dep = W.dep_line(comp)
        assert dep.split()[-2:] == ['-M', 'src/' + U[u]['rel']]
        runs += [dep, comp]
        exps.append('EXPECT ' + out(nn, u))
    return runs, exps


def outputs_map(exps):
    return {2 * j + 1: e.split()[1] for j, e in enumerate(exps)}


def gates(u, ob, syms, defined_names, image_names, targets):
    with _FbmView(u) as F:
        return F.gates(ob, syms, u, defined_names, image_names, targets)


def data_check(u, db, relocs, orig, l1_data):
    with _FbmView(u) as F:
        return F.data_check(u, db, relocs, orig, l1_data)


def judge(u, run_ok, dep_ok, compiled, g, l1, placements, functions, global_ok, data_ok, stderr_empty):
    with _FbmView(u) as F:
        return F.judge(u, run_ok, dep_ok, compiled, g, l1, placements, functions, global_ok, data_ok, stderr_empty)


def want_places(u):
    with _FbmView(u) as F:
        return F.want_places(u)


def forms_of(statuses):
    """{form: supported} from {unit: status}: a form is supported when all its units are."""
    return collections.OrderedDict((f, all(statuses.get(u) == 'supported' for u in us)) for f, us in FORMS.items())


def compose(texts, cons07):
    """plan 995.2 (995.4 claim 13): texts {unit: file text}; the head = consconf.c up to and with MARK; the bodies C, D = the rest of consconf.c
    and dma.c; consdma.c must be head + C + D, consplus.c the 07 SPARC cons.c text (cons07) + a newline + head + C; MARK once in every file."""
    assert all(texts[u].count(MARK) == 1 for u in U)
    head = texts['ccf'][:texts['ccf'].index(MARK) + len(MARK)]
    assert texts['dma'].startswith(head) and texts['cdall'].startswith(head)
    c, d = texts['ccf'][len(head):], texts['dma'][len(head):]
    return texts['cdall'] == head + c + d and texts['cplus'] == cons07 + '\n' + head + c

# ---- file parts ----
def commands(nn):
    assert sha(W.G1X_CMD) == G1X_SHA
    return commands_from(open(W.G1X_CMD).read(), nn)


def base_sha():
    r = json.load(open(REC994[0]))
    assert sha(REC994[0]).startswith(REC994[1])
    assert r['inputs'][BASE + '.manifest.json'] == BASE_SHA
    return BASE_SHA


def base_check():
    m = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json') == base_sha() and m['plan'] == 994
    w = P.walk(BASE)
    assert w == {e[0]: e[2] for e in m['files']} and not any(U[u]['rel'] in w for u in U)
    return w


def added_of(nn):
    return {U[u]['rel']: sha(cand(nn, u)) for u in U}


def stage_check(nn):
    bw = base_check()
    m = json.load(open(stage(nn) + '.manifest.json'))
    w = P.walk(stage(nn))
    added = added_of(nn)
    assert set(w) == set(bw) | set(added) and len(set(w)) == len(bw) + len(U) and all(w[k] == bw[k] for k in bw)
    assert all(w[k] == v for k, v in added.items())
    assert m == dict(plan=995, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=stage(nn), added=added,
                     sources={U[u]['rel']: cand(nn, u) for u in U})
    return w


def cons07_text():
    """the 07 SPARC cons.c (plan 950), pinned."""
    assert sha(CONS07[0]) == CONS07[1]
    return open(CONS07[0]).read()


def cand_texts_ok(nn):
    """the four candidate files are composed from one head, two bodies and the pinned 07 cons.c (compose; plan 995.2)."""
    return compose({u: open(cand(nn, u)).read() for u in U}, cons07_text())


def cmd_stage(nn):
    base_check()
    assert cand_texts_ok(nn)
    st = stage(nn)
    assert not os.path.exists(st) and all(os.path.isfile(cand(nn, u)) for u in U), st
    shutil.copytree(BASE, st, symlinks=False)
    for u in U:
        d = os.path.join(st, U[u]['rel'])
        assert not os.path.exists(d)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(cand(nn, u), d)
        os.chmod(d, 0o644)
    json.dump(dict(plan=995, iteration=vid(nn), base=BASE, base_manifest_sha256=BASE_SHA, stage=st, added=added_of(nn),
                   sources={U[u]['rel']: cand(nn, u) for u in U}), open(st + '.manifest.json', 'w'), indent=1)
    w = stage_check(nn)
    print('stage', st, len(w), 'added', len(U))


def cmd_cmd(nn):
    stage_check(nn)
    assert cand_texts_ok(nn)
    runs, exps = commands(nn)
    p = os.path.join('08_build/runs/tools', rid(nn) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 995 (%s): the sparc-354 byte-probe candidates (consdma.c, consconf.c, dma.c, consplus.c) compiled for SPARC '
                '(the x86 G1X machdep.c line, source moved), from %s\n' % (vid(nn), stage(nn)))
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_collect_ok(nn, path):
    runs, exps = commands(nn)
    rdir = os.path.join('08_build/runs', rid(nn))
    status = [l.split() for l in open(os.path.join(rdir, 'stage', '_log', 'status')).read().splitlines()]
    assert V.status_ok(status, len(runs))
    failed = {i: int(status[i][1]) for i in range(len(status)) if status[i][1] != '0'}
    ok = MDC.collect_ok(open(path).read(), failed, outputs_map(exps))
    print('collect-ok', ok, 'failed', failed)
    sys.exit(0 if ok else 1)


def run_info(nn, runs, exps):
    rdir = os.path.join('08_build/runs', rid(nn))
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [rid(nn), str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['src_is_stage'] = {l.split(' ')[2][4:]: (l.split(' ')[0], int(l.split(' ')[1])) for l in exp.split('\n') if l and l.split(' ')[2].startswith('src/')} == \
        {k: (h, os.path.getsize(os.path.join(stage(nn), k))) for k, h in P.walk(stage(nn)).items()}
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(V.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == stage(nn)
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(os.path.join('08_build/runs/tools', rid(nn) + '.cmd')).read().split('\n')[1:-1] == runs + exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    base = os.path.join(rdir, 'out' if pub else 'stage')
    status = [l.split() for l in open(os.path.join(base, '_log', 'status')).read().splitlines()]
    chk['status_lines'] = V.status_ok(status, len(runs))
    failed = {i: int(status[i][1]) for i in range(len(status)) if status[i][1] != '0'} if chk['status_lines'] else {}
    if pub:
        man = {}
        for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
            if l.strip():
                h, sz, rel = l.split(' ')
                assert rel not in man
                man[rel] = (h, int(sz))
        outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
        chk['output_manifest'] = (not failed and sorted(x[len('stage/'):] for x in man) == [x for x in outset if x != 'run.json']
                                  and all((sha(os.path.join(rdir, 'out', x[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', x[len('stage/'):]))) == man[x] for x in man))
    else:
        files = {os.path.relpath(os.path.join(dp_, f), rdir): (sha(os.path.join(dp_, f)), os.path.getsize(os.path.join(dp_, f)))
                 for dp_, ds, fs in os.walk(os.path.join(rdir, 'stage')) for f in fs}
        chk['stage_manifest'] = V.manifest_ok(open(os.path.join(rdir, 'output.manifest')).read().split('\n'), files)
        chk['failure_shape'] = bool(failed) and os.path.exists(collect_path(nn)) and MDC.collect_ok(open(collect_path(nn)).read(), failed,
                                                                                                   outputs_map(exps))
    return rdir, pub, base, status, chk, failed


def common_gaps(O, names):
    """{name: [spacing, section]} for names that are one external section symbol of the original: spacing = the next section-symbol address
    (or the section end) - its address, an upper bound of the allocation; section = its original section (a COMMON of a shared header may be
    an initialized __data definition there, D136; plan 995.5 p01).  Other names are left out."""
    syms = [y for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT']
    ss = sorted({y['value'] for y in syms})
    g = {}
    for n in names:
        v = [y['value'] for y in syms if y['name'] == n and y['ext']]
        if len(v) != 1:
            continue
        s = [x for x in O.img.o['sections'] if x['addr'] <= v[0] < x['addr'] + x['size']][0]
        nx = [a for a in ss[bisect.bisect_right(ss, v[0]):] if a < s['addr'] + s['size']]
        g[n] = [(nx[0] if nx else s['addr'] + s['size']) - v[0], s['sectname']]
    return g


def commons_check(commons, gaps):
    """plan 995.4 claim 15: every COMMON of the object (name, size) has an original place with 0 < size <= its spacing."""
    return all(n in gaps and 0 < sz <= gaps[n][0] for n, sz in commons)


def original_ok(O):
    """the original (plan 995.1, as amended in 995.4): the 7 + 9 functions at their addresses, contiguous from TK to T1; exactly the 9 external
    names as section symbols inside [T0, T1) and the 7 cons.c names inside [TK, T0); _mmread at T1; the data interval: exactly the two external
    DATA_SYMS as section symbols inside [D0, D1), _nchrdev 4 bytes before D0 and nothing between, _av_opstab at D1; the bytes of [D0, D1)
    exactly expect_data (strings, statics, words, pointer words, zero elsewhere); the aligned words pointing into any image section exactly
    TEXT_PTRS."""
    syms = [y for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT']
    f = F_K + FUNCS
    ok = MDC.contiguous(f) and f[0][1] == TK and F_C[0][1] == T0 and F_D[0][1] == TM and f[-1][1] + f[-1][2] == T1 and len(f) == 16
    ok = ok and all(O.single(n) == a for n, a, s in f)
    ok = ok and sorted(y['name'] for y in syms if T0 <= y['value'] < T1) == sorted(n for n, a, s in FUNCS)
    ok = ok and sorted(y['name'] for y in syms if TK <= y['value'] < T0) == sorted(n for n, a, s in F_K)
    ok = ok and all(y['ext'] for y in syms if TK <= y['value'] < T1) and O.single(RIGHT) == T1
    ok = ok and sorted((y['name'], y['value'], y['ext']) for y in syms if D0 <= y['value'] < D1) == sorted((n, a, True) for n, a in DATA_SYMS)
    ok = ok and all(O.single(n) == a for n, a in DATA_SYMS) and O.single(DRIGHT) == D1
    ok = ok and O.single(DLEFT[0]) == DLEFT[1] and DLEFT[1] + 4 == D0 and not any(DLEFT[1] < y['value'] < D0 for y in syms)
    d = O.img.read(D0, D1 - D0)
    ok = ok and d == expect_data(O.single)
    secs = O.img.o['sections']
    words = {D0 + k: int.from_bytes(d[k:k + 4], 'big') for k in range(0, D1 - D0, 4)}
    ptr = {a: v for a, v in words.items() if any(s['addr'] <= v < s['addr'] + s['size'] for s in secs)}
    ok = ok and sorted(ptr) == sorted(TEXT_PTRS) and all(O.single(TEXT_PTRS[a]) == v for a, v in ptr.items())
    return bool(ok)

def compare_unit(nn, u, j, O, base, status, run_ok, global_ok, defined_names, image_names):
    import macho_obj
    unit = U[u]
    s = collections.OrderedDict(source=cand(nn, u), source_sha256=sha(cand(nn, u)))
    p = os.path.join(base, out(nn, u))
    dep_ok = run_ok and status[2 * j][1] == '0'
    compiled = run_ok and status[2 * j + 1][1] == '0' and os.path.isfile(p)
    de = open(os.path.join(base, '_log', '%02d.err' % (2 * j)), 'rb').read()
    ce = open(os.path.join(base, '_log', '%02d.err' % (2 * j + 1)), 'rb').read()
    s['dep_stderr'] = de.decode('latin1')[:3000]
    s['stderr'] = ce.decode('latin1')[:6000]
    s['stderr_empty'] = de == b'' and ce == b''
    if not compiled:
        s.update(judge(u, run_ok, dep_ok, False, None, None, None, None, global_ok, False, s['stderr_empty']))
        return s
    d = open(p, 'rb').read()
    ob = macho_obj.parse(d)
    s['object'] = [p, sha(p)]
    s['sections'] = [[x['segname'], x['sectname'], x['size'], x.get('nreloc')] for x in ob['sections']]
    syms = obj_symbols(ob)
    s['symbols'] = sorted(syms)
    tg = FBM.reloc_targets(ob, d)
    s['targets_outside'] = [list(t) for t in tg if not t[5]][:20]
    g = gates(u, ob, syms, defined_names, image_names, tg)
    s['gates'] = g
    s['commons_sizes'] = sorted([x[0], x[4]] for x in syms if x[1] == 'COMMON')
    s['commons_gaps'] = common_gaps(O, [x[0] for x in s['commons_sizes']])
    s['commons_ok'] = commons_check([tuple(x) for x in s['commons_sizes']], s['commons_gaps'])
    places = {k: int(v, 16) for k, v in want_places(u).items()}
    sname = {x['index']: '%s,%s' % (x['segname'], x['sectname']) for x in ob['sections']}
    c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})          # as plan 958: only the text counts as given by symbol
    s['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    s['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    s['sections_l1'] = c.get('sections')
    s['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                           bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']),
                           unverified_why=f['refs_unverified'][:8], diff_offsets=f['diff_offsets'][:24], ref_diff_offsets=f['ref_diff_offsets'][:24],
                           data_sections={sname[k]: v for k, v in sorted(f['data_sections'].items())}) for f in c['functions']]
    ds = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__data')]
    l1d = (c.get('sections') or {}).get('__DATA,__data')
    s['data'] = data_check(u, d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None, ds[0]['relocs'] if len(ds) == 1 else [],
                           O.img.read(unit['data'], unit['dmax']), l1d)
    s.update(judge(u, run_ok, dep_ok, True, g, s['l1'], s['placements'], s['functions'], global_ok, s['data']['ok'], s['stderr_empty']))
    return s


def cmd_compare(nn, outp):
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
    S['previous_ok'] = sha(REC994[0]).startswith(REC994[1])
    S['texts_ok'] = cand_texts_ok(nn)
    gk = ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok', 'texts_ok')
    S['global_ok'] = all(S[k] for k in gk)
    defined_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] in ('SECT', 'ABS')}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    runs, exps = commands(nn)
    rdir, pub, base, status, chk, failed = run_info(nn, runs, exps)
    run_ok = all(chk.values())
    S['run'] = dict(status_lines=status, failed=failed, run_checks=chk, run_ok=run_ok)
    S['common_gaps'] = common_gaps(O, COMMON_NAMES)
    S['units'] = collections.OrderedDict((u, compare_unit(nn, u, j, O, base, status, run_ok, S['global_ok'], defined_names, image_names))
                                         for j, u in enumerate(U))
    S['commons_ok'] = {k: v.get('commons_ok') for k, v in S['units'].items()}
    S['status'] = {k: v['status'] for k, v in S['units'].items()}
    S['forms'] = forms_of(S['status'])
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', stage(nn) + '.manifest.json', FP_BASE, REC994[0], W.G1X_CMD, CONS07[0]] + [cand(nn, u) for u in U] + list(fp(nn)) + \
        [os.path.join('08_build/runs/tools', rid(nn) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')] + \
        ([collect_path(nn)] if os.path.exists(collect_path(nn)) else [])
    json.dump(dict(plan=995, decision=['D332'], iteration=vid(nn), stage=stage(nn), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_cdm.py', 'm4_sparc_fbm.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py',
                                                                  'm3_sparc_wide.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                  'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the candidates are written from the original '
                          'bytes; the fragment (plan 990.5) is a ledger clue, not a proof of the original files; the file names and places, the structure, '
                          'field, macro and static names are provisional; the file division (C1, C2, C3) is not decided; a supported probe is not an '
                          'acceptance',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_checks=[S[k] for k in gk], run_ok=run_ok, failed=failed, status=S['status'], forms=S['forms'],
                          commons_ok=S['commons_ok']), indent=1))
    for u, v in S['units'].items():
        print(json.dumps(dict(unit=u, status=v['status'], matched=v.get('matched'), sections=v.get('sections'), l1=v.get('l1'), data=v.get('data'),
                              stderr_empty=v['stderr_empty'], targets_outside=v.get('targets_outside'),
                              gates={a: b for a, b in (v.get('gates') or {}).items()},
                              functions=[(f['names'], f['verdict'], f['bytes'], f['refs_differ'], f['refs_unverified'], f['diff_offsets'],
                                          f['ref_diff_offsets'], f['unverified_why']) for f in v.get('functions', []) if f['verdict'] != 'MATCH'],
                              stderr=v['stderr'][:1500])))


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'stage':
        cmd_stage(a[1])
    elif len(a) == 2 and a[0] == 'cmd':
        cmd_cmd(a[1])
    elif len(a) == 3 and a[0] == 'collect-ok':
        cmd_collect_ok(a[1], a[2])
    elif len(a) == 3 and a[0] == 'compare':
        cmd_compare(a[1], a[2])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
