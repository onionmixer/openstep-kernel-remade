#!/usr/bin/env python3
"""m5_sparc_kproc.py -- plan 883 (M5-SPARC-66): SPARC probe of bsd/kern/kern_proc.c where alloc_posix_proc clears the new
posix_proc with memset and then stores p_pid (the SPARC original 0xf000eb8c) instead of copying the constant template
posix_proc_zero (07 lines 411 and 419, x86 form).  Three fixed variants, all in the places and shape of the m68k plan 471
overlay (markers plan 883 (SPARC)): c01 bzero + p_pid (the m68k text; control form), c02 memset + p_pid, c03 a GNU
constructor expression.  The probe leaves 07 unchanged; SPARC only.
  python3 10_tools/reconstruction/m5_sparc_kproc.py stage          (08_build/runs/tools/m5p883-c01, -c02, -c03)
  python3 10_tools/reconstruction/m5_sparc_kproc.py cmd            (08_build/runs/tools/m5p883-sparc-cNN.cmd)
  python3 10_tools/reconstruction/m5_sparc_kproc.py compare RECORD.json
Plan 884 (D218): the c02 text is in 07_kernel/v183.34/sparc/src/bsd/kern/kern_proc.c (markers plan 884 (SPARC)); run m3p884-cc
compiles it once from m3p884-stage; the __bss is placed by the plan 825 method (zerofill_sparc.analyse, unchanged) with an
overlap check against the 24 earlier candidates, classification CODE+BSS_INFERRED (the L1 verdict stays NOT_MATCH).
  python3 10_tools/reconstruction/m5_sparc_kproc.py adopt-cmd         (08_build/runs/tools/m3p884-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_kproc.py adopt-compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P

BASE = '08_build/runs/tools/m3p876-stage'
SRC = 'src/bsd/kern/kern_proc.c'
MAIN = '07_kernel/' + SRC
M68K = '07_kernel/v183.34/m68k/' + SRC
OUT0 = 'V815__L2_334__kern_proc.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_334__kern_proc.o'
CTRL_SHA_FULL = 'c2f2a1ffdf08c6ba087a41c6b2795f39bd446b3c49f31732fe29918c15eab4fe'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p832-cc/out/_log/410.err'
MAIN_LINES = 514
ZERO = 'static const struct posix_proc posix_proc_zero = { 0 };'      # 07 line 411
COPY = '\t*px = posix_proc_zero;'                                       # 07 line 419
M68K_MARK = ('#ifndef\tm68k\t/* plan 471 (m68k): the m68k original has no constant template */', '#endif\t/* plan 471 (m68k) */',
             '#if\tm68k\t/* plan 471 (m68k) begin: original _alloc_posix_proc 0x4007178: bzero, then p_pid (authored, D024) */',
             '#else\t/* plan 471 (m68k) end */', '#endif\t/* plan 471 (m68k) */')
M68K_ARM = ['\tbzero((caddr_t)px, sizeof (struct posix_proc));', '\tpx->p_pid = 0;']
MARK = ('#ifndef\tsparc\t/* plan 883 (SPARC): the SPARC original has no constant template */', '#endif\t/* plan 883 (SPARC) */',
        '#if\tsparc\t/* plan 883 (SPARC) begin: original _alloc_posix_proc 0xf000eb8c: memset, then p_pid (authored, D024) */',
        '#else\t/* plan 883 (SPARC) end */', '#endif\t/* plan 883 (SPARC) */')
ARMS = collections.OrderedDict([
    ('c01', ['\tbzero((caddr_t)px, sizeof (struct posix_proc));', '\tpx->p_pid = 0;']),
    ('c02', ['\tmemset((caddr_t)px, 0, sizeof (struct posix_proc));', '\tpx->p_pid = 0;']),
    ('c03', ['\t*px = (struct posix_proc){ 0 };'])])
NEW_UNDEF = {'c01': [], 'c02': [('_memset', True)], 'c03': [('_memset', True)]}
WARN_LINES = [332, 334, 427, 476]                     # 07 lines of the four kfree warnings in the control stderr
TEXT0, TEXT_LEN, DATA_LEN, BSS_LEN = 0xf000e408, 2372, 245, 4
ORIG_FUNCS = [('_spgrp', 104), ('_inferior', 80), ('_pfind', 84), ('_pidhash_enter', 44), ('_getproc', 64), ('_proc_cache_clear', 88),
              ('_pqinit', 136), ('_pgfind', 84), ('_enterpgrp', 384), ('_leavepgrp', 144), ('_pgdelete', 228), ('_fixjobc', 244),
              ('_orphanpg', 132), ('_get_posix_proc', 108), ('_alloc_posix_proc', 40), ('_free_posix_proc', 24), ('_insert_posix_proc', 116),
              ('_new_posix_proc', 128), ('_delete_posix_proc', 140)]
LOCAL = [('_orphanpg', 'SECT', '__text', 1684), ('_proc_count', 'SECT', '__bss', 0)]
BSS_ONLY = ['__DATA,__bss: unverified']


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_kproc.py) ----
def groups(main_text, mark, arm):
    """(text, line map {07 line: new line}) with line 411 between mark[0]/mark[1] and line 419 under mark[3] of an
    mark[2] arm holding arm, closed by mark[4]."""
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '', 'lines'
    assert L[410] == ZERO and L[418] == COPY and sum('posix_proc_zero' in l for l in L) == 2, 'anchors'
    tag = [('o', i) for i in range(len(L))]
    N = tag[:410] + [('t', mark[0]), tag[410], ('t', mark[1])] + tag[411:418] + [('t', mark[2])] + [('t', a) for a in arm] \
        + [('t', mark[3]), tag[418], ('t', mark[4])] + tag[419:]
    text = '\n'.join(L[x[1]] if x[0] == 'o' else x[1] for x in N)
    lmap = {x[1] + 1: k + 1 for k, x in enumerate(N) if x[0] == 'o'}
    return text, lmap


def edit(main_text, m68k_text, vid):
    """variant vid: asserts that the m68k overlay is exactly the 07 main file with the plan 471 groups, then the SPARC groups
    with the vid arm; returns (text, line map)."""
    assert 'sparc' not in main_text and 'm68k' not in main_text and 'plan 883' not in main_text
    assert groups(main_text, M68K_MARK, M68K_ARM)[0] == m68k_text, 'the m68k overlay is not the 07 main file with the plan 471 groups'
    t, lmap = groups(main_text, MARK, ARMS[vid])
    N = t.split('\n')
    assert len(N) == MAIN_LINES + 1 + 5 + len(ARMS[vid]) and t.count('plan 883') == 5 and sum('plan 883' in l for l in N) == 5 and 'm68k' not in t
    return t, lmap


def unedit(text):
    """inverse of edit: the two groups, the arm being one of ARMS; returns (07 text, vid)."""
    L = text.split('\n')
    i0 = L.index(MARK[0])
    assert L[i0 + 1] == ZERO and L[i0 + 2] == MARK[1], 'template group'
    i2 = L.index(MARK[2])
    i3 = L.index(MARK[3])
    arm = L[i2 + 1:i3]
    vid = [k for k, a in ARMS.items() if a == arm]
    assert len(vid) == 1 and L[i3 + 1] == COPY and L[i3 + 2] == MARK[4], 'alloc group'
    out = L[:i0] + [ZERO] + L[i0 + 3:i2] + [COPY] + L[i3 + 3:]
    t = '\n'.join(out)
    assert 'plan 883' not in t, 'stray marker'
    return t, vid[0]


def expected_stderr(ctrl_err, lmap):
    """the control stderr with each kern_proc.c:N: location mapped by lmap; asserts the control holds exactly the four
    WARN_LINES warnings and nothing else that names a line."""
    s = ctrl_err.decode('latin1')
    found = [int(x) for x in re.findall(r'kern_proc\.c:(\d+):', s)]
    assert found == WARN_LINES and s.count('warning:') == 4 and 'error' not in s, found
    return re.sub(r'kern_proc\.c:(\d+):', lambda m: 'kern_proc.c:%d:' % lmap[int(m.group(1))], s).encode('latin1')


def symbol_gate(ctrl, new, vid):
    """external text names and binding as in the control; the non-external symbols exactly LOCAL (no _posix_proc_zero);
    COMMON names and sizes as in the control; undefined = the control's + NEW_UNDEF[vid]; sections __text/__data/__bss only;
    no duplicate names."""
    def pick(s):
        return dict(text_ext=sorted(n for n, k, ss, e, v in s if k == 'SECT' and ss == '__text' and e),
                    local=sorted((n, k, ss, v) for n, k, ss, e, v in s if not e),
                    data_ext=sorted((n, v) for n, k, ss, e, v in s if k == 'SECT' and ss == '__data' and e),
                    common=sorted((n, e, v) for n, k, ss, e, v in s if k == 'COMMON'),
                    undefined=sorted((n, e) for n, k, ss, e, v in s if k == 'UNDF'),
                    other=sorted({(k, ss) for n, k, ss, e, v in s if k not in ('SECT', 'COMMON', 'UNDF') or (k == 'SECT' and ss not in ('__text', '__data', '__bss'))}))
    R, C = pick(new), pick(ctrl)
    names = [n for n, *_ in new]
    R['ok'] = (R['text_ext'] == C['text_ext'] and R['local'] == sorted(LOCAL) and R['data_ext'] == C['data_ext'] and R['common'] == C['common']
               and all(n not in [x[0] for x in C['undefined']] for n, _ in NEW_UNDEF[vid])
               and R['undefined'] == sorted(C['undefined'] + NEW_UNDEF[vid]) and not R['other'] and len(names) == len(set(names)))
    return R


def obj_symbols(ob):
    secs = {s['index']: s for s in ob['sections']}
    out = []
    for y in ob['symbols']:
        if y['stab']:
            continue
        s = secs.get(y['sect']) if y['kind'] == 'SECT' else None
        out.append((y['name'], y['kind'], s['sectname'] if s else None, bool(y['ext']), y['value'] - s['addr'] if s else y['value']))
    return out


def manifest_entry(rdir, rel):
    with open(os.path.join(rdir, 'output.manifest')) as f:
        for l in f.read().split('\n'):
            x = l.split()
            if len(x) == 3 and x[2] == rel:
                return x[0], int(x[1])
    return None


def stage_dir(vid):
    return '08_build/runs/tools/m5p883-%s' % vid


def rid(vid):
    return 'm5p883-sparc-%s' % vid


def outname(vid):
    return 'P883_%s__L2_334__kern_proc.o' % vid


# ---- file parts ----
def cmd_stage():
    bw = P.walk(BASE)
    assert bw[SRC] == sha(MAIN)
    for vid in ARMS:
        st = stage_dir(vid)
        assert not os.path.exists(st), st
    man = {}
    for vid in ARMS:
        st = stage_dir(vid)
        shutil.copytree(BASE, st, symlinks=False)
        p = os.path.join(st, SRC)
        n, _ = edit(open(p, encoding='latin1').read(), open(M68K, encoding='latin1').read(), vid)
        with open(p, 'w', encoding='latin1', newline='') as f:
            f.write(n)
        vw = P.walk(st)
        assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
        man[vid] = [bw[SRC], vw[SRC]]
        json.dump(dict(plan=883, variant=vid, base=BASE, stage=st, m68k_overlay=[M68K, sha(M68K)], changed={SRC: man[vid]}),
                  open(st + '.manifest.json', 'w'), indent=1)
        print('stage', st)


def cmd_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    for vid in ARMS:
        u = list(t)
        assert u[u.index('-o') + 1] == 'stage/' + OUT0
        u[u.index('-o') + 1] = 'stage/' + outname(vid)
        p = os.path.join('08_build/runs/tools', rid(vid) + '.cmd')
        assert not os.path.exists(p), p
        with open(p, 'w') as f:
            f.write('# plan 883: SPARC %s; the kern_proc.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (vid, P.CMDS['sparc'], ' '.join(u), outname(vid)))
        print(p)


def compare_one(O, vid, cb):
    import macho_obj
    rdir = os.path.join('08_build/runs', rid(vid))
    for f in ('DONE', 'output.manifest', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
        assert os.path.exists(os.path.join(rdir, f)), f
    assert not os.path.exists(os.path.join(rdir, 'FAILED'))
    assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
    assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == stage_dir(vid)
    assert open(os.path.join(rdir, 'out', '_log', 'status')).read().split() == ['00', '0']
    p = os.path.join(rdir, 'out', outname(vid))
    d = open(p, 'rb').read()
    _, lmap = edit(open(MAIN, encoding='latin1').read(), open(M68K, encoding='latin1').read(), vid)
    S = collections.OrderedDict()
    S['stage_file_sha'] = sha(os.path.join(stage_dir(vid), SRC))
    S['output_manifest_ok'] = manifest_entry(rdir, 'stage/' + outname(vid)) == (sha(p), os.path.getsize(p))
    S['tools_equal_to_control_run'] = open(os.path.join(rdir, 'tools.actual')).read() == open(CTRL_TOOLS).read()
    err = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read()
    S['stderr'] = err.decode('latin1')
    S['stderr_as_expected'] = err == expected_stderr(open(CTRL_ERR, 'rb').read(), lmap)
    ob = macho_obj.parse(d)
    S['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    S['symbols'] = symbol_gate(obj_symbols(cb), obj_symbols(ob), vid)
    _, _, fs = P.functions(p)
    S['function_sizes'] = [[n[0], h - l] for n, l, h in fs]
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    S['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
    S['calls_memset_bzero'] = sorted({ob['symbols'][r['symbolnum']]['name'] for s in ob['sections'] for r in s['relocs']
                                      if not r['scattered'] and r['extern'] and ob['symbols'][r['symbolnum']]['name'] in ('_memset', '_bzero')})
    S['gates_ok'] = (S['output_manifest_ok'] and S['tools_equal_to_control_run'] and S['stderr_as_expected'] and S['symbols']['ok']
                     and len(S['symbols']['text_ext']) == 18 and len(S['symbols']['common']) == 34)
    S['text_data_supported'] = (S['gates_ok'] and S['l1']['reasons'] in ([], BSS_ONLY)
                                and S['placements'].get('__TEXT,__text') == hex(TEXT0) and S['placements'].get('__DATA,__data') is not None
                                and S['sections'] == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN], ['__DATA', '__bss', BSS_LEN]]
                                and S['function_sizes'] == [list(x) for x in ORIG_FUNCS]
                                and all(f['verdict'] != 'DIFF' and f['bytes'] == 0 and f['refs_differ'] == 0 for f in S['functions']))
    S['bss_only_unverified'] = S['text_data_supported'] and S['l1']['reasons'] == BSS_ONLY
    S['supported'] = S['text_data_supported'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
    return p, S


def cmd_compare(out):
    import macho_obj
    O = P.OrigImg('sparc')
    assert sha(CTRL) == CTRL_SHA_FULL and sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    cb = macho_obj.parse(open(CTRL, 'rb').read())
    V, objs = collections.OrderedDict(), {}
    for vid in ARMS:
        p, S = compare_one(O, vid, cb)
        V[vid] = S
        objs[vid] = [p, sha(p)]
    sec = lambda p: [(s['sectname'], open(p, 'rb').read()[s['offset']:s['offset'] + s['size']]) for s in macho_obj.parse(open(p, 'rb').read())['sections']]
    summary = collections.OrderedDict()
    summary['variants'] = V
    summary['supported_text_data'] = [v for v in ARMS if V[v]['text_data_supported']]
    summary['section_bytes_equal'] = {'%s=%s' % (a, b): sec(objs[a][0]) == sec(objs[b][0]) for a, b in (('c01', 'c02'), ('c01', 'c03'), ('c02', 'c03'))}
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=883, runs=[rid(v) for v in ARMS], stages={v: dict(path=stage_dir(v), manifest_sha256=sha(stage_dir(v) + '.manifest.json')) for v in ARMS},
                   m68k_overlay=[M68K, sha(M68K)], main_file=[MAIN, sha(MAIN)], markers=list(MARK), arms=dict(ARMS),
                   objects=dict(objs, control=[CTRL, sha(CTRL)]), control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_kproc.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py',
                                                                  'macho_obj.py')},
                   limits='SPARC only (m68k uses its plan 471 overlay, x86 the 07 main file with the constant template); the control is not '
                          'recompiled (same stage file, same tools); STABS not judged; the arm spellings are inferred from the bytes; the '
                          'memset/bzero choice of the compiler (TARGET_MEM_FUNCTIONS) is not established; __bss placement is not judged here; '
                          'byte agreement is not proof of the original source',
                   summary=summary), open(out, 'w'), indent=1)
    print(json.dumps({v: {k: x for k, x in S.items() if k not in ('functions', 'symbols', 'function_sizes')} for v, S in V.items()}, indent=1))
    print(json.dumps({k: x for k, x in summary.items() if k != 'variants'}, indent=1))


ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p884-cc', '08_build/runs/tools/m3p884-stage', 'V884__L2_334__kern_proc.o'
ADOPT_GATES = '08_build/artifacts/m3p884/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
KEY = OUT0
PROBE_REC = '09_validation/reconstruction/m5-sparc-kproc-20261116.json'
MCLOCK_ADOPT = '09_validation/reconstruction/m5-sparc-mclock-adopt-20261116.json'
PROBE_VID = 'c02'


def changes_884():
    """the recorded OBJECT_MATCH changes after plan 841, in order: plans 848 ... 880 (plan 882 adds no OBJECT_MATCH change)."""
    import m5_sparc_mclock as MC
    return MC.changes_882()


def cbi_884(cbi_882_set, kproc_summary, kproc_key):
    """plan 884: the CODE+BSS_INFERRED set after plan 884: the plan 882 set and kern_proc when the plan 884 record classifies
    it so (and its L1 verdict stays NOT_MATCH)."""
    assert kproc_key not in cbi_882_set
    if kproc_summary['classification'] != 'CODE+BSS_INFERRED':
        return set(cbi_882_set)
    assert kproc_summary['l1']['verdict'] == 'NOT_MATCH'
    return set(cbi_882_set) | {kproc_key}


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 884 (D218): the kern_proc.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
    print(p)


def cmd_adopt_compare(out):
    import zerofill_sparc as Z
    import m5_sparc_minimon as MM
    import m5_sparc_specvn as SV
    import m5_sparc_nfsvn as N
    import m5_sparc_vfsbio as VB
    import m5_sparc_probe2 as Q
    import m5_sparc_mclock as MC
    O = P.OrigImg('sparc')
    rdir = os.path.join('08_build/runs', ADOPT_RUN)
    for f in ('DONE', 'output.manifest', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
        assert os.path.exists(os.path.join(rdir, f)), f
    assert not os.path.exists(os.path.join(rdir, 'FAILED'))
    assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
    assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == ADOPT_STAGE
    assert open(os.path.join(rdir, 'out', '_log', 'status')).read().split() == ['00', '0']
    p = os.path.join(rdir, 'out', ADOPT_OUT)
    pdir = os.path.join('08_build/runs', rid(PROBE_VID))
    probe = os.path.join(pdir, 'out', outname(PROBE_VID))
    S = collections.OrderedDict()
    S['output_manifest_ok'] = manifest_entry(rdir, 'stage/' + ADOPT_OUT) == (sha(p), os.path.getsize(p))
    _, lmap = edit(open(MAIN, encoding='latin1').read(), open(M68K, encoding='latin1').read(), PROBE_VID)
    err = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read()
    S['stderr_equal_to_plan883_c02_run'] = err == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() == expected_stderr(open(CTRL_ERR, 'rb').read(), lmap)
    S['tools_equal_to_plan883_c02_and_control_runs'] = (open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(pdir, 'tools.actual')).read()
                                                    == open(CTRL_TOOLS).read())
    S['file_identical_to_plan883_c02_probe'] = sha(p) == sha(probe)
    S['l1'] = Q.l1(O, p)
    S['l1_bss_only'] = S['l1']['reasons'] == BSS_ONLY and all(f[1] != 'DIFF' for f in S['l1']['not_match_functions'])
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    DATA0 = 0xf010b0d0
    sm = json.load(open(ADOPT_STAGE + '.manifest.json'))
    S['stage_plan'] = sm['plan']
    S['stage_precheck'] = [x['check'] for x in sm['precheck'] if x['ok']]
    S['stage_precheck_ok'] = len(sm['precheck']) == 3 and all(x['ok'] for x in sm['precheck'])
    S['stage_origin'] = {e_[0]: e_[1] for e_ in sm['files']}[SRC]
    S['stage_replaced_count'] = sm['replaced'].count(SRC)
    G = json.load(open(ADOPT_GATES))
    S['gates_plan'] = G['plan']
    S['gates'] = {k: v['ok'] for k, v in G['gates'].items()}
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l.startswith(OVL_FILE + '\t')]
    S['provenance_ok'] = (len(prov) == 1 and len(prov[0]) == 7 and prov[0][1] == 'nextmach+authored' and sha(MAIN) in prov[0][5] and 'D218' in prov[0][5]
                          and prov[0][3].startswith('mk-108.1/bsd/kern_proc.c') and ('file SHA-256 ' + sha(OVL_FILE)) in prov[0][5])
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    # bss: the plan 825 analysis of this one object, then the overlap with the 21 plan 825 candidates, miniMon, nfs_vnodeops and mach_clock
    zr = Z.analyse(O, KEY, p)
    zf = json.load(open(MM.ZEROFILL))
    mrec = json.load(open(MC.MINIMON_ADOPT))['summary']
    nrec = json.load(open(VB.NFSVN_REC))['summary']
    crec = json.load(open(MCLOCK_ADOPT))['summary']
    assert crec['classification'] == 'CODE+BSS_INFERRED'
    others = MC.bss_candidates(zf['objects'], mrec, MM.KEY, nrec, N.KEY) + [tuple(int(x, 16) for x in crec['bss']['candidate']) + (MC.KEY,)]
    assert len(others) == 24 and KEY not in [x[2] for x in others]
    over = MM.overlaps(zr['candidate'], others) if 'candidate' in zr else None
    zr['checks']['no_candidate_overlap'] = over == []
    ok = S['l1_bss_only'] and all(zr['checks'].values()) and not zr['problems']
    single = Z.split_single(ok, zr['negative_check']['detected'], zr['records'])
    concl = Z.conclude(ok, zr['negative_check']['detected'], single)
    S['bss'] = dict(candidate=[hex(x) for x in zr.get('candidate', [])], references=zr['references'], kinds=zr['kinds'], checks=dict(zr['checks']),
                    overlapping=over, neighbours=[[hex(lo), hex(hi), n] for lo, hi, n in sorted(others)
                                                  if 'candidate' in zr and (hi == zr['candidate'][0] or lo == zr['candidate'][1])],
                    negative_check=zr['negative_check'], checks_ok=ok, split_single=single, conclusion=concl)
    S['classification'] = 'CODE+BSS_INFERRED' if concl in ('reference-inferred', 'reference-inferred-single') else None
    # tally
    v = N.apply_changes(MM.verdicts_now(), changes_884())
    cbi = MC.cbi_882(VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, nrec, N.KEY), crec, MC.KEY)
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi_884(cbi, S, KEY), res)
    S['tally'] = dict(before=before, after=after, verdict=S['l1']['verdict'], classification=S['classification'])
    S['expected'] = (S['output_manifest_ok'] and S['stderr_equal_to_plan883_c02_run'] and S['tools_equal_to_plan883_c02_and_control_runs']
                     and S['file_identical_to_plan883_c02_probe'] and S['l1']['verdict'] == 'NOT_MATCH' and S['l1_bss_only']
                     and S['placements'].get('__TEXT,__text') == hex(TEXT0) and S['placements'].get('__DATA,__data') == hex(DATA0)
                     and S['stage_plan'] == 884 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE and S['stage_replaced_count'] == 1
                     and S['gates_plan'] == 884 and sorted(S['gates']) == sorted(SV.GATE_NAMES + ['sparc848', 'sparc850', 'sparc853', 'sparc855', 'sparc857', 'sparc859',
                                                                                                'sparc861', 'sparc863', 'sparc865', 'sparc867', 'sparc870', 'sparc872',
                                                                                                'sparc874', 'sparc876', 'sparc880', 'sparc882'])
                     and all(S['gates'].values()) and S['provenance_ok'] and S['modifications_rows'] == 1
                     and S['bss']['conclusion'] == 'reference-inferred' and not S['bss']['split_single'] and S['bss']['negative_check']['detected']
                     and S['bss']['candidate'] == ['0xf012f1fc', '0xf012f200'] and S['placements'].get('__DATA,__bss') == '0xf012f1fc'
                     and S['classification'] == 'CODE+BSS_INFERRED'
                     and before == dict(OBJECT_MATCH=180, CODE_BSS_INFERRED=24, L1_RESOLVED_MATCH=2, remaining=15, total=221)
                     and after == dict(OBJECT_MATCH=180, CODE_BSS_INFERRED=25, L1_RESOLVED_MATCH=2, remaining=14, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=884, decision='D218', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)},
                   objects=dict(adopted=[p, sha(p)], plan883_c02_probe=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM, MC.MINIMON_ADOPT, MCLOCK_ADOPT,
                                                       '09_validation/reconstruction/m5-sparc-vfsbio-adopt-20261114.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsvn-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsdir-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsinode-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsalloc-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsvfsops-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-tcpin-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-initmain-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-kclock-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-vfsdnlc-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-vmres-adopt-20261115.json', MC.XDRMBUF_ADOPT, VB.NFSVN_REC, PROBE_REC)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_kproc.py', 'stage_sparc.py', 'zerofill_sparc.py', 'm5_sparc_mclock.py', 'm5_sparc_xdrmbuf.py',
                                                                  'm5_sparc_vmres.py', 'm5_sparc_vfsdnlc.py', 'm5_sparc_kclock.py', 'm5_sparc_initmain.py',
                                                                  'm5_sparc_tcpin.py', 'm5_sparc_ufsvfsops.py', 'm5_sparc_ufsalloc.py', 'm5_sparc_ufsinode.py',
                                                                  'm5_sparc_ufsdir.py', 'm5_sparc_ufsvn.py', 'm5_sparc_vfsbio.py', 'm5_sparc_nfsvn.py',
                                                                  'm5_sparc_minimon.py', 'm5_sparc_specvn.py', 'm5_sparc_dsort.py', 'm5_sparc_probe.py',
                                                                  'm5_sparc_probe2.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py')},
                   bss_records=zr['records'],
                   limits='SPARC only (m68k uses its plan 471 overlay with bzero, x86 the 07 main file with the constant template); the L1 '
                          'verdict stays NOT_MATCH, CODE+BSS_INFERRED is a diagnostic classification (plan 825), not OBJECT_MATCH; the memset '
                          'spelling is the D218 choice among byte-equal forms (the plan 883 c03 constructor gives the same bytes); byte '
                          'agreement is not proof of the original source; m68k and x86 not compiled, their stages are shown unchanged by the gates',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: x for k, x in S.items() if k not in ('gates',)}, indent=1))
    assert S['expected']


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    elif a == ['adopt-cmd']:
        cmd_adopt_cmd()
    elif len(a) == 2 and a[0] == 'adopt-compare':
        cmd_adopt_compare(a[1])
    else:
        sys.exit(__doc__)
