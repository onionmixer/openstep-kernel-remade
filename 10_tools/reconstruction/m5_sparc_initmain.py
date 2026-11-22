#!/usr/bin/env python3
"""m5_sparc_initmain.py -- plan 868 (M5-SPARC-51): SPARC probe of bsd/kern/init_main.c.  The SPARC original has the
static classHandler (12 B, no symbol) between task_name and main, calls _kmDisableAnimation right after _pfind in _main,
and allocates the two base registers of the pgrphash / posix_proc_hash clearing loop the other way round.  Variants (fixed
before the run, markers plan 868 (SPARC)):
  r01: classHandler defined after task_name under #if sparc, the end definition under #ifndef sparc, kmDisableAnimation();
       after init_proc = pfind(1); under #if sparc
  r02: r01 + the block-scope declaration static int classHandler(); in main under #ifndef sparc
  r03: r01 + the two loop statements in the other order under #if sparc
  r04: r02 + the r03 loop change
Plan 869 (M5-SPARC-52): the r01 edits plus the loop statements 07 293-294 under #else of an #if sparc arm (markers
plan 869 (SPARC)): s01 chained assignment with cast, s02 the reverse chain, s03 chained without cast (a warning is
expected), s04 comma form with cast, s05 a temporary pointer.
The probe (plans 868-869) leaves 07 unchanged; SPARC only.
Plan 870 (D212): the r01 + s01 text is in 07_kernel/v183.34/sparc/src/bsd/kern/init_main.c (markers plan 870 (SPARC)); run
m3p870-cc compiles it once from m3p870-stage.
  python3 10_tools/reconstruction/m5_sparc_initmain.py adopt-cmd         (08_build/runs/tools/m3p870-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_initmain.py adopt-compare RECORD.json
  python3 10_tools/reconstruction/m5_sparc_initmain.py stage VARIANT     (08_build/runs/tools/m5p868-stage-VARIANT)
  python3 10_tools/reconstruction/m5_sparc_initmain.py cmd VARIANT       (08_build/runs/tools/m5p868-sparc-VARIANT.cmd)
  python3 10_tools/reconstruction/m5_sparc_initmain.py compare RECORD.json
  python3 10_tools/reconstruction/m5_sparc_initmain.py compare869 RECORD.json   (plan 869 variants s01-s05; stage/cmd take sNN)
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P

BASE = '08_build/runs/tools/m3p867-stage'
SRC = 'src/bsd/kern/init_main.c'
MAIN = '07_kernel/' + SRC
OUT0 = 'V815__L2_171__init_main.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_171__init_main.o'
CTRL_SHA_FULL = 'c4ec6d99217afa9c2778f888682ddbec5fd7e281de59c809d0e7103baa41b17e'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p815-cc/out/_log/332.err'
VARIANTS = ('r01', 'r02', 'r03', 'r04')
TAG = 'plan 868 (SPARC)'
IF_CH = '#if\tsparc\t/* plan 868 (SPARC): classHandler defined before main (SPARC original order) */'
IFN_DECL = '#ifndef\tsparc\t/* plan 868 (SPARC): classHandler already defined before main */'
IF_LOOP = '#if\tsparc\t/* plan 868 (SPARC) begin: posix_proc_hash cleared first */'
ELSE = '#else\t/* plan 868 (SPARC) end */'
IF_KM = '#if\tsparc\t/* plan 868 (SPARC): original _main calls _kmDisableAnimation after _pfind (D024) */'
IFN_END = '#ifndef\tsparc\t/* plan 868 (SPARC): defined before main */'
ENDIF = '#endif\t/* plan 868 (SPARC) */'
CH_BODY = ['static int', 'classHandler()', '{', '\treturn (0);', '}']
ANCH = {217: 'void task_name(s)', 225: '}', 226: '', 251: '\tstatic int\tclassHandler();', 292: '\tfor (i = 0; i < 64; i++) {',
        293: '\t\tpgrphash[i] = 0;', 294: '\t\tposix_proc_hash[i] = 0;', 295: '\t}', 407: '\tinit_proc = pfind(1);\t\t\t/* now that it is set */',
        539: '/*', 540: ' * plan 232 (authored, D024; original 0x10307c, no symbol): the', 543: 'static int', 544: 'classHandler()', 545: '{',
        546: '\treturn (0);', 547: '}'}
MAIN_LINES = 547
NEW_LINES = {'r01': 559, 'r02': 561, 'r03': 564, 'r04': 566}
TEXT0, TEXT_LEN, DATA0, DATA_LEN = 0xf000915c, 1996, 0xf010a7d0, 53
ORIG_FUNCS = [('_task_name', 56), ('_classHandler', 12), ('_main', 1232), ('_init_task', 64), ('_lightning_bolt', 108), ('_bhinit', 56),
              ('_binit', 364), ('_cinit', 104)]
NEW_UNDEF = [('_kmDisableAnimation', True)]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


V869 = ('s01', 's02', 's03', 's04', 's05')
IF869 = '#if\tsparc\t/* plan 869 (SPARC) begin: hash clearing as in the SPARC original */'
ELSE869 = '#else\t/* plan 869 (SPARC) end */'
ENDIF869 = '#endif\t/* plan 869 (SPARC) */'
ARM869 = {'s01': ['\t\tposix_proc_hash[i] = (struct posix_proc *)(pgrphash[i] = 0);'],
          's02': ['\t\tpgrphash[i] = (struct pgrp *)(posix_proc_hash[i] = 0);'],
          's03': ['\t\tposix_proc_hash[i] = pgrphash[i] = 0;'],
          's04': ['\t\tposix_proc_hash[i] = (struct posix_proc *)(pgrphash[i] = 0, 0);'],
          's05': ['\t\t{', '\t\t\tregister struct posix_proc **pp = &posix_proc_hash[i];', '\t\t\tpgrphash[i] = 0;', '\t\t\t*pp = 0;', '\t\t}']}
NEW_LINES_869 = {'s01': 563, 's02': 563, 's03': 563, 's04': 563, 's05': 567}


def plan_of(v):
    return 869 if v in V869 else 868


def stage_dir(v):
    return '08_build/runs/tools/m5p%d-stage-%s' % (plan_of(v), v)


def rid(v):
    return 'm5p%d-sparc-%s' % (plan_of(v), v)


def outname(v):
    return 'P%d%s__L2_171__init_main.o' % (plan_of(v), v)


# ---- pure parts (tested by test_m5_sparc_initmain.py) ----
def edit(text, v):
    """the variant text from the 07 main file text; every anchor is checked; the tag only on the marker lines."""
    assert v in VARIANTS, v
    L = text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '', 'lines'
    assert all(L[k - 1] == s for k, s in ANCH.items()), 'anchors'
    assert 'plan 868' not in text and 'sparc' not in text and sum('classHandler' in l for l in L) == 3 and sum('kmDisableAnimation' in l for l in L) == 0
    N = list(L)                                             # edits from the bottom up, so the 07 line numbers stay valid
    N = N[:538] + [IFN_END] + N[538:547] + [ENDIF] + N[547:]                       # 539-547 under #ifndef sparc
    N = N[:407] + [IF_KM, '\tkmDisableAnimation();', ENDIF] + N[407:]             # after 407
    if v in ('r03', 'r04'):
        N = N[:292] + [IF_LOOP, '\t\tposix_proc_hash[i] = 0;', '\t\tpgrphash[i] = 0;', ELSE] + N[292:294] + [ENDIF] + N[294:]
    if v in ('r02', 'r04'):
        N = N[:250] + [IFN_DECL] + N[250:251] + [ENDIF] + N[251:]
    N = N[:226] + [IF_CH] + CH_BODY + [ENDIF] + N[226:]                           # after 226 (the blank line after task_name)
    assert len(N) == NEW_LINES[v] + 1 and all(TAG in l for l in N if 'plan 868' in l)
    assert all(l in (IF_CH, IFN_DECL, IF_LOOP, ELSE, IF_KM, IFN_END, ENDIF) for l in N if 'plan 868' in l)
    return '\n'.join(N)


def edit869(text, v):
    """plan 869: the r01 text with the two loop statements (07 293-294) under #else of the #if sparc arm ARM869[v]."""
    assert v in V869, v
    N = edit(text, 'r01').split('\n')
    k = [i for i, l in enumerate(N) if l == '\t\tpgrphash[i] = 0;']
    assert len(k) == 1 and N[k[0] + 1] == '\t\tposix_proc_hash[i] = 0;' and N[k[0] - 1] == '\tfor (i = 0; i < 64; i++) {' and N[k[0] + 2] == '\t}'
    k = k[0]
    N = N[:k] + [IF869] + ARM869[v] + [ELSE869] + N[k:k + 2] + [ENDIF869] + N[k + 2:]
    assert len(N) == NEW_LINES_869[v] + 1 and [l for l in N if 'plan 869' in l] == [IF869, ELSE869, ENDIF869]
    return '\n'.join(N)


def arm869(text):
    """the lines of the plan 869 SPARC arm of a text (between IF869 and ELSE869)."""
    N = text.split('\n')
    return N[N.index(IF869) + 1:N.index(ELSE869)]


def unedit869(text):
    """inverse of edit869: drop the plan 869 arm and markers, then unedit (plan 868)."""
    N = text.split('\n')
    assert [l for l in N if 'plan 869' in l] == [IF869, ELSE869, ENDIF869]
    i, e, j = N.index(IF869), N.index(ELSE869), N.index(ENDIF869)
    assert i < e < j
    return unedit('\n'.join(N[:i] + N[e + 1:j] + N[j + 1:]))


def edit_any(text, v):
    return edit869(text, v) if v in V869 else edit(text, v)


def unedit(text):
    """inverse of edit: drop each #if sparc arm (to its #else or #endif), the #else and #endif markers, and the #ifndef
    sparc markers keeping their content."""
    out, mode = [], None
    for l in text.split('\n'):
        if l in (IF_CH, IF_LOOP, IF_KM):
            assert mode is None
            mode = 'arm'
        elif l in (IFN_DECL, IFN_END):
            assert mode is None
            mode = 'keep'
        elif l == ELSE:
            assert mode == 'arm'
            mode = 'keep'
        elif l == ENDIF:
            assert mode is not None
            mode = None
        else:
            assert 'plan 868' not in l
            if mode != 'arm':
                out.append(l)
    assert mode is None
    return '\n'.join(out)


def symbol_gate(ctrl, new):
    """ctrl, new: [(name, kind, section or None, ext, value)].  Text names and binding, external data names and offsets,
    COMMON names and sizes as in the control; no local data; undefined (name, binding) = the control's + NEW_UNDEF;
    sections only __text/__data; no duplicate names."""
    def pick(s):
        return dict(text=sorted((n, e) for n, k, ss, e, v in s if k == 'SECT' and ss == '__text'),
                    data_ext=sorted((n, v) for n, k, ss, e, v in s if k == 'SECT' and ss == '__data' and e),
                    data_local=sorted((n, v) for n, k, ss, e, v in s if k == 'SECT' and ss == '__data' and not e),
                    common=sorted((n, e, v) for n, k, ss, e, v in s if k == 'COMMON'),
                    undefined=sorted((n, e) for n, k, ss, e, v in s if k == 'UNDF'),
                    other=sorted({(k, ss) for n, k, ss, e, v in s if k not in ('SECT', 'COMMON', 'UNDF') or (k == 'SECT' and ss not in ('__text', '__data'))}))
    R, C = pick(new), pick(ctrl)
    names = [n for n, *_ in new]
    R['ok'] = (all(R[k] == C[k] for k in ('text', 'data_ext', 'common')) and not R['data_local'] and not C['data_local']
               and not (set(NEW_UNDEF) & set(C['undefined'])) and R['undefined'] == sorted(C['undefined'] + NEW_UNDEF)
               and not R['other'] and len(names) == len(set(names)))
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
    for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
        f = l.split()
        if len(f) == 3 and f[2] == rel:
            return f[0], int(f[1])
    return None


# ---- file parts ----
def cmd_stage(v):
    st = stage_dir(v)
    assert not os.path.exists(st)
    bw = P.walk(BASE)
    assert bw[SRC] == sha(MAIN)
    shutil.copytree(BASE, st, symlinks=False)
    p = os.path.join(st, SRC)
    n = edit_any(open(p, encoding='latin1').read(), v)
    with open(p, 'w', encoding='latin1', newline='') as f:
        f.write(n)
    vw = P.walk(st)
    assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
    json.dump(dict(plan=plan_of(v), variant=v, base=BASE, stage=st, changed={SRC: [bw[SRC], vw[SRC]]}), open(st + '.manifest.json', 'w'), indent=1)
    print('stage', st)


def cmd_cmd(v):
    assert v in VARIANTS or v in V869
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + outname(v)
    p = os.path.join('08_build/runs/tools', rid(v) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan %d %s: the init_main.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (plan_of(v), v, P.CMDS['sparc'], ' '.join(u), outname(v)))
    print(p)


def compare_one(O, v):
    import macho_obj
    rdir = os.path.join('08_build/runs', rid(v))
    for f in ('DONE', 'output.manifest', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
        assert os.path.exists(os.path.join(rdir, f)), (v, f)
    assert not os.path.exists(os.path.join(rdir, 'FAILED'))
    assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
    assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == stage_dir(v)
    assert open(os.path.join(rdir, 'out', '_log', 'status')).read().split() == ['00', '0']
    p = os.path.join(rdir, 'out', outname(v))
    d = open(p, 'rb').read()
    S = collections.OrderedDict()
    S['object'] = [p, sha(p)]
    S['output_manifest_ok'] = manifest_entry(rdir, 'stage/' + outname(v)) == (sha(p), os.path.getsize(p))
    S['tools_equal_to_control_run'] = open(os.path.join(rdir, 'tools.actual')).read() == open(CTRL_TOOLS).read()
    err = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read()
    S['stderr'] = err.decode('latin1')
    S['stderr_equal_to_control'] = err == open(CTRL_ERR, 'rb').read() == b''
    ob, cb = macho_obj.parse(d), macho_obj.parse(open(CTRL, 'rb').read())
    S['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    S['symbols'] = symbol_gate(obj_symbols(cb), obj_symbols(ob))
    _, _, fs = P.functions(p)
    S['function_sizes'] = [[n[0], h - l] for n, l, h in fs]
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    S['placements'] = {k: (hex(v_) if v_ is not None else None) for k, v_ in c['placements'].items()}
    S['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
    S['gates_ok'] = (S['output_manifest_ok'] and S['tools_equal_to_control_run'] and S['stderr_equal_to_control'] and S['symbols']['ok']
                     and len(S['symbols']['text']) == 8 and len(S['symbols']['data_ext']) == 5 and len(S['symbols']['common']) == 43
                     and len(S['symbols']['undefined']) == 79)
    S['supported'] = (S['gates_ok'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                      and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                      and S['sections'] == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN]]
                      and S['function_sizes'] == [list(x) for x in ORIG_FUNCS])
    return S


def cmd_compare(out):
    O = P.OrigImg('sparc')
    R = collections.OrderedDict()
    R['control_sha_ok'] = sha(CTRL) == CTRL_SHA_FULL
    R['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    R['variants'] = {v: compare_one(O, v) for v in VARIANTS}
    R['supported'] = [v for v in VARIANTS if R['control_sha_ok'] and R['image_sha_ok'] and R['variants'][v]['supported']]
    sup = R['supported']
    R['supported_objects_identical'] = len({R['variants'][v]['object'][1] for v in sup}) <= 1
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=868, runs={v: rid(v) for v in VARIANTS},
                   stages={v: dict(path=stage_dir(v), manifest_sha256=sha(stage_dir(v) + '.manifest.json')) for v in VARIANTS},
                   markers=[IF_CH, IFN_DECL, IF_LOOP, ELSE, IF_KM, IFN_END, ENDIF],
                   control=[CTRL, sha(CTRL)], control_stderr=[CTRL_ERR, sha(CTRL_ERR)], image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_initmain.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py',
                                                                  'macho_obj.py')},
                   limits='SPARC only (m68k uses its plan 454 overlay, x86 its own original); the control is not recompiled (plan 868.1: same 114 '
                          'dependencies, same tools); STABS not judged; the source spelling and place are inferred (classHandler place from the '
                          'function order, the kmDisableAnimation call from the call words); x86 -O3 deferral not tested; _kmDisableAnimation '
                          'becomes an undefined symbol with no SPARC defining object yet; byte agreement is not proof of the original source',
                   summary=R), open(out, 'w'), indent=1)
    print(json.dumps({v: {k: x for k, x in s.items() if k not in ('functions', 'symbols')} for v, s in R['variants'].items()}, indent=1))
    print('supported', sup, 'identical', R['supported_objects_identical'])


def loop_diag(p):
    """plan 869: in _main, the order of the sethi/or relocations of _pgrphash / _posix_proc_hash (the base register each
    or writes) and the clearing stores st %g0,[%o2+%oN] in order, with the array whose register each store uses."""
    import macho_obj
    d = open(p, 'rb').read()
    ob = macho_obj.parse(d)
    _, ts, fs = P.functions(p)
    lo, hi = [(l, h) for n, l, h in fs if n[0] == '_main'][0]
    w = lambda k: int.from_bytes(d[ts['offset'] + k:ts['offset'] + k + 4], 'big')
    loads, reg = [], {}
    for r in sorted((r for r in ts['relocs'] if not r['scattered'] and r['extern'] and lo <= r['address'] < hi), key=lambda r: r['address']):
        nm = ob['symbols'][r['symbolnum']]['name']
        if nm in ('_pgrphash', '_posix_proc_hash'):
            x = w(r['address'])
            loads.append([r['address'] - lo, nm, r['type'], (x >> 25) & 31])
            if r['type'] == 3:                      # the LO10 or writes the base register
                reg[(x >> 25) & 31] = nm
    stores = [[k - lo, hex(w(k)), reg.get(w(k) & 31)] for k in range(lo, hi, 4) if (w(k) & 0xffffffe0) == 0xc0228000]
    return dict(loads=loads, stores=stores)


def cmd_compare869(out):
    O = P.OrigImg('sparc')
    R = collections.OrderedDict()
    R['control_sha_ok'] = sha(CTRL) == CTRL_SHA_FULL
    R['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    R['variants'] = collections.OrderedDict()
    for v in V869:
        S = compare_one(O, v)
        S['arm'] = arm869(open(os.path.join(stage_dir(v), SRC), encoding='latin1').read())
        S['loop'] = loop_diag(S['object'][0])
        R['variants'][v] = S
    R['supported'] = [v for v in V869 if R['control_sha_ok'] and R['image_sha_ok'] and R['variants'][v]['supported']]
    R['supported_objects_identical'] = len({R['variants'][v]['object'][1] for v in R['supported']}) <= 1
    R['original_loop'] = 'posix_proc_hash address first (%o4), pgrphash second (%o1); stores pgrphash then posix_proc_hash (plan 869.1)'
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=869, runs={v: rid(v) for v in V869},
                   stages={v: dict(path=stage_dir(v), manifest_sha256=sha(stage_dir(v) + '.manifest.json')) for v in V869},
                   markers=[IF869, ELSE869, ENDIF869], arms=ARM869,
                   control=[CTRL, sha(CTRL)], control_stderr=[CTRL_ERR, sha(CTRL_ERR)], image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_initmain.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py',
                                                                  'macho_obj.py')},
                   limits='SPARC only; the r01 edits of plan 868 are the base; the loop source forms are inferred from the bytes (chained '
                          'assignment order from the GCC 2.7.2.3 expand_assignment reading, not NeXT cc source); STABS not judged; byte '
                          'agreement is not proof of the original source; a variant with a compiler warning is not supported',
                   summary=R), open(out, 'w'), indent=1)
    print(json.dumps({v: {k: x for k, x in s.items() if k not in ('functions', 'symbols')} for v, s in R['variants'].items()}, indent=1))
    print('supported', R['supported'], 'identical', R['supported_objects_identical'])


ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p870-cc', '08_build/runs/tools/m3p870-stage', 'V870__L2_171__init_main.o'
ADOPT_GATES = '08_build/artifacts/m3p870/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
KEY = OUT0
PROBE_V = 's01'                                         # D212
PROBE_RECS = ('09_validation/reconstruction/m5-sparc-initmain-20261115.json', '09_validation/reconstruction/m5-sparc-initmain-869-20261115.json')
TCPIN_ADOPT = '09_validation/reconstruction/m5-sparc-tcpin-adopt-20261115.json'


def changes_870():
    """the recorded OBJECT_MATCH changes after plan 841, in order: plans 848, 850, 855, 857, 859, 861, 863 (D208), 865 and 867."""
    import m5_sparc_tcpin as TI
    return TI.changes_867() + [json.load(open(TCPIN_ADOPT))['summary']['object_match']['changed']]


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 870 (D212): the init_main.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
    print(p)


def cmd_adopt_compare(out):
    import m5_sparc_minimon as MM
    import m5_sparc_specvn as SV
    import m5_sparc_nfsvn as N
    import m5_sparc_vfsbio as VB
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
    pdir = os.path.join('08_build/runs', rid(PROBE_V))
    probe = os.path.join(pdir, 'out', outname(PROBE_V))
    S = collections.OrderedDict()
    S['output_manifest_ok'] = manifest_entry(rdir, 'stage/' + ADOPT_OUT) == (sha(p), os.path.getsize(p))
    S['stderr_equal_to_plan869_run'] = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read() == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() == b''
    S['tools_equal_to_plan869_and_control_runs'] = (open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(pdir, 'tools.actual')).read()
                                                    == open(CTRL_TOOLS).read())
    S['file_identical_to_plan869_probe'] = sha(p) == sha(probe)
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    sm = json.load(open(ADOPT_STAGE + '.manifest.json'))
    S['stage_plan'] = sm['plan']
    S['stage_precheck'] = [x['check'] for x in sm['precheck'] if x['ok']]
    S['stage_precheck_ok'] = len(sm['precheck']) == 3 and all(x['ok'] for x in sm['precheck'])
    S['stage_origin'] = {e_[0]: e_[1] for e_ in sm['files']}[SRC]
    G = json.load(open(ADOPT_GATES))
    S['gates_plan'] = G['plan']
    S['gates'] = {k: v['ok'] for k, v in G['gates'].items()}
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l.startswith(OVL_FILE + '\t')]
    S['provenance_ok'] = (len(prov) == 1 and len(prov[0]) == 7 and prov[0][1] == 'nextmach+derived' and sha(MAIN) in prov[0][2] and 'D212' in prov[0][2]
                          and ('file SHA-256 ' + sha(OVL_FILE)) in prov[0][5])
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    v = N.apply_changes(MM.verdicts_now(), changes_870())
    zf = json.load(open(MM.ZEROFILL))
    cbi = VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, json.load(open(VB.NFSVN_REC))['summary'], N.KEY)
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi, res)
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['l1']['verdict']]})
    S['expected'] = (S['output_manifest_ok'] and S['stderr_equal_to_plan869_run'] and S['tools_equal_to_plan869_and_control_runs']
                     and S['file_identical_to_plan869_probe'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                     and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                     and S['stage_plan'] == 870 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE
                     and S['gates_plan'] == 870 and sorted(S['gates']) == sorted(SV.GATE_NAMES + ['sparc848', 'sparc850', 'sparc853', 'sparc855', 'sparc857', 'sparc859',
                                                                                                'sparc861', 'sparc863', 'sparc865', 'sparc867'])
                     and all(S['gates'].values()) and S['provenance_ok'] and S['modifications_rows'] == 1
                     and before == dict(OBJECT_MATCH=175, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=21, total=221)
                     and after == dict(OBJECT_MATCH=176, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=20, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=870, decision='D212', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)},
                   objects=dict(adopted=[p, sha(p)], plan869_probe=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM,
                                                       '09_validation/reconstruction/m5-sparc-vfsbio-adopt-20261114.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsvn-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsdir-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsinode-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsalloc-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsvfsops-adopt-20261115.json', TCPIN_ADOPT, VB.NFSVN_REC) + PROBE_RECS},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_initmain.py', 'stage_sparc.py', 'm5_sparc_tcpin.py', 'm5_sparc_ufsvfsops.py',
                                                                  'm5_sparc_ufsalloc.py', 'm5_sparc_ufsinode.py', 'm5_sparc_ufsdir.py', 'm5_sparc_ufsvn.py',
                                                                  'm5_sparc_vfsbio.py', 'm5_sparc_nfsvn.py', 'm5_sparc_minimon.py', 'm5_sparc_specvn.py',
                                                                  'm5_sparc_dsort.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py')},
                   limits='SPARC only (m68k uses its plan 454 overlay, x86 its own original); byte agreement is not proof of the original source '
                          'spelling (classHandler place, kmDisableAnimation call and the loop form are inferred from the bytes; the loop spelling '
                          's01 is the D212 choice among equal-code forms); new undefined _kmDisableAnimation is a SPARC link obligation; '
                          'CODE+BSS_INFERRED is a diagnostic classification; m68k and x86 not compiled, their stages are shown unchanged by the gates',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: x for k, x in S.items() if k != 'gates'}, indent=1))
    assert S['expected']


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'stage':
        cmd_stage(a[1])
    elif len(a) == 2 and a[0] == 'cmd':
        cmd_cmd(a[1])
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    elif len(a) == 2 and a[0] == 'compare869':
        cmd_compare869(a[1])
    elif a == ['adopt-cmd']:
        cmd_adopt_cmd()
    elif len(a) == 2 and a[0] == 'adopt-compare':
        cmd_adopt_compare(a[1])
    else:
        sys.exit(__doc__)
