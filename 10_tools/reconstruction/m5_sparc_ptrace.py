#!/usr/bin/env python3
"""m5_sparc_ptrace.py -- plan 929 (M5-SPARC-111): probe of the SPARC form of bsd/kern/mach_process.c (_ptrace), the last uncompiled
M5 residue unit.  The 07 text stops at line 189 (PSL_T, not in the SPARC SDK); the SPARC original _ptrace (0xf0013acc, 608 B) never
loads uap->addr and has no PT_STEP test or saved-register write.  Two candidates put 07 lines in the #else side of empty #if sparc
arms (authored from the bytes, D024): q01 the PC write (169-170) and the PSL_T write (188-189); q02 also the locr0 assignment (164-168).
Probe stages only (m3p928-stage + that file); 07 unchanged; SPARC only.  Uses m5_sparc_vmunix (plan 926) without changing it.
  python3 10_tools/reconstruction/m5_sparc_ptrace.py stage | cmd | collect-fail-ok ID COLLECT_OUTPUT | compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m3_sparc_wide as W
from m5_sparc_vmkern import strip_arms, obj_symbols

BASE = '08_build/runs/tools/m3p928-stage'
BASE_SHA = 'e5c6bbb898b8f8f70dd4c34e01048eefa6746fd1e5bbfbcf1b958dbe205e29a3'
SRC = 'src/bsd/kern/mach_process.c'
MAIN = '07_kernel/' + SRC
MAIN_SHA = 'a176c5d44c5feb386cecbc9e31e34eebb6020ba2a1202680ad7b0bb808b8b0ed'
MAIN_LINES = 202
M68K_OVL = ('07_kernel/v183.34/m68k/' + SRC, '08f1cdcb4b4a3cdd58b8154d862923f0246520aff99455d6ebbfc02179539976')
EMPTY = 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'
X86_OBJ = ('08_build/runs/s6ln-g1a/out/L2_140__mach_process.o', 'ba60c6e6009ce42ef1b7c355cdd2c326b41278d2787788c6c18d2acd42f67b3b')
X86_ERRS = (('08_build/runs/s6ln-g1a/out/_log/278.err', EMPTY), ('08_build/runs/s6ln-g1a/out/_log/279.err', EMPTY))
M68K_OBJ = ('08_build/runs/m7p787-cc1/out/R_mach_process.o', 'ab83789a87288ee09c22573d60652c28578dafd9606d165fac2df89dbad08c78')
M68K_ERR = ('08_build/runs/m7p787-cc1/out/_log/294.err', EMPTY)
D1_CMD = ('08_build/runs/tools/m3p811-d1.cmd', 'b63fc51126b470e7cc049394a8fdf7aff0da751a7fa6bf7eebb402a44585f031')
D1_OUT = 'S811__L2_140__mach_process.o'
FP_BASE = ('08_build/artifacts/m3p928/tools-post.txt', '999e65712e5d2fc67aa63da8e766b14f14df8637ee404e6e42ae4bf46995d8e7')
FP929 = ('08_build/artifacts/m5p929/tools-pre.txt', '08_build/artifacts/m5p929/tools-post.txt')
IDS = ('q01', 'q02')
STAGE = '08_build/runs/tools/m5p929-%s-stage'
RID = 'm5p929-sparc-%s'
OUT = 'P929%s__L2_140__mach_process.o'
COLLECT = 'scratch/p929/collect-%s.out'
TEXT0, TEXT_LEN = 0xf0013acc, 608
UNDF5 = ['_active_u', '_clear_wait', '_pfind', '_psignal', '_task_resume']      # plan 929.1: x86 = m68k
X86_ONLY_COMMON = ('____xxx_state',)                                           # plan 929.1: in no m3p928-cc SPARC object
REJECT = V.REJECT                                                              # _pv_head_table, _pv_list_zone (m68k pmap.h overlay)
TAG = 'plan 929 (SPARC)'
A_PC = ['#if\tsparc\t/* %s: the SPARC original _ptrace never reads uap->addr (no PC write; 0xf0013acc-0xf0013d2c); authored from the bytes (D024) */' % TAG,
        '#else\t/* %s */' % TAG]
A_LOC = ['#if\tsparc\t/* %s: the SPARC original _ptrace never reads uap->addr or uu_ar0 (no saved-register access; 0xf0013acc-0xf0013d2c); authored from the bytes (D024) */' % TAG,
         '#else\t/* %s */' % TAG]
A_PS = ['#if\tsparc\t/* %s: no PSL_T on SPARC (the SDK sparc psl.h has none); the original has no PT_STEP test here; authored from the bytes (D024) */' % TAG,
        '#else\t/* %s */' % TAG]
A_END = ['#endif\t/* %s */' % TAG]
ANCHORS = {163: '\t\tthread = (thread_t) queue_first(&task->thread_list);', 164: '#if\tNeXT', 168: '#endif\tNeXT',
           169: '\t\tif ((int)uap->addr != 1)', 170: '\t\t\tlocr0[PC] = (int)uap->addr;', 171: '\t\tif ((unsigned)uap->data > NSIG)',
           187: '', 188: '\t\tif (uap->req == PT_STEP) ', 189: '\t\t\tlocr0[PS] |= PSL_T;', 190: '\tresume:'}
STAGED_LINES = 208


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_ptrace.py) ----
def edit(main_text, vid):
    """the candidate text: q01 arms around 07 lines 169-170 and 188-189; q02 arms around 164-170 and 188-189 (07 lines in #else)."""
    assert vid in IDS, vid
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '', 'line count'
    assert all(L[k - 1] == v for k, v in ANCHORS.items()), 'anchors'
    assert main_text.count('PSL_T') == 1 and main_text.count('locr0[PC]') == 1 and 'sparc' not in main_text and TAG not in main_text, 'anchors'
    if vid == 'q01':
        N = L[:168] + A_PC + L[168:170] + A_END + L[170:187] + A_PS + L[187:189] + A_END + L[189:]
    else:
        N = L[:163] + A_LOC + L[163:170] + A_END + L[170:187] + A_PS + L[187:189] + A_END + L[189:]
    t = '\n'.join(N)
    back, src = strip_arms(t, 'sparc', TAG)
    assert back == main_text and t.count(TAG) == 6 and t.count('\n') == STAGED_LINES
    return t


def expected_symbols(x86, m68k):
    """undefined = x86 & m68k (the five); COMMON = the shared names rounded up to 8 (plan 920.6); the reference sets pinned by plan 929.1."""
    ux = sorted(n for n, k, ss, e, v in x86 if k == 'UNDF' and e and v == 0)
    um = sorted(n for n, k, ss, e, v in m68k if k == 'UNDF' and e and v == 0)
    cx = {n: v for n, k, ss, e, v in x86 if k == 'COMMON' and e}
    cm = {n: v for n, k, ss, e, v in m68k if k == 'COMMON' and e}
    assert ux == um == UNDF5, 'reference undefined'
    assert sorted(set(cx) - set(cm)) == list(X86_ONLY_COMMON) and sorted(set(cm) - set(cx)) == sorted(REJECT), 'reference COMMON'
    assert all(cx[n] == cm[n] for n in set(cx) & set(cm))
    return list(UNDF5), {n: V.up8(cx[n]) for n in sorted(set(cx) & set(cm))}


def symbol_gate(x86, m68k, new):
    """external text = [_ptrace at 0]; external undefined (value 0) = the five, extra only MILLI; external COMMON exactly (_master_cpu 8);
    nothing else (no x86-only or REJECT name, data, ABS, local text, local undefined, local COMMON); no duplicate.  STABS are not in new
    (obj_symbols drops them)."""
    undf, common = expected_symbols(x86, m68k)
    names = [n for n, *_ in new]
    text = sorted((n, v) for n, k, ss, e, v in new if k == 'SECT' and ss == '__text' and e)
    u = sorted(n for n, k, ss, e, v in new if k == 'UNDF' and e and v == 0)
    c = {n: v for n, k, ss, e, v in new if k == 'COMMON' and e}
    other = sorted((n, k, ss, e, v) for n, k, ss, e, v in new
                   if not ((k == 'SECT' and ss == '__text' and e) or (k == 'UNDF' and e and v == 0) or (k == 'COMMON' and e)))
    R = dict(text_ok=text == [('_ptrace', 0)], missing_undefined=sorted(set(undf) - set(u)), extra_undefined=sorted(set(u) - set(undf)),
             common=c, common_expected=common, other=other,
             rejected=sorted(n for n in names if n in REJECT or n in X86_ONLY_COMMON), unique=len(names) == len(set(names)))
    R['ok'] = (R['text_ok'] and not R['missing_undefined'] and all(n in V.MILLI for n in R['extra_undefined']) and c == common
               and not other and not R['rejected'] and R['unique'])
    return R


def section_kind(sections):
    """'plain' when the sections are exactly __TEXT,__text of TEXT_LEN; 'text size' when they are exactly one non-empty __TEXT,__text of
    another size (a valid object that differs: not supported, not invalid); else 'other' (invalid)."""
    S = [tuple(s) for s in sections]
    if S == [('__TEXT', '__text', TEXT_LEN)]:
        return 'plain'
    if len(S) == 1 and S[0][:2] == ('__TEXT', '__text') and S[0][2] > 0:
        return 'text size'
    return 'other'


def judge(run_ok, compiled, symbols_ok, kind, l1, placements, functions, global_ok):
    none = dict(supported=False)
    if not run_ok or not global_ok:
        return dict(status='invalid', gates_ok=False, **none)
    if not compiled:
        return dict(status='compile failed', gates_ok=False, **none)
    if not symbols_ok or kind == 'other':
        return dict(status='invalid', gates_ok=False, **none)
    if kind == 'text size':
        return dict(status='not supported', gates_ok=True, **none)
    shape = (placements == {'__TEXT,__text': hex(TEXT0)} and len(functions) == 1 and functions[0]['section'] == '__TEXT,__text'
             and functions[0]['names'] == ['_ptrace'] and list(functions[0]['range']) == [0, TEXT_LEN]
             and not functions[0]['bytes'] and not functions[0]['refs_differ'] and not functions[0]['refs_unverified'])
    sup = shape and l1['verdict'] == 'OBJECT_MATCH' and l1['reasons'] == [] and functions[0]['verdict'] == 'MATCH'
    return dict(status='supported' if sup else 'not supported', gates_ok=True, supported=sup)


def ledger(results):
    """the residue ledger (separate from the 221 tally): a supported probe is not an acceptance."""
    sup = [i for i in IDS if results[i]['supported']]
    mp = ('probe supported (%s), not accepted' % ', '.join(sup)) if sup else 'probe ' + '/'.join(results[i]['status'] for i in IDS)
    units = collections.OrderedDict([('kern_xxx', 'OBJECT_MATCH'), ('mach_process', mp), ('kalloc', 'CODE+BSS_INFERRED'),
                                     ('ns_timer', 'CODE+BSS_INFERRED'), ('vm_unix', 'OBJECT_MATCH')])
    return dict(units=units, counts=dict(collections.Counter(units.values())), total=5, supported_candidates=sup)


# ---- file parts ----
def commands(vid):
    """-M and compile lines from the G1X line (sparc_line, kernel options); V.commands() is called only for its 221-line reproduction
    assertions (its vm_unix lines are discarded); the compile line = the plan 811 d1 line but the output name."""
    V.commands()
    g = [l.split() for l in open(W.G1X_CMD).read().split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    by = {w[w.index('-c') + 1]: w for w in g}
    out = OUT % vid
    c = W.sparc_line(by['src/' + SRC], False, 'stage/' + out)
    d1 = [l for l in open(D1_CMD[0]).read().split('\n') if l.startswith('RUN ') and SRC in l]
    assert len(d1) == 1 and d1[0].count(D1_OUT) == 1 and d1[0].replace(D1_OUT, out) == c, 'the d1 line'
    assert c.endswith(' -c src/%s -o stage/%s' % (SRC, out)) and c.count(out) == 1
    return [W.dep_line(c), c], ['EXPECT ' + out]


def base_check():
    bm = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json') == BASE_SHA
    bw = P.walk(BASE)
    assert bw == {e[0]: e[2] for e in bm['files']}, 'base stage differs from its manifest'
    assert bw[SRC] == MAIN_SHA == sha(MAIN)
    return bw


def stage_check(vid):
    """the probe stage = the base stage with mach_process.c replaced by edit(07, vid)."""
    bw = base_check()
    st = STAGE % vid
    sm = json.load(open(st + '.manifest.json'))
    vw = P.walk(st)
    want = hashlib.sha256(edit(open(MAIN, encoding='latin1').read(), vid).encode('latin1')).hexdigest()
    assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC] and vw[SRC] == want
    assert sm == dict(plan=929, vid=vid, base=BASE, stage=st, changed={SRC: [bw[SRC], want]})
    return vw


def cmd_stage():
    bw = base_check()
    for vid in IDS:
        st = STAGE % vid
        assert not os.path.exists(st) and not os.path.exists(st + '.manifest.json'), st
    for vid in IDS:
        st = STAGE % vid
        shutil.copytree(BASE, st, symlinks=False)
        p = os.path.join(st, SRC)
        n = edit(open(p, encoding='latin1').read(), vid)
        os.chmod(p, 0o644)
        with open(p, 'w', encoding='latin1', newline='') as f:
            f.write(n)
        vw = P.walk(st)
        assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
        json.dump(dict(plan=929, vid=vid, base=BASE, stage=st, changed={SRC: [bw[SRC], vw[SRC]]}), open(st + '.manifest.json', 'w'), indent=1)
        stage_check(vid)
        print('stage', st)


def cmd_cmd():
    for vid in IDS:
        stage_check(vid)
    for vid in IDS:
        runs, exps = commands(vid)
        p = os.path.join('08_build/runs/tools', RID % vid + '.cmd')
        assert not os.path.exists(p), p
        with open(p, 'w') as f:
            f.write('# plan 929 (%s): the mach_process.c -M and compile lines made from %s with m3_sparc_wide.sparc_line (kernel options; = the plan 811 d1 line '
                    'but the output name), from the %s probe stage %s\n' % (vid, W.G1X_CMD, vid, STAGE % vid))
            f.write('\n'.join(runs + exps) + '\n')
        print(p, len(runs), len(exps))


def run_info(vid, runs, exps):
    """the plan 927 run checks with this run's name and its probe stage as the prepare source."""
    rid = RID % vid
    rdir = os.path.join('08_build/runs', rid)
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [rid, str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(V.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == STAGE % vid
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(os.path.join('08_build/runs/tools', rid + '.cmd')).read().split('\n')[1:-1] == runs + exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    logd = os.path.join(rdir, 'out' if pub else 'stage', '_log')
    status = [l.split() for l in open(os.path.join(logd, 'status')).read().splitlines()]
    chk['status_lines'] = V.status_ok(status, len(runs))
    if pub:
        man = {}
        for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
            if l.strip():
                h, sz, rel = l.split(' ')
                assert rel not in man, ('duplicate manifest entries', rel)
                man[rel] = (h, int(sz))
        outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
        chk['output_manifest'] = (sorted(x[len('stage/'):] for x in man) == [x for x in outset if x != 'run.json']
                                  and all((sha(os.path.join(rdir, 'out', x[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', x[len('stage/'):]))) == man[x] for x in man)
                                  and all('stage/' + e.split()[1] in man for e in exps))
    logs = {k: dict(err=sha(os.path.join(logd, '%02d.err' % k)), out=sha(os.path.join(logd, '%02d.out' % k))) for k in range(len(status))}
    return rdir, pub, logd, status, chk, logs


def compare_one(O, vid, global_ok):
    import macho_obj
    runs, exps = commands(vid)
    rdir, pub, logd, status, chk, logs = run_info(vid, runs, exps)
    R = collections.OrderedDict(run=RID % vid, stage=STAGE % vid, published=pub, status=status, logs=logs)
    compiled = pub and status == [['00', '0'], ['01', '0']]
    if not compiled:
        chk['compile_failure_shape'] = (not pub and len(status) == 2 and status[0] == ['00', '0'] and status[1][1] != '0')
        sdir = os.path.join(rdir, 'stage')
        files = {os.path.relpath(os.path.join(dp_, f), rdir): (sha(os.path.join(dp_, f)), os.path.getsize(os.path.join(dp_, f)))
                 for dp_, ds, fs in os.walk(sdir) for f in fs}
        chk['stage_manifest'] = V.manifest_ok(open(os.path.join(rdir, 'output.manifest')).read().split('\n'), files)
        chk['collect_output'] = V.collect_fail_ok(open(COLLECT % vid).read(), 1, OUT % vid)
    R['run_checks'] = chk
    run_ok = all(chk.values())
    err = open(os.path.join(logd, '01.err'), 'rb').read()
    dep = open(os.path.join(logd, '00.out'), 'rb').read().decode('latin1')
    R['stderr'] = err.decode('latin1')
    R['diagnostic_expectations'] = dict(stderr_empty=err == b'', dep_stderr_empty=open(os.path.join(logd, '00.err'), 'rb').read() == b'',
                                        dep_lists_source='src/' + SRC in dep.replace('\\', ' ').split())
    if compiled:
        p = os.path.join(rdir, 'out', OUT % vid)
        R['object'] = [p, sha(p)]
        ob = macho_obj.parse(open(p, 'rb').read())
        R['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
        R['section_kind'] = section_kind(R['sections'])
        X = obj_symbols(macho_obj.parse(open(X86_OBJ[0], 'rb').read()))
        M = obj_symbols(macho_obj.parse(open(M68K_OBJ[0], 'rb').read()))
        R['symbols'] = symbol_gate(X, M, obj_symbols(ob))
        pl = O.mod.placements_from_image(O.img, p)
        c = O.mod.compare(O.img, p, pl, None, set(pl))
        R['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
        R['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
        sname = {s['index']: '%s,%s' % (s['segname'], s['sectname']) for s in ob['sections']}
        R['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                               refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']), data_sections=V.section_names(f['data_sections'], sname))
                          for f in c['functions']]
        R.update(judge(run_ok, True, R['symbols']['ok'], R['section_kind'], R['l1'], R['placements'], R['functions'], global_ok))
        if not R['supported']:
            fr = P.func_report(O, p, None)
            R['func_report'] = {n: dict(size=x['size'], extent=x['extent'], verdict=x['verdict'], status=x['status'], bytes=x['byte_differences'],
                                        refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for n, x in sorted(fr.items())}
    else:
        R.update(judge(run_ok, False, False, 'other', None, None, None, global_ok))
    return R, compiled


def cmd_compare(out):
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['main_sha_ok'] = sha(MAIN) == MAIN_SHA and open(MAIN, encoding='latin1').read().count('\n') == MAIN_LINES
    S['m68k_overlay_ok'] = sha(M68K_OVL[0]) == M68K_OVL[1]
    S['no_sparc_overlay'] = not any(os.path.exists(os.path.join('07_kernel/v183.34', a, SRC)) for a in ('common', 'sparc'))
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    try:
        for vid in IDS:
            stage_check(vid)
        S['stages_ok'] = True
    except AssertionError:
        S['stages_ok'] = False
    S['references_ok'] = all(sha(p) == h for p, h in (X86_OBJ,) + X86_ERRS + (M68K_OBJ, M68K_ERR, D1_CMD, FP_BASE))
    fp = [open(x).read() for x in FP929]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE[0]).read()
    S['global_ok'] = all(S[k] for k in ('main_sha_ok', 'm68k_overlay_ok', 'no_sparc_overlay', 'image_sha_ok', 'stages_ok', 'references_ok', 'fingerprints_ok'))
    res, comp = {}, {}
    for vid in IDS:
        res[vid], comp[vid] = compare_one(O, vid, S['global_ok'])
        S[vid] = res[vid]
    S['objects_equal'] = (all(comp.values()) and sha(res['q01']['object'][0]) == sha(res['q02']['object'][0])) if all(comp.values()) else None
    S['residue'] = ledger(res)
    S['prediction'] = dict(q01='supported', q02='may differ (the first _uthread load inside the if)')
    S['expected'] = bool(S['global_ok'] and res['q01']['supported'])
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', MAIN, M68K_OVL[0], X86_OBJ[0], X86_ERRS[0][0], X86_ERRS[1][0], M68K_OBJ[0], M68K_ERR[0], W.G1X_CMD, V.CMD815, D1_CMD[0],
             FP_BASE[0]] + list(FP929)
    for vid in IDS:
        files += [STAGE % vid + '.manifest.json', os.path.join(STAGE % vid, SRC), os.path.join('08_build/runs/tools', RID % vid + '.cmd'),
                  os.path.join('08_build/runs', RID % vid, 'run.cmd'), os.path.join('08_build/runs', RID % vid, 'output.manifest')]
        if not comp[vid]:
            files.append(COLLECT % vid)
    json.dump(dict(plan=929, base=BASE, stages={v: STAGE % v for v in IDS}, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_ptrace.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py', 'm5_sparc_vmkern.py',
                                                                  'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stages only, 07 unchanged, no overlay; the arms are authored from the '
                          'original bytes (D024; the original never loads uap->addr and has no PT_STEP test); byte agreement does not fix the '
                          'original spelling (arm form, comments)',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], objects_equal=S['objects_equal'], residue=S['residue']['counts'], expected=S['expected'],
                          **{v: dict(status=res[v]['status'], supported=res[v]['supported'], l1=res[v].get('l1'), placements=res[v].get('placements'),
                                     sections=res[v].get('sections'), symbols_ok=res[v].get('symbols', {}).get('ok'), diagnostic=res[v]['diagnostic_expectations'],
                                     func_report=res[v].get('func_report')) for v in IDS}), indent=1))


def main():
    a = sys.argv[1:]
    if a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif len(a) == 3 and a[0] == 'collect-fail-ok':
        assert a[1] in IDS
        sys.exit(0 if V.collect_fail_ok(open(a[2]).read(), 1, OUT % a[1]) else 1)
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
