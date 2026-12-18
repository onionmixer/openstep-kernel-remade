#!/usr/bin/env python3
"""m4_sparc_trd.py -- plan 1012 (M4-SPARC-82, D350): RTL dump diagnosis of the immediate blocks of _fix_addr and _simulate_unimp in the
plan 1011 trap probe (07 unchanged, compile only).  Step 1: run m4p1012-d01 compiles the plan 1011 p05 trap.c (stage m4p1011-p05-stage,
unchanged) once more with the GCC RTL dump flags of plan 951 inside RUNIN stage/d01; the object must equal the p05 trap object in sections,
relocations and non-debug symbols (the stabs are compared apart, in order, with values) before the dumps are read.  Step 2: the dump reading
writes, per function and pass, every information line of the function's slice (register use, local and global allocation, conflicts,
preferences, scheduler log) and every insn record in full.  Step 3: variant runs m4p1012-v01/v02 compile the variants
scratch/p1012/iter/vNN/trap.c (the p05 text with only simulate_unimp and/or fix_addr changed and one marker line), staged as new files
src/m4probe1012/vNN/trap.c beside an unchanged copy of m4p1011-p05-stage, one RUNIN stage/vNN line each (with the dumps); each object is
judged with the plan 1011 gates, data check, L1 and judge (m4_sparc_trm, unchanged, unit 'trap'); a supported variant is only a text
candidate (probe path, form T1 unit only).  Earlier tools (m4_sparc_trm, m4_sparc_pcd, m4_sparc_ckd) are imported, not changed.
  python3 10_tools/reconstruction/m4_sparc_trd.py cmd d01 | equiv d01 | dumps d01 OUT | dumps RUN:vNN OUT | stage RUN | cmd RUN
  | compare RUN OUT.json | record OUT.json DUMPS_OUT [CMP_V01-1.json [CMP_V02-1.json]]
"""
import sys, os, json, hashlib, collections, difflib, re, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

P05_STAGE = '08_build/runs/tools/m4p1011-p05-stage'
P05_STAGE_SHA = 'aaa0fc73'
P05_CMD = '08_build/runs/tools/m4p1011-sparc-p05.cmd'
P05_CMD_SHA = '9462b0a0'
P05_OBJ = '08_build/runs/m4p1011-sparc-p05/out/P1011p05__TR__trap.o'
P05_OBJ_SHA = '2188065d'
P05_SRC = 'scratch/p1011/iter/p05/trap.c'
P05_SRC_SHA = 'd7a98c13'
REL = 'src/machdep/sparc/trap.c'
P05_OUT = 'stage/P1011p05__TR__trap.o'
FUNCS = ('simulate_unimp', 'fix_addr')          # in source order
RID = lambda d: 'm4p1012-' + d
FP = lambda r: ('08_build/artifacts/m4p1012/%s-tools-pre.txt' % r, '08_build/artifacts/m4p1012/%s-tools-post.txt' % r)
VSRC = lambda v: 'scratch/p1012/iter/%s/trap.c' % v
VREL = lambda v: 'src/m4probe1012/%s/trap.c' % v
VSTAGE = lambda r: '08_build/runs/tools/m4p1012-%s-stage' % r
BATCH_FILE = lambda r: 'scratch/p1012/batch-%s.txt' % r
MARK = lambda v: '/* plan 1012 %s */' % v
LIMIT = 12                      # changed diff lines (added + removed in both functions, + the marker), v01 and v02 (plan 1012.2 4)
RUNS = ('v01', 'v02')
TOOLS = ('m4_sparc_trd.py', 'm4_sparc_trm.py', 'm4_sparc_pcd.py', 'm4_sparc_ckd.py', 'm4_sparc_fbm.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py',
         'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py', 'kr_run.py')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def ckd():
    import m4_sparc_ckd
    return m4_sparc_ckd


def pcd():
    import m4_sparc_pcd
    return m4_sparc_pcd


def trm():
    import m4_sparc_trm
    return m4_sparc_trm


# ---- pure parts (tested by test_m4_sparc_trd.py) ----
def dump_line(comp, d, src_rel, dflags):
    """the p05 trap compile RUN line -> 'RUNIN stage/<d> ...': '@R/' before the -imacros file, the -I directories and the -c source (src_rel,
    a path under the run's src/src), the dump flags before -g, output @R/stage/<d>/trap.o; every other word unchanged (plan 1008 dump_line,
    p05 trap values)."""
    w = comp.split()
    assert w[0] == 'RUN' and w[1] == '/bin/cc' and w.count('-c') == 1 and w.count('-o') == 1 and w.count('-imacros') == 1 and w.count('-g') == 1
    assert w[w.index('-c') + 1] == 'src/' + REL and w[w.index('-o') + 1] == P05_OUT and w[-2:] == ['-o', P05_OUT] and len(w) == 41
    assert not any(x.startswith('-d') for x in w) and src_rel.startswith('src/') and '..' not in src_rel.split('/')
    out, changed = ['RUNIN', 'stage/' + d], collections.Counter()
    for i, x in enumerate(w[1:], 1):
        prev = w[i - 1]
        if prev == '-imacros':
            assert x.startswith('src/'); x = '@R/' + x; changed['imacros'] += 1
        elif prev == '-c':
            x = '@R/src/' + src_rel; changed['c'] += 1
        elif prev == '-o':
            x = '@R/stage/%s/trap.o' % d; changed['o'] += 1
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


def spans(L):
    """line lists -> {function: (start, end)}: start = the 'int' line right before '<function>(rp)', end = the first '}' line after it
    (0-based, inclusive); each anchor exactly once."""
    S = {}
    for f in FUNCS:
        s = [i for i in range(1, len(L)) if L[i] == f + '(rp)' and L[i - 1] == 'int']
        assert len(s) == 1, (f, len(s))
        e = [i for i in range(s[0], len(L)) if L[i] == '}']
        assert e, f
        S[f] = (s[0] - 1, e[0])
    a = [S[f] for f in FUNCS]
    assert all(a[k][1] < a[k + 1][0] for k in range(len(a) - 1))
    return S


def changed_lines(a, b):
    return [l for l in difflib.unified_diff(a, b, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]


def variant_info(base, text, v, limit=LIMIT):
    """a variant = the p05 text with only the lines of simulate_unimp and fix_addr changed (from the 'int' line to the closing brace), at
    least one of them changed, the marker exactly once on its own line right before the 'int' line of the first changed function, the text
    before, between and after the two functions byte for byte the base's, at most `limit` changed diff lines (both functions + the marker).
    Returns (ok, changed functions, changed line count)."""
    if text.count(MARK(v)) != 1 or text.count('/* plan 1012 ') != 1 or text == base:
        return False, [], None
    B = base.split('\n')
    T0 = text.split('\n')
    m = [i for i, l in enumerate(T0) if l == MARK(v)]
    if len(m) != 1:
        return False, [], None
    m = m[0]
    T = T0[:m] + T0[m + 1:]
    try:
        SB, ST = spans(B), spans(T)
    except AssertionError:
        return False, [], None
    fb = [SB[f] for f in FUNCS]
    ft = [ST[f] for f in FUNCS]
    if T[:ft[0][0]] != B[:fb[0][0]] or T[ft[-1][1] + 1:] != B[fb[-1][1] + 1:]:
        return False, [], None
    if any(T[ft[k][1] + 1:ft[k + 1][0]] != B[fb[k][1] + 1:fb[k + 1][0]] for k in range(len(FUNCS) - 1)):
        return False, [], None
    ch = [f for f in FUNCS if T[ST[f][0]:ST[f][1] + 1] != B[SB[f][0]:SB[f][1] + 1]]
    if not ch or m != ST[ch[0]][0]:
        return False, ch, None
    n = sum(len(changed_lines(B[SB[f][0]:SB[f][1] + 1], T[ST[f][0]:ST[f][1] + 1])) for f in FUNCS) + 1
    return 0 < n - 1 and n <= limit, ch, n


def variant_ok(base, text, v, limit=LIMIT):
    return variant_info(base, text, v, limit)[0]


def slice_lines(body):
    """a function slice -> (info lines in order: every line that is not an insn record line, not blank and not the ';; Function' header;
    the record start and continuation lines start with '(' or white space)."""
    return [l for l in body if l.strip() and not l.startswith(('(', ' ', '\t')) and not l.startswith(';; Function ')]


def func_dump(text, name):
    """one pass's dump text -> lines: the function's reorg statistics, its information lines and its records in full (sequences expanded)."""
    P = pcd()
    body, stats = P.func_slice(text, name)
    R = P.records(body)
    info = slice_lines(body)
    ins = [r for r in R if r[1] in P.KINDS]
    out = ['   records %d, insns %d, info lines %d%s' % (len(R), len(ins), len(info), ('; reorg stats: ' + ' | '.join(x[3:] for x in stats)) if stats else '')]
    out += ['   ; ' + l for l in info]
    for uid, kind, t, kids in R:
        if kind not in P.KINDS:
            continue
        if kids:
            out.append('   %4s SEQUENCE' % uid)
            for u, k, tt in kids:
                out.append('        %4d %-10s %s' % (u, k, re.sub(r'\s+', ' ', P.body_of(tt))))
        else:
            out.append('   %4d %-10s %s' % (uid, kind, re.sub(r'\s+', ' ', P.body_of(t))))
    return out


# ---- file parts ----
def p05_check():
    import m5_sparc_probe as P
    X = trm()
    assert X.stage('05') == P05_STAGE
    assert sha(P05_STAGE + '.manifest.json').startswith(P05_STAGE_SHA) and sha(P05_CMD).startswith(P05_CMD_SHA)
    assert sha(P05_OBJ).startswith(P05_OBJ_SHA) and sha(P05_SRC).startswith(P05_SRC_SHA) and X.rel('trap') == REL
    assert sha(P05_SRC) == sha(os.path.join(P05_STAGE, REL))
    w = X.stage_check('05')
    assert w == P.walk(P05_STAGE) and len(w) == 934
    return w


def p05_compile_line():
    L = open(P05_CMD).read().split('\n')
    R = [l for l in L if l.startswith('RUN ')]
    C = [l for l in R if ' -c src/' + REL + ' ' in l]
    assert len(R) == 6 and len(C) == 1 and R.index(C[0]) == 1 and C[0].endswith(' -o ' + P05_OUT) and ' -M ' in R[0]
    return C[0]


def ids_free(r):
    import kr_run
    reg = kr_run.registered()
    return RID(r) not in reg and not os.path.exists(os.path.join('08_build/runs', RID(r))) and not any(os.path.exists(x) for x in FP(r))


def check_parse(cmdtext):
    """kr_run.parse_cmdfile on the command text (written to a scratch file), so that the run is accepted before it is prepared."""
    import kr_run
    p = 'scratch/p1012/_parse_check.cmd'
    assert not os.path.exists(p)
    with open(p, 'w') as f:
        f.write(cmdtext)
    try:
        r = kr_run.parse_cmdfile(p)
    finally:
        os.remove(p)
    return r


def cmd_cmd_d01():
    p05_check()
    assert ids_free('d01')
    line = dump_line(p05_compile_line(), 'd01', REL, ckd().DFLAGS)
    p = os.path.join('08_build/runs/tools', RID('d01') + '.cmd')
    assert not os.path.exists(p), p
    text = ('# plan 1012 (D350): diagnosis (not 07): the plan 1011 p05 trap.c compiled once more with RTL dump flags in stage/d01, from %s\n' % P05_STAGE
            + line + '\nEXPECT d01/trap.o\n')
    check_parse(text)
    with open(p, 'w') as f:
        f.write(text)
    print(p, 1, 1)


def stabs_ordered(ob):
    return [(y['name'], y['type'], y['sect'], y['desc'], y['value']) for y in ob['symbols'] if y['stab']]


def equiv_data(d='d01'):
    import macho_obj
    p05_check()
    rdir = os.path.join('08_build/runs', RID(d))
    o = os.path.join(rdir, 'out', d, 'trap.o')
    a, b = open(o, 'rb').read(), open(P05_OBJ, 'rb').read()
    oa, ob_ = macho_obj.parse(a), macho_obj.parse(b)
    va = ckd().obj_view(oa, a)[0]
    vb = ckd().obj_view(ob_, b)[0]
    sa, sb = stabs_ordered(oa), stabs_ordered(ob_)
    sdiff = [[i, list(x), list(y)] for i, (x, y) in enumerate(zip(sa, sb)) if x != y]
    log = os.path.join(rdir, 'out', '_log')
    files = sorted(os.path.relpath(os.path.join(x, f), os.path.join(rdir, 'out')) for x, _, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
    want = sorted(d + '/trap.c.' + x for x in ckd().PASSES)
    dumps = [f for f in files if f.startswith(d + '/trap.c.')]
    S = collections.OrderedDict(object=[o, sha(o)], code_equal=va == vb, file_equal=a == b,
                                sections=[(s['name'], s['size'], len(s['relocs'])) for s in va['sections']],
                                stabs_count=[len(sa), len(sb)], stabs_differ=sdiff[:20], stabs_differ_count=len(sdiff),
                                status=open(os.path.join(log, 'status')).read().split('\n'),
                                stderr=open(os.path.join(log, '00.err'), 'rb').read().decode('latin-1'),
                                stdout_size=os.path.getsize(os.path.join(log, '00.out')),
                                dumps_exact=dumps == want,
                                dumps={f[len(d + '/trap.c.'):]: [os.path.getsize(os.path.join(rdir, 'out', f)), sha(os.path.join(rdir, 'out', f))] for f in dumps},
                                other_files=[f for f in files if f not in dumps and f != d + '/trap.o' and not f.startswith('_log/') and f != 'run.json'])
    S['stabs_only_paths'] = (len(sa) == len(sb) and all(x[0] != y[0] and x[1:] == y[1:] and '/' in x[0] for i, x, y in sdiff))
    S['d01_ok'] = (S['code_equal'] and S['dumps_exact'] and S['status'] == ['00 0', ''] and S['stderr'] == '' and S['other_files'] == []
                   and S['stabs_only_paths'])
    return S


def cmd_equiv(d):
    print(json.dumps(equiv_data(d), indent=1))


def dump_lines(rdir, d):
    out = []
    for fn in FUNCS:
        out.append('#### function %s' % fn)
        for ps in ckd().PASSES:
            f = os.path.join(rdir, 'out', d, 'trap.c.' + ps)
            if not os.path.exists(f):
                out.append('== %s %s: missing' % (fn, ps)); continue
            out.append('== %s %s' % (fn, ps))
            out += func_dump(open(f, encoding='latin-1').read(), fn)
    return out


def cmd_dumps(d, outp):
    assert not os.path.exists(outp), outp
    if d == 'd01':
        assert equiv_data('d01')['d01_ok']
        out = dump_lines(os.path.join('08_build/runs', RID(d)), d)
    else:
        r, v = d.split(':')
        assert r in RUNS and v in batch(r)
        out = dump_lines(os.path.join('08_build/runs', RID(r)), v)
    open(outp, 'w').write('\n'.join(out) + '\n')
    print(outp, len(out))


# ---- the variant runs ----
def batch(r):
    assert r in RUNS
    names = [l.strip() for l in open(BATCH_FILE(r)).read().split('\n') if l.strip()]
    assert 1 <= len(names) <= 8 and len(set(names)) == len(names) and all(re.match(r'^v[0-9]{2}$', v) for v in names)
    if r == 'v02':
        assert not set(names) & set(batch('v01'))
    return names


def batch_lines(r):
    comp = p05_compile_line()
    runs = [dump_line(comp, v, VREL(v), ckd().DFLAGS) for v in batch(r)]
    exps = ['EXPECT %s/trap.o' % v for v in batch(r)]
    assert len(set(runs)) == len(runs) == len(exps)
    return runs, exps


def vmanifest(r):
    return dict(plan=1012, run=RID(r), base=P05_STAGE, base_manifest_sha256=sha(P05_STAGE + '.manifest.json'), stage=VSTAGE(r),
                batch=[BATCH_FILE(r), sha(BATCH_FILE(r))], added={VREL(v): sha(VSRC(v)) for v in batch(r)}, sources={VREL(v): VSRC(v) for v in batch(r)})


def vstage_check(r):
    import m5_sparc_probe as P
    bw = p05_check()
    w = P.walk(VSTAGE(r))
    add = {VREL(v): sha(VSRC(v)) for v in batch(r)}
    assert {k: h for k, h in w.items() if k not in add} == bw and all(w[k] == h for k, h in add.items()) and len(w) == len(bw) + len(add)
    assert json.load(open(VSTAGE(r) + '.manifest.json')) == vmanifest(r)
    base = open(P05_SRC, encoding='latin1', newline='').read()
    assert all(variant_ok(base, open(VSRC(v), encoding='latin1', newline='').read(), v) for v in batch(r))
    return w


def cmd_vstage(r):
    p05_check()
    assert ids_free(r)
    st = VSTAGE(r)
    assert not os.path.exists(st) and not os.path.exists(st + '.manifest.json'), st
    base = open(P05_SRC, encoding='latin1', newline='').read()
    for v in batch(r):
        assert variant_ok(base, open(VSRC(v), encoding='latin1', newline='').read(), v), v
    shutil.copytree(P05_STAGE, st, symlinks=False)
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
    assert ids_free(r)
    runs, exps = batch_lines(r)
    p = os.path.join('08_build/runs/tools', RID(r) + '.cmd')
    assert not os.path.exists(p), p
    text = ('# plan 1012 (D350): diagnosis (not 07): trap.c variants %s (scratch/p1012/iter), each with RTL dump flags in stage/<variant>, from %s\n'
            % (','.join(batch(r)), VSTAGE(r))) + '\n'.join(runs + exps) + '\n'
    check_parse(text)
    with open(p, 'w') as f:
        f.write(text)
    print(p, len(runs), len(exps))


def word_diffs(O, d, ob, spec):
    """diagnostic: {function: offsets inside it of __text words that differ from the original and are not relocation sites} for the two
    functions."""
    s = [x for x in ob['sections'] if x['sectname'] == '__text'][0]
    rel = {r['address'] for r in s['relocs']}
    a0 = spec['funcs'][0][1]
    res = {}
    for n, a, z in spec['funcs']:
        if n[1:] not in FUNCS:
            continue
        k0 = a - a0
        res[n] = [k - k0 for k in range(k0, k0 + z, 4) if k not in rel and k + 4 <= s['size']
                  and d[s['offset'] + k:s['offset'] + k + 4] != O.img.read(a0 + k, 4)]
    return res


def judge_object(X, O, p, run_ok, global_ok, stderr_empty, original_names, image_names):
    """one variant object judged as the plan 1011 unit 'trap' (trm.compare_unit's object part; no -M line, so dep_ok is true)."""
    import macho_obj
    import m4_sparc_fbm as FBM
    from m5_sparc_vmkern import obj_symbols
    s = X.spec('trap')
    u = collections.OrderedDict()
    d = open(p, 'rb').read()
    ob = macho_obj.parse(d)
    u['object'] = [p, sha(p)]
    u['sections'] = [[x['segname'], x['sectname'], x['size'], x.get('nreloc')] for x in ob['sections']]
    syms = obj_symbols(ob)
    tg = FBM.reloc_targets(ob, d)
    u['targets_outside'] = [list(t) for t in tg if not t[5]][:20]
    g = X.gates(ob, syms, 'trap', original_names, image_names, tg)
    u['gates'] = g
    places = {k: int(v, 16) for k, v in X.want_places('trap').items()}
    c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                           bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']),
                           diff_offsets=f['diff_offsets'][:16]) for f in c['functions']]
    ds = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__data')]
    l1d = (c.get('sections') or {}).get('__DATA,__data')
    orig = O.img.read(s['data']['addr'], s['data']['orig'])
    u['data'] = X.data_check('trap', d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None,
                             ds[0]['relocs'] if len(ds) == 1 else [], orig, l1d)
    ts = [x['size'] for x in ob['sections'] if x['sectname'] == '__text']
    u['text_size'] = ts
    u['word_diffs'] = word_diffs(O, d, ob, s) if ts == [X.MDC.size_of(s['funcs'])] else None
    u.update(X.judge('trap', run_ok, True, True, g, u['l1'], u['placements'], u['functions'], global_ok, u['data']['ok'], stderr_empty))
    return u


def cmd_compare(r, outp):
    import m5_sparc_probe as P
    import m5_sparc_vmunix as V
    X = trm()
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
    S['fingerprints_ok'] = f2[0] == f2[1] == open(X.FP_BASE).read()
    S['original_ok'] = X.original_ok(O)
    S['previous_ok'] = sha(X.REC1009[0]).startswith(X.REC1009[1])
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok'))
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
    base_text = open(P05_SRC, encoding='latin1', newline='').read()
    U = collections.OrderedDict()
    for j, v in enumerate(batch(r)):
        info = variant_info(base_text, open(VSRC(v), encoding='latin1', newline='').read(), v)
        u = collections.OrderedDict(source=VSRC(v), source_sha256=sha(VSRC(v)), index=j, status_line=status[j] if j < len(status) else None,
                                    changed_functions=info[1], changed_lines=info[2])
        p = os.path.join(base, v, 'trap.o')
        ce = open(os.path.join(base, '_log', '%02d.err' % j), 'rb').read()
        u['stderr'] = ce.decode('latin1')[:3000]
        u['stderr_empty'] = ce == b''
        compiled = j < len(status) and status[j][1] == '0' and os.path.isfile(p)
        if not compiled:
            u.update(X.judge('trap', run_ok, True, False, None, None, None, None, S['global_ok'], False, u['stderr_empty']))
        else:
            u.update(judge_object(X, O, p, run_ok, S['global_ok'], u['stderr_empty'], original_names, image_names))
        U[v] = u
    S['variants'] = U
    S['statuses'] = {v: x['status'] for v, x in U.items()}
    S['supported'] = [v for v, x in U.items() if x['supported']]
    here = os.path.dirname(os.path.abspath(__file__))
    files = [P05_STAGE + '.manifest.json', VSTAGE(r) + '.manifest.json', X.FP_BASE, P05_SRC, P05_CMD, BATCH_FILE(r), X.REC1009[0]] + list(FP(r)) + \
        [VSRC(v) for v in batch(r)] + [os.path.join('08_build/runs/tools', RID(r) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')]
    json.dump(dict(plan=1012, decision='D350', run=RID(r), stage=VSTAGE(r), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files}, tools={nm: sha(os.path.join(here, nm)) for nm in TOOLS},
                   limits='SPARC only, compile only; diagnosis: variants at probe paths (src/m4probe1012/vNN), not the unit path, unit trap (form T1) '
                          'only; 07 unchanged; a supported variant is only a text candidate',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], run_ok=run_ok, statuses=S['statuses'], supported=S['supported'],
                          diffs={v: (x.get('word_diffs'), [(f['names'][0], f['bytes']) for f in x.get('functions', []) if f['bytes']], x.get('text_size'),
                                     x.get('changed_lines')) for v, x in U.items()}), indent=1))


def cmd_record(outp, dumps_out, cmps):
    """the plan 1012 record: the d01 equivalence and dump files, the dump-reading output, and the variant comparisons (each = its second run)."""
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    S = collections.OrderedDict()
    S['d01'] = equiv_data('d01')
    S['dumps_read'] = [dumps_out, sha(dumps_out), open(dumps_out).read().count('\n')]
    for c1 in cmps:
        c2 = c1.replace('-1.json', '-2.json')
        r = json.load(open(c1))['run'][len('m4p1012-'):]
        assert c1.endswith('-1.json') and r in RUNS and open(c2, 'rb').read() == open(c1, 'rb').read(), (c1, c2)
        cs = json.load(open(c1))['summary']
        S[r] = collections.OrderedDict(compare=[c1, sha(c1)], second=[c2, sha(c2)], global_ok=cs['global_ok'], run_ok=all(cs['run_checks'].values()),
                                       variants={v: dict(source=[u['source'], u['source_sha256']], status=u['status'], word_diffs=u.get('word_diffs'),
                                                         changed=[u.get('changed_functions'), u.get('changed_lines')],
                                                         bytes=[(f['names'][0], f['bytes']) for f in u.get('functions', []) if f['bytes']],
                                                         object=u.get('object')) for v, u in cs['variants'].items()})
    S['supported'] = [v for r in RUNS if r in S for v, u in S[r]['variants'].items() if u['status'] == 'supported']
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=1012, decision='D350', runs=[RID('d01')] + [RID(r) for r in RUNS if r in S], summary=S,
                   tools={nm: sha(os.path.join(here, nm)) for nm in TOOLS},
                   limits='SPARC only, compile only; diagnosis: the variants are at probe paths (src/m4probe1012/vNN), not the unit path, unit trap '
                          '(form T1) only; 07 unchanged; a supported variant is a text candidate, not an acceptance; compiler-internal reasons are not '
                          'established (no GCC source read)'),
              open(outp, 'w'), indent=1)
    print(json.dumps(dict(d01_ok=S['d01']['d01_ok'], supported=S['supported']), indent=1))


def main():
    a = sys.argv[1:]
    if a == ['cmd', 'd01']:
        cmd_cmd_d01()
    elif a == ['equiv', 'd01']:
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
