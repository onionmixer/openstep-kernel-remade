#!/usr/bin/env python3
"""m5_sparc_vfsdnlc.py -- plan 873 (M5-SPARC-56): SPARC probe of bsd/kern/vfs_dnlc.c with the four queue helpers
(insque2, remque2, nc_insque, nc_remque) static inline, as the m68k overlay of plan 462 and the plan 794 diagnostic:
d01 = the plan 462 marker groups at 07 lines 55, 71, 82, 92 with #if sparc / plan 873 (SPARC).  The SPARC original has
the helpers inlined (11 functions, 2304 B).  The probe (plan 873) leaves 07 unchanged; SPARC only.
Plan 874 (D214): the d01 text is in 07_kernel/v183.34/sparc/src/bsd/kern/vfs_dnlc.c (markers plan 874 (SPARC)); run m3p874-cc
compiles it once from m3p874-stage.
  python3 10_tools/reconstruction/m5_sparc_vfsdnlc.py adopt-cmd         (08_build/runs/tools/m3p874-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_vfsdnlc.py adopt-compare RECORD.json
  python3 10_tools/reconstruction/m5_sparc_vfsdnlc.py stage          (08_build/runs/tools/m5p873-stage)
  python3 10_tools/reconstruction/m5_sparc_vfsdnlc.py cmd            (08_build/runs/tools/m5p873-sparc-1.cmd)
  python3 10_tools/reconstruction/m5_sparc_vfsdnlc.py compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P

BASE = '08_build/runs/tools/m3p872-stage'
STAGE = '08_build/runs/tools/m5p873-stage'
SRC = 'src/bsd/kern/vfs_dnlc.c'
MAIN = '07_kernel/' + SRC
M68K = '07_kernel/v183.34/m68k/' + SRC
OUT0 = 'V815__L2_130__vfs_dnlc.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_130__vfs_dnlc.o'
CTRL_SHA_FULL = 'e75f23f51173be7f956d0cd89eaec8e8cfab20bc7b4a92fea6542f70032cd569'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p832-cc/out/_log/68.err'
P794_INL = '08_build/runs/m0p794-d1/out/inl_V2__vfs_dnlc.o'
RID, OUT = 'm5p873-sparc-1', 'P873__L2_130__vfs_dnlc.o'
STATIC_LINES = [55, 71, 82, 92]                       # 07 lines holding 'static' before the four helpers
HELPERS = {56: 'insque2(ncp2, ncp1)', 72: 'remque2(ncp)', 83: 'nc_insque(e, p)', 93: 'nc_remque(e)'}
M68K_MARK = ('#if\tm68k\t/* plan 462 (m68k) begin: queue helper inlined in the m68k original (-O2) */', '#else\t/* plan 462 (m68k) end */',
             '#endif\t/* plan 462 (m68k) */')
SPARC_MARK = ('#if\tsparc\t/* plan 873 (SPARC) begin: queue helper inlined in the SPARC original (-O2) */', '#else\t/* plan 873 (SPARC) end */',
              '#endif\t/* plan 873 (SPARC) */')
MAIN_LINES, NEW_LINES = 506, 522
TEXT0, TEXT_LEN, DATA0, DATA_LEN = 0xf00256b4, 2304, 0xf010c090, 28
ORIG_FUNCS = [('_dnlc_init', 168), ('_dnlc_enter', 588), ('_dnlc_lookupSymLink', 88), ('_dnlc_enterSymLink', 224), ('_dnlc_lookup', 328),
              ('_dnlc_remove', 112), ('_dnlc_purge', 140), ('_dnlc_purge_vp', 120), ('_dnlc_purge1', 92), ('_dnlc_rm', 200), ('_dnlc_search', 244)]
LOCAL_TEXT = [('_dnlc_rm', 1860), ('_dnlc_search', 2060)]   # (name, offset) of the two non-external text symbols (plan 873.5)
GONE_LOCAL = ['_insque2', '_remque2', '_nc_insque', '_nc_remque']


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_vfsdnlc.py) ----
def groups(main_text, mark):
    """the 07 main text with each STATIC_LINES 'static' put under #else of an #if arm holding 'static inline' (marker texts mark)."""
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '', 'lines'
    assert all(L[k - 1] == 'static' for k in STATIC_LINES) and all(L[k - 1] == v for k, v in HELPERS.items()), 'anchors'
    for k in reversed(STATIC_LINES):
        L = L[:k - 1] + [mark[0], 'static inline', mark[1], 'static', mark[2]] + L[k:]
    return '\n'.join(L)


def edit(main_text, m68k_text):
    """d01: asserts that the m68k overlay is exactly the 07 main file with the plan 462 groups, then the same groups for SPARC."""
    assert 'm68k' not in main_text and 'sparc' not in main_text and 'plan 873' not in main_text
    assert groups(main_text, M68K_MARK) == m68k_text, 'the m68k overlay is not the 07 main file with the plan 462 groups'
    t = groups(main_text, SPARC_MARK)
    assert len(t.split('\n')) == NEW_LINES + 1 and 'm68k' not in t and t.count('plan 873 (SPARC)') == 12
    return t


def unedit(text):
    """inverse of edit: drop each #if sparc arm and the three marker lines."""
    out, mode = [], None
    for l in text.split('\n'):
        if l == SPARC_MARK[0]:
            assert mode is None
            mode = 'arm'
        elif l == SPARC_MARK[1]:
            assert mode == 'arm'
            mode = 'keep'
        elif l == SPARC_MARK[2]:
            assert mode == 'keep'
            mode = None
        else:
            assert 'plan 873' not in l
            if mode != 'arm':
                out.append(l)
    assert mode is None
    return '\n'.join(out)


def symbol_gate(ctrl, new):
    """external text names and binding as in the control; the non-external text symbols exactly LOCAL_TEXT (name and offset;
    the four helpers gone); external data names and offsets, COMMON names and sizes, undefined names and binding as in the
    control; no local data; sections only __text/__data; no duplicate names."""
    def pick(s):
        return dict(text_ext=sorted(n for n, k, ss, e, v in s if k == 'SECT' and ss == '__text' and e),
                    text_local=sorted((n, v) for n, k, ss, e, v in s if k == 'SECT' and ss == '__text' and not e),
                    data_ext=sorted((n, v) for n, k, ss, e, v in s if k == 'SECT' and ss == '__data' and e),
                    data_local=sorted((n, v) for n, k, ss, e, v in s if k == 'SECT' and ss == '__data' and not e),
                    common=sorted((n, e, v) for n, k, ss, e, v in s if k == 'COMMON'),
                    undefined=sorted((n, e) for n, k, ss, e, v in s if k == 'UNDF'),
                    other=sorted({(k, ss) for n, k, ss, e, v in s if k not in ('SECT', 'COMMON', 'UNDF') or (k == 'SECT' and ss not in ('__text', '__data'))}))
    R, C = pick(new), pick(ctrl)
    names = [n for n, *_ in new]
    R['ok'] = (R['text_ext'] == C['text_ext'] and R['text_local'] == sorted(LOCAL_TEXT)
               and sorted(n for n, _ in C['text_local']) == sorted(GONE_LOCAL + [n for n, _ in LOCAL_TEXT])
               and R['data_ext'] == C['data_ext'] and not R['data_local'] and not C['data_local']
               and R['common'] == C['common'] and R['undefined'] == C['undefined'] and not R['other'] and len(names) == len(set(names)))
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
def cmd_stage():
    assert not os.path.exists(STAGE)
    bw = P.walk(BASE)
    assert bw[SRC] == sha(MAIN)
    shutil.copytree(BASE, STAGE, symlinks=False)
    p = os.path.join(STAGE, SRC)
    n = edit(open(p, encoding='latin1').read(), open(M68K, encoding='latin1').read())
    with open(p, 'w', encoding='latin1', newline='') as f:
        f.write(n)
    vw = P.walk(STAGE)
    assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
    json.dump(dict(plan=873, base=BASE, stage=STAGE, m68k_overlay=[M68K, sha(M68K)], changed={SRC: [bw[SRC], vw[SRC]]}),
              open(STAGE + '.manifest.json', 'w'), indent=1)
    print('stage', STAGE)


def cmd_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + OUT
    p = os.path.join('08_build/runs/tools', RID + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 873: the vfs_dnlc.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), OUT))
    print(p)


def cmd_compare(out):
    import macho_obj
    O = P.OrigImg('sparc')
    rdir = os.path.join('08_build/runs', RID)
    for f in ('DONE', 'output.manifest', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
        assert os.path.exists(os.path.join(rdir, f)), f
    assert not os.path.exists(os.path.join(rdir, 'FAILED'))
    assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
    assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == STAGE
    assert open(os.path.join(rdir, 'out', '_log', 'status')).read().split() == ['00', '0']
    p = os.path.join(rdir, 'out', OUT)
    d = open(p, 'rb').read()
    S = collections.OrderedDict()
    S['control_sha_ok'] = sha(CTRL) == CTRL_SHA_FULL
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['output_manifest_ok'] = manifest_entry(rdir, 'stage/' + OUT) == (sha(p), os.path.getsize(p))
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
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    S['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
    pi = macho_obj.parse(open(P794_INL, 'rb').read())
    sec = lambda o_, dd: [(s['sectname'], dd[s['offset']:s['offset'] + s['size']]) for s in o_['sections']]
    S['p794_inl_V2_section_bytes_equal'] = sec(ob, d) == sec(pi, open(P794_INL, 'rb').read())     # diagnostic only (plan 873.2)
    S['gates_ok'] = (S['control_sha_ok'] and S['image_sha_ok'] and S['output_manifest_ok'] and S['tools_equal_to_control_run'] and S['stderr_equal_to_control']
                     and S['symbols']['ok'] and len(S['symbols']['text_ext']) == 9 and len(S['symbols']['common']) == 5 and len(S['symbols']['undefined']) == 8)
    S['supported'] = (S['gates_ok'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                      and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                      and S['sections'] == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN]]
                      and S['function_sizes'] == [list(x) for x in ORIG_FUNCS])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=873, run=RID, stage=dict(path=STAGE, manifest_sha256=sha(STAGE + '.manifest.json')),
                   m68k_overlay=[M68K, sha(M68K)], main_file=[MAIN, sha(MAIN)], markers=list(SPARC_MARK),
                   objects=dict(probe=[p, sha(p)], control=[CTRL, sha(CTRL)], p794_inl_V2=[P794_INL, sha(P794_INL)]), control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_vfsdnlc.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py',
                                                                  'macho_obj.py')},
                   limits='SPARC only (m68k uses its plan 462 overlay, x86 the 07 main file with -O3); the control is not recompiled (plan 873.1: '
                          'same 45 dependencies, same tools); STABS not judged; the inline spelling is inferred (plans 462, 794); byte agreement is '
                          'not proof of the original source',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: v for k, v in S.items() if k not in ('functions', 'symbols')}, indent=1))


ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p874-cc', '08_build/runs/tools/m3p874-stage', 'V874__L2_130__vfs_dnlc.o'
ADOPT_GATES = '08_build/artifacts/m3p874/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
KEY = OUT0
PROBE_REC = '09_validation/reconstruction/m5-sparc-vfsdnlc-20261115.json'
KCLOCK_ADOPT = '09_validation/reconstruction/m5-sparc-kclock-adopt-20261115.json'


def changes_874():
    """the recorded OBJECT_MATCH changes after plan 841, in order: plans 848 ... 870 and 872."""
    import m5_sparc_kclock as KC
    return KC.changes_872() + [json.load(open(KCLOCK_ADOPT))['summary']['object_match']['changed']]


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 874 (D214): the vfs_dnlc.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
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
    pdir = os.path.join('08_build/runs', RID)
    probe = os.path.join(pdir, 'out', OUT)
    S = collections.OrderedDict()
    S['output_manifest_ok'] = manifest_entry(rdir, 'stage/' + ADOPT_OUT) == (sha(p), os.path.getsize(p))
    S['stderr_equal_to_plan873_run'] = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read() == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() == b''
    S['tools_equal_to_plan873_and_control_runs'] = (open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(pdir, 'tools.actual')).read()
                                                    == open(CTRL_TOOLS).read())
    S['file_identical_to_plan873_probe'] = sha(p) == sha(probe)
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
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
    S['provenance_ok'] = (len(prov) == 1 and len(prov[0]) == 7 and prov[0][1] == 'nextmach' and sha(MAIN) in prov[0][2] and 'D214' in prov[0][2]
                          and ('file SHA-256 ' + sha(OVL_FILE)) in prov[0][5])
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    v = N.apply_changes(MM.verdicts_now(), changes_874())
    zf = json.load(open(MM.ZEROFILL))
    cbi = VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, json.load(open(VB.NFSVN_REC))['summary'], N.KEY)
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi, res)
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['l1']['verdict']]})
    S['expected'] = (S['output_manifest_ok'] and S['stderr_equal_to_plan873_run'] and S['tools_equal_to_plan873_and_control_runs']
                     and S['file_identical_to_plan873_probe'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                     and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                     and S['stage_plan'] == 874 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE and S['stage_replaced_count'] == 1
                     and S['gates_plan'] == 874 and sorted(S['gates']) == sorted(SV.GATE_NAMES + ['sparc848', 'sparc850', 'sparc853', 'sparc855', 'sparc857', 'sparc859',
                                                                                                'sparc861', 'sparc863', 'sparc865', 'sparc867', 'sparc870', 'sparc872'])
                     and all(S['gates'].values()) and S['provenance_ok'] and S['modifications_rows'] == 1
                     and before == dict(OBJECT_MATCH=177, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=19, total=221)
                     and after == dict(OBJECT_MATCH=178, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=18, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=874, decision='D214', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)},
                   objects=dict(adopted=[p, sha(p)], plan873_probe=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM,
                                                       '09_validation/reconstruction/m5-sparc-vfsbio-adopt-20261114.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsvn-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsdir-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsinode-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsalloc-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsvfsops-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-tcpin-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-initmain-adopt-20261115.json', KCLOCK_ADOPT, VB.NFSVN_REC, PROBE_REC)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_vfsdnlc.py', 'stage_sparc.py', 'm5_sparc_kclock.py', 'm5_sparc_initmain.py',
                                                                  'm5_sparc_tcpin.py', 'm5_sparc_ufsvfsops.py', 'm5_sparc_ufsalloc.py', 'm5_sparc_ufsinode.py',
                                                                  'm5_sparc_ufsdir.py', 'm5_sparc_ufsvn.py', 'm5_sparc_vfsbio.py', 'm5_sparc_nfsvn.py',
                                                                  'm5_sparc_minimon.py', 'm5_sparc_specvn.py', 'm5_sparc_dsort.py', 'm5_sparc_probe.py',
                                                                  'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py')},
                   limits='SPARC only (m68k uses its plan 462 overlay, x86 the 07 main file with -O3); byte agreement is not proof of the original '
                          'source spelling (static inline inferred, plans 462, 794, 873); CODE+BSS_INFERRED is a diagnostic classification; m68k and '
                          'x86 not compiled, their stages are shown unchanged by the gates',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: x for k, x in S.items() if k != 'gates'}, indent=1))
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
