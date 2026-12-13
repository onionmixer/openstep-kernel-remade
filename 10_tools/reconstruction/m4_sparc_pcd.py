#!/usr/bin/env python3
"""m4_sparc_pcd.py -- plan 1008 (M4-SPARC-78, D346): RTL dump diagnosis of _set_thread_state in the plan 1007 pcb probe (07 unchanged,
compile only).  Step 1: run m4p1008-d01 compiles the plan 1007 p03 pcb.c (stage m4p1007-p03-stage, unchanged) once more with the GCC RTL
dump flags of plan 951 inside RUNIN stage/d01; the object must equal the p03 object in sections, relocations and non-debug symbols (the
stabs are compared apart, in order, with values) before the dumps are read.  Step 2: variant runs m4p1008-v01/v02 compile the variants
scratch/p1008/iter/vNN/pcb.c (the p03 text with only _set_thread_state changed and one marker line), staged as new files
src/m4probe1008/vNN/pcb.c beside an unchanged copy of m4p1007-p03-stage, one RUNIN stage/vNN line each (with the dumps); each object is
judged with the plan 1007 gates, data check, L1 and judge (m4_sparc_pcbm, unchanged, unit 'pcb'); a supported variant is only a text
candidate (probe path, not the unit path).  Earlier tools (m4_sparc_ckd, m4_sparc_pcbm) are imported, not changed.
  python3 10_tools/reconstruction/m4_sparc_pcd.py cmd d01 | equiv d01 | dumps d01 OUT | stage RUN | cmd RUN | compare RUN OUT.json
  | record OUT.json DUMPS_OUT [CMP_V01-1.json [CMP_V02-1.json]]
"""
import sys, os, json, hashlib, collections, difflib, re, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

P03_STAGE = '08_build/runs/tools/m4p1007-p03-stage'
P03_STAGE_SHA = 'a1d1a11b'
P03_CMD = '08_build/runs/tools/m4p1007-sparc-p03.cmd'
P03_CMD_SHA = 'fd933566'
P03_OBJ = '08_build/runs/m4p1007-sparc-p03/out/P1007p03__B__pcb.o'
P03_OBJ_SHA = '3ba052af'
P03_SRC = 'scratch/p1007/iter/p03/pcb.c'
P03_SRC_SHA = '2939be1f'
REL = 'src/machdep/sparc/pcb.c'
P03_OUT = 'stage/P1007p03__B__pcb.o'
FUNC = 'set_thread_state'
RID = lambda d: 'm4p1008-' + d
FP_REF = '08_build/artifacts/m3p1005/tools-post.txt'
FP = lambda r: ('08_build/artifacts/m4p1008/%s-tools-pre.txt' % r, '08_build/artifacts/m4p1008/%s-tools-post.txt' % r)
VSRC = lambda v: 'scratch/p1008/iter/%s/pcb.c' % v
VREL = lambda v: 'src/m4probe1008/%s/pcb.c' % v
VSTAGE = lambda r: '08_build/runs/tools/m4p1008-%s-stage' % r
BATCH_FILE = lambda r: 'scratch/p1008/batch-%s.txt' % r
MARK = lambda v: '/* plan 1008 %s */' % v
LIMIT = 12                      # changed diff lines (added + removed, the marker included), v01 and v02 (plan 1008.2 4)
RUNS = ('v01', 'v02')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def ckd():
    import m4_sparc_ckd
    return m4_sparc_ckd


# ---- pure parts (tested by test_m4_sparc_pcd.py) ----
def dump_line(comp, d, src_rel, dflags):
    """the p03 compile RUN line -> 'RUNIN stage/<d> ...': '@R/' before the -imacros file, the -I directories and the -c source (src_rel, a path
    under the run's src/src), the dump flags before -g, output @R/stage/<d>/pcb.o; every other word unchanged (plan 951 dump_line, p03 values)."""
    w = comp.split()
    assert w[0] == 'RUN' and w[1] == '/bin/cc' and w.count('-c') == 1 and w.count('-o') == 1 and w.count('-imacros') == 1 and w.count('-g') == 1
    assert w[w.index('-c') + 1] == 'src/' + REL and w[w.index('-o') + 1] == P03_OUT and w[-2:] == ['-o', P03_OUT] and len(w) == 41
    assert not any(x.startswith('-d') for x in w) and src_rel.startswith('src/') and '..' not in src_rel.split('/')
    out, changed = ['RUNIN', 'stage/' + d], collections.Counter()
    for i, x in enumerate(w[1:], 1):
        prev = w[i - 1]
        if prev == '-imacros':
            assert x.startswith('src/'); x = '@R/' + x; changed['imacros'] += 1
        elif prev == '-c':
            x = '@R/src/' + src_rel; changed['c'] += 1
        elif prev == '-o':
            x = '@R/stage/%s/pcb.o' % d; changed['o'] += 1
        elif x.startswith('-Isrc/'):
            x = '-I@R/' + x[2:]; changed['I'] += 1
        elif x == '-g':
            out += list(dflags)
        else:
            assert not x.startswith(('src/', '-Isrc', 'stage/', '@')), x
        out.append(x)
    assert changed == {'imacros': 1, 'c': 1, 'o': 1, 'I': 11}, changed
    assert len(out) == len(w) + 1 + len(dflags) and sum(1 for x in out if '@R' in x) == 14 and all(x.count('@R') <= 1 for x in out)
    return ' '.join(out)


def func_slice(text, name):
    """an RTL dump -> (the lines of function `name`: from its ';; Function' header to the next header, cut before the next function's
    reorg statistics; the reorg statistics lines standing right before the header (they belong to this function, plan 1008.4))."""
    L = text.split('\n')
    hs = [i for i, l in enumerate(L) if l.startswith(';; Function ')]
    me = [i for i in hs if L[i] == ';; Function ' + name]
    assert len(me) == 1, (name, len(me))
    a = me[0]
    nxt = [i for i in hs if i > a]
    b = nxt[0] if nxt else len(L)
    body = L[a:b]
    cut = [j for j, l in enumerate(body) if l.startswith(';; Reorg pass')]
    if cut:
        body = body[:cut[0]]
    prev = max([i for i in hs if i < a], default=-1)
    k = a - 1
    stats = []
    while k > prev and (L[k].startswith(';;') or not L[k].strip()):
        k -= 1
    stats = [l for l in L[k + 1:a] if l.startswith(';; ') and l.strip() != ';;' and not l.startswith(';; Function')]
    return body, stats


KINDS = ('insn', 'jump_insn', 'call_insn')


def _kind(head):
    return head.split('/')[0]


def records(lines):
    """the top-level records of a function slice: [(uid, kind, text, children)], children = [(uid, kind, text)] for a sequence (the branch or
    call and its delay-slot insns, with their notes), else []."""
    recs, cur = [], None
    for line in lines:
        if line.startswith('(') and not line.startswith('(nil'):
            if cur:
                recs.append(cur)
            cur = [line]
        elif cur is not None and line.strip() and not line.startswith(';'):
            cur.append(line)
        elif not line.strip() and cur is not None:
            recs.append(cur); cur = None
    if cur:
        recs.append(cur)
    out = []
    for r in recs:
        head = r[0][1:].split()
        uid = int(head[1]) if len(head) > 1 and head[1].isdigit() else None
        kind = _kind(head[0])
        text = ' '.join(x.strip() for x in r)
        kids = []
        if kind == 'insn' and 'sequence[' in r[0]:
            cur2, ci = None, None                  # ci: the indentation of the children's header lines; a shallower line closes the sequence
            for x in r[1:]:
                s = x.strip()
                ind = len(x) - len(x.lstrip(' '))
                h = s[1:].split() if s.startswith('(') else []
                head_ok = bool(h) and _kind(h[0]) in KINDS and len(h) > 1 and h[1].isdigit()
                if head_ok and (ci is None or ind == ci):
                    ci = ind
                    if cur2:
                        kids.append(cur2)
                    cur2 = [int(h[1]), h[0], [s]]
                elif cur2 is not None and ind > ci:
                    cur2[2].append(s)
                elif cur2 is not None:
                    kids.append(cur2)
                    cur2 = None
            if cur2:
                kids.append(cur2)
            kids = [(u, k, ' '.join(t)) for u, k, t in kids]
        out.append((uid, kind, text, kids))
    return out


def body_of(text):
    """the pattern part of a one-line insn record: from the fourth word on (after kind, uid, prev, next)."""
    w = text.split(' ', 4)
    return w[4] if len(w) > 4 else text


def variant_ok(base, text, v, limit=LIMIT):
    """a variant = the p03 text with only the lines of _set_thread_state changed (from its return-type line to its closing brace), the
    marker exactly once on its own line right before that return-type line, every other byte equal, at most `limit` changed diff lines."""
    B = base.split('\n')
    s = [i for i, l in enumerate(B) if l.startswith(FUNC + '(')]
    assert len(s) == 1 and B[s[0] - 1] == 'kern_return_t'
    a = s[0] - 1
    e = [i for i in range(s[0], len(B)) if B[i] == '}'][0]
    T = text.split('\n')
    if text.count(MARK(v)) != 1 or text.count('/* plan 1008 ') != 1 or text == base:
        return False
    if T[:a] != B[:a] or len(T) < a + 1 or T[a] != MARK(v):
        return False
    post = B[e + 1:]
    if len(post) == 0 or T[len(T) - len(post):] != post:
        return False
    mid = T[a + 1:len(T) - len(post)]
    if not mid or mid[0] != 'kern_return_t' or not mid[1].startswith(FUNC + '(') or mid[-1] != '}' or mid.count('}') != 1:
        return False
    d = [l for l in difflib.unified_diff(B[a:e + 1], mid, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
    return 0 < len(d) and len(d) + 1 <= limit


# ---- file parts ----
def p03_check():
    import m5_sparc_probe as P
    import m4_sparc_pcbm as M
    assert sha(P03_STAGE + '.manifest.json').startswith(P03_STAGE_SHA) and sha(P03_CMD).startswith(P03_CMD_SHA)
    assert sha(P03_OBJ).startswith(P03_OBJ_SHA) and sha(P03_SRC).startswith(P03_SRC_SHA)
    assert sha(P03_SRC) == sha(os.path.join(P03_STAGE, REL))
    w = M.stage_check('03')
    assert w == P.walk(P03_STAGE) and len(w) == 931
    return w


def p03_compile_line():
    L = open(P03_CMD).read().split('\n')
    R = [l for l in L if l.startswith('RUN ')]
    assert len(R) == 2 and L[2] == R[1] and R[1].endswith(' -o ' + P03_OUT) and ' -M ' in R[0]
    return R[1]


def check_parse(cmdtext):
    """kr_run.parse_cmdfile on the command text (written to a scratch file), so that the run is accepted before it is prepared."""
    import kr_run
    p = 'scratch/p1008/_parse_check.cmd'
    with open(p, 'w') as f:
        f.write(cmdtext)
    try:
        r = kr_run.parse_cmdfile(p)
    finally:
        os.remove(p)
    return r


def cmd_cmd_d01():
    p03_check()
    line = dump_line(p03_compile_line(), 'd01', REL, ckd().DFLAGS)
    p = os.path.join('08_build/runs/tools', RID('d01') + '.cmd')
    assert not os.path.exists(p), p
    text = ('# plan 1008 (D346): diagnosis (not 07): the plan 1007 p03 pcb.c compiled once more with RTL dump flags in stage/d01, from %s\n' % P03_STAGE
            + line + '\nEXPECT d01/pcb.o\n')
    check_parse(text)
    with open(p, 'w') as f:
        f.write(text)
    print(p, 1, 1)


def stabs_ordered(ob):
    return [(y['name'], y['type'], y['sect'], y['desc'], y['value']) for y in ob['symbols'] if y['stab']]


def equiv_data(d='d01'):
    import macho_obj
    p03_check()
    rdir = os.path.join('08_build/runs', RID(d))
    o = os.path.join(rdir, 'out', d, 'pcb.o')
    a, b = open(o, 'rb').read(), open(P03_OBJ, 'rb').read()
    oa, ob_ = macho_obj.parse(a), macho_obj.parse(b)
    va = ckd().obj_view(oa, a)[0]
    vb = ckd().obj_view(ob_, b)[0]
    sa, sb = stabs_ordered(oa), stabs_ordered(ob_)
    sdiff = [[i, list(x), list(y)] for i, (x, y) in enumerate(zip(sa, sb)) if x != y]
    log = os.path.join(rdir, 'out', '_log')
    files = sorted(os.path.relpath(os.path.join(x, f), os.path.join(rdir, 'out')) for x, _, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
    want = sorted(d + '/pcb.c.' + x for x in ckd().PASSES)
    dumps = [f for f in files if f.startswith(d + '/pcb.c.')]
    S = collections.OrderedDict(object=[o, sha(o)], code_equal=va == vb, file_equal=a == b,
                                sections=[(s['name'], s['size'], len(s['relocs'])) for s in va['sections']],
                                stabs_count=[len(sa), len(sb)], stabs_differ=sdiff[:20], stabs_differ_count=len(sdiff),
                                status=open(os.path.join(log, 'status')).read().split('\n'),
                                stderr=open(os.path.join(log, '00.err'), 'rb').read().decode('latin-1'),
                                stdout_size=os.path.getsize(os.path.join(log, '00.out')),
                                dumps_exact=dumps == want,
                                dumps={f[len(d + '/pcb.c.'):]: [os.path.getsize(os.path.join(rdir, 'out', f)), sha(os.path.join(rdir, 'out', f))] for f in dumps},
                                other_files=[f for f in files if f not in dumps and f != d + '/pcb.o' and not f.startswith('_log/') and f != 'run.json'])
    S['stabs_only_paths'] = (len(sa) == len(sb) and all(x[0] != y[0] and x[1:] == y[1:] and '/' in x[0] for i, x, y in sdiff))
    S['d01_ok'] = (S['code_equal'] and S['dumps_exact'] and S['status'] == ['00 0', ''] and S['stderr'] == '' and S['other_files'] == []
                   and S['stabs_only_paths'])
    return S


def cmd_equiv(d):
    print(json.dumps(equiv_data(d), indent=1))


def dump_lines(rdir, d, base):
    """the dump-reading lines for one compiled object: per pass, the function's reorg statistics and its records (sequences expanded)."""
    out = []
    for ps in ckd().PASSES:
        f = os.path.join(rdir, 'out', d, base + '.' + ps)
        if not os.path.exists(f):
            out.append('== %s: missing' % ps); continue
        body, stats = func_slice(open(f, encoding='latin-1').read(), FUNC)
        R = records(body)
        ins = [r for r in R if r[1] in KINDS]
        out.append('== %s: %d records, %d insns%s' % (ps, len(R), len(ins), ('; reorg stats: ' + ' | '.join(x[3:] for x in stats)) if stats else ''))
        for uid, kind, text, kids in R:
            if kind not in KINDS:
                continue
            if kids:
                out.append('   %4s SEQUENCE' % uid)
                for u, k, t in kids:
                    out.append('        %4d %-10s %s' % (u, k, re.sub(r'\s+', ' ', body_of(t))[:260]))
            else:
                out.append('   %4d %-10s %s' % (uid, kind, re.sub(r'\s+', ' ', body_of(text))[:260]))
    for ps in ('lreg', 'greg'):
        f = os.path.join(rdir, 'out', d, base + '.' + ps)
        body, stats = func_slice(open(f, encoding='latin-1').read(), FUNC)
        out.append('== %s register lines' % ps)
        out += ['   ' + l for l in body if l.startswith(';; Register dispositions') or l.startswith(';; Hard regs used') or (l[:1].isdigit() and ' in ' in l)]
    return out


def cmd_dumps(d, outp):
    assert not os.path.exists(outp), outp
    if d == 'd01':
        assert equiv_data('d01')['d01_ok']
        out = dump_lines(os.path.join('08_build/runs', RID(d)), d, 'pcb.c')
    else:
        r, v = d.split(':')
        assert r in RUNS and v in batch(r)
        out = dump_lines(os.path.join('08_build/runs', RID(r)), v, 'pcb.c')
    open(outp, 'w').write('\n'.join(out) + '\n')
    print(outp, len(out))


# ---- step 2: the variant runs ----
def batch(r):
    assert r in RUNS
    names = [l.strip() for l in open(BATCH_FILE(r)).read().split('\n') if l.strip()]
    assert 1 <= len(names) <= 8 and len(set(names)) == len(names) and all(re.match(r'^v[0-9]{2}$', v) for v in names)
    if r == 'v02':
        assert not set(names) & set(batch('v01'))
    return names


def batch_lines(r):
    comp = p03_compile_line()
    runs = [dump_line(comp, v, VREL(v), ckd().DFLAGS) for v in batch(r)]
    exps = ['EXPECT %s/pcb.o' % v for v in batch(r)]
    assert len(set(runs)) == len(runs) == len(exps)
    return runs, exps


def vmanifest(r):
    return dict(plan=1008, run=RID(r), base=P03_STAGE, base_manifest_sha256=sha(P03_STAGE + '.manifest.json'), stage=VSTAGE(r),
                batch=[BATCH_FILE(r), sha(BATCH_FILE(r))], added={VREL(v): sha(VSRC(v)) for v in batch(r)}, sources={VREL(v): VSRC(v) for v in batch(r)})


def vstage_check(r):
    import m5_sparc_probe as P
    bw = p03_check()
    w = P.walk(VSTAGE(r))
    add = {VREL(v): sha(VSRC(v)) for v in batch(r)}
    assert {k: h for k, h in w.items() if k not in add} == bw and all(w[k] == h for k, h in add.items()) and len(w) == len(bw) + len(add)
    assert json.load(open(VSTAGE(r) + '.manifest.json')) == vmanifest(r)
    base = open(P03_SRC, encoding='latin1').read()
    assert all(variant_ok(base, open(VSRC(v), encoding='latin1').read(), v) for v in batch(r))
    return w


def cmd_vstage(r):
    p03_check()
    st = VSTAGE(r)
    assert not os.path.exists(st) and not os.path.exists(st + '.manifest.json'), st
    base = open(P03_SRC, encoding='latin1').read()
    for v in batch(r):
        assert variant_ok(base, open(VSRC(v), encoding='latin1').read(), v), v
    shutil.copytree(P03_STAGE, st, symlinks=False)
    for v in batch(r):
        d = os.path.join(st, VREL(v))
        assert not os.path.exists(d)
        os.makedirs(os.path.dirname(d))
        shutil.copyfile(VSRC(v), d)
        os.chmod(d, 0o644)
    json.dump(vmanifest(r), open(st + '.manifest.json', 'w'), indent=1)
    w = vstage_check(r)
    print('stage', st, len(w), 'added', len(batch(r)))


def cmd_vcmd(r):
    vstage_check(r)
    runs, exps = batch_lines(r)
    p = os.path.join('08_build/runs/tools', RID(r) + '.cmd')
    assert not os.path.exists(p), p
    text = ('# plan 1008 (D346): diagnosis (not 07): pcb.c variants %s (scratch/p1008/iter), each with RTL dump flags in stage/<variant>, from %s\n'
            % (','.join(batch(r)), VSTAGE(r))) + '\n'.join(runs + exps) + '\n'
    check_parse(text)
    with open(p, 'w') as f:
        f.write(text)
    print(p, len(runs), len(exps))


def word_diffs(O, d, ob, a0, n0, size):
    """diagnostic: offsets (inside _set_thread_state) of __text words that differ from the original and are not relocation sites."""
    s = [x for x in ob['sections'] if x['sectname'] == '__text'][0]
    rel = {r['address'] for r in s['relocs']}
    return [k - n0 for k in range(n0, n0 + size, 4) if k not in rel and k + 4 <= s['size']
            and d[s['offset'] + k:s['offset'] + k + 4] != O.img.read(a0 + k, 4)]


def cmd_compare(r, outp):
    import macho_obj
    import m5_sparc_probe as P
    import m5_sparc_vmunix as V
    import m4_sparc_pcbm as M
    import m4_sparc_fbm as FBM
    from m5_sparc_vmkern import obj_symbols
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    try:
        vstage_check(r)
        S['stage_ok'] = True
    except (AssertionError, KeyError):
        S['stage_ok'] = False
    f2 = [open(x).read() for x in FP(r)]
    S['fingerprints_ok'] = f2[0] == f2[1] == open(FP_REF).read()
    S['original_ok'] = M.original_ok(O)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok'))
    runs, exps = batch_lines(r)
    rdir = os.path.join('08_build/runs', RID(r))
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [RID(r), str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['src_is_stage'] = {l.split(' ')[2][4:]: l.split(' ')[0] for l in exp.split('\n') if l and l.split(' ')[2].startswith('src/')} == P.walk(VSTAGE(r))
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(V.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == VSTAGE(r)
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUNIN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(os.path.join('08_build/runs/tools', RID(r) + '.cmd')).read().split('\n')[1:-1] == runs + exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    chk['published'] = pub
    base = os.path.join(rdir, 'out' if pub else 'stage')
    status = [l.split() for l in open(os.path.join(base, '_log', 'status')).read().splitlines()]
    chk['status'] = [x[0] for x in status] == ['%02d' % i for i in range(len(runs))] and all(x[1] == '0' for x in status)
    S['run_checks'] = chk
    run_ok = all(chk.values())
    original_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    sp = M.spec('pcb')
    fn = [f for f in sp['funcs'] if f[0] == '_' + FUNC][0]
    n0 = fn[1] - sp['funcs'][0][1]
    U = collections.OrderedDict()
    for j, v in enumerate(batch(r)):
        u = collections.OrderedDict(source=VSRC(v), source_sha256=sha(VSRC(v)), index=j, status_line=status[j] if j < len(status) else None)
        p = os.path.join(base, v, 'pcb.o')
        ce = open(os.path.join(base, '_log', '%02d.err' % j), 'rb').read()
        u['stderr'] = ce.decode('latin1')[:3000]
        u['stderr_empty'] = ce == b''
        compiled = j < len(status) and status[j][1] == '0' and os.path.isfile(p)
        if not compiled:
            u.update(M.judge('pcb', run_ok, True, False, None, None, None, None, S['global_ok'], False, u['stderr_empty']))
            U[v] = u
            continue
        d = open(p, 'rb').read()
        ob = macho_obj.parse(d)
        u['object'] = [p, sha(p)]
        u['sections'] = [[x['segname'], x['sectname'], x['size'], x.get('nreloc')] for x in ob['sections']]
        syms = obj_symbols(ob)
        tg = FBM.reloc_targets(ob, d)
        u['targets_outside'] = [list(t) for t in tg if not t[5]][:20]
        g = M.gates(ob, syms, 'pcb', original_names, image_names, tg)
        u['gates'] = g
        places = {k: int(x, 16) for k, x in M.want_places('pcb').items()}
        c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})
        u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
        u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
        u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                               bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']),
                               diff_offsets=f['diff_offsets'][:16]) for f in c['functions']]
        ds = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__data')]
        l1d = (c.get('sections') or {}).get('__DATA,__data')
        orig = O.img.read(sp['data']['addr'], sp['data']['orig'])
        u['data'] = M.data_check('pcb', d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None,
                                 ds[0]['relocs'] if len(ds) == 1 else [], orig, l1d)
        ts = [x['size'] for x in ob['sections'] if x['sectname'] == '__text']
        u['text_size'] = ts
        u['stw_word_diffs'] = word_diffs(O, d, ob, sp['funcs'][0][1], n0, fn[2]) if ts == [1744] else None
        u.update(M.judge('pcb', run_ok, True, True, g, u['l1'], u['placements'], u['functions'], S['global_ok'], u['data']['ok'], u['stderr_empty']))
        U[v] = u
    S['variants'] = U
    S['statuses'] = {v: x['status'] for v, x in U.items()}
    S['supported'] = [v for v, x in U.items() if x['supported']]
    here = os.path.dirname(os.path.abspath(__file__))
    files = [P03_STAGE + '.manifest.json', VSTAGE(r) + '.manifest.json', FP_REF, P03_SRC, P03_CMD, BATCH_FILE(r)] + list(FP(r)) + \
        [VSRC(v) for v in batch(r)] + [os.path.join('08_build/runs/tools', RID(r) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')]
    json.dump(dict(plan=1008, decision='D346', run=RID(r), stage=VSTAGE(r), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_pcd.py', 'm4_sparc_pcbm.py', 'm4_sparc_ckd.py', 'm4_sparc_fbm.py', 'm4_sparc_mdc.py',
                                                                    'm5_sparc_vmunix.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py',
                                                                    'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only; diagnosis: variants at probe paths (src/m4probe1008/vNN), not the unit path; 07 unchanged; '
                          'a supported variant is only a text candidate',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], run_ok=run_ok, statuses=S['statuses'], supported=S['supported'],
                          diffs={v: (x.get('stw_word_diffs'), [(f['names'][0], f['bytes']) for f in x.get('functions', []) if f['bytes']], x.get('text_size'))
                                 for v, x in U.items()}), indent=1))


def cmd_record(outp, dumps_out, cmps):
    """the plan 1008 record: the d01 equivalence and dump files, the dump-reading output, and the variant comparisons (each = its second run)."""
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    S = collections.OrderedDict()
    S['d01'] = equiv_data('d01')
    S['dumps_read'] = [dumps_out, sha(dumps_out), open(dumps_out).read().count('\n')]
    for c1 in cmps:
        c2 = c1.replace('-1.json', '-2.json')
        r = json.load(open(c1))['run'][len('m4p1008-'):]
        assert c1.endswith('-1.json') and r in RUNS and open(c2, 'rb').read() == open(c1, 'rb').read(), (c1, c2)
        cs = json.load(open(c1))['summary']
        S[r] = collections.OrderedDict(compare=[c1, sha(c1)], second=[c2, sha(c2)], global_ok=cs['global_ok'], run_ok=all(cs['run_checks'].values()),
                                       variants={v: dict(source=[u['source'], u['source_sha256']], status=u['status'], stw_word_diffs=u.get('stw_word_diffs'),
                                                         bytes=[(f['names'][0], f['bytes']) for f in u.get('functions', []) if f['bytes']],
                                                         object=u.get('object')) for v, u in cs['variants'].items()})
    S['supported'] = [v for r in RUNS if r in S for v, u in S[r]['variants'].items() if u['status'] == 'supported']
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=1008, decision='D346', runs=[RID('d01')] + [RID(r) for r in RUNS if r in S], summary=S,
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_pcd.py', 'm4_sparc_pcbm.py', 'm4_sparc_ckd.py', 'm4_sparc_fbm.py', 'm4_sparc_mdc.py',
                                                                    'm5_sparc_vmunix.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py',
                                                                    'sparc_reloc.py', 'macho_obj.py', 'kr_run.py')},
                   limits='SPARC only, compile only; diagnosis: the variants are at probe paths (src/m4probe1008/vNN), not the unit path; 07 unchanged; '
                          'a supported variant is a text candidate, not an acceptance; compiler-internal reasons are not established (no reorg.c/sched.c read)'),
              open(outp, 'w'), indent=1)
    print(json.dumps(dict(d01_ok=S['d01']['d01_ok'], supported=S['supported']), indent=1))


def main():
    a = sys.argv[1:]
    if a == ['cmd', 'd01']:
        cmd_cmd_d01()
    elif len(a) == 2 and a[0] == 'equiv' and a[1] == 'd01':
        cmd_equiv(a[1])
    elif len(a) == 3 and a[0] == 'dumps':
        cmd_dumps(a[1], a[2])
    elif len(a) == 2 and a[0] == 'stage' and a[1] in RUNS:
        cmd_vstage(a[1])
    elif len(a) == 2 and a[0] == 'cmd' and a[1] in RUNS:
        cmd_vcmd(a[1])
    elif len(a) == 3 and a[0] == 'compare' and a[1] in RUNS:
        cmd_compare(a[1], a[2])
    elif len(a) >= 3 and a[0] == 'record':
        cmd_record(a[1], a[2], a[3:])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
