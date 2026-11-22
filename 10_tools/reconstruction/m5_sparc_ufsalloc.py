#!/usr/bin/env python3
"""m5_sparc_ufsalloc.py -- plan 862 (M5-SPARC-45): SPARC probe of bsd/ufs/ufs_alloc.c without the i386 cylinder group byte
swap and the big-endian blkpref reads of plan 214: a01 = the plan 452 m68k overlay with its 64 marked lines for sparc.  The
unreferenced plan 397 constant ufs_alloc_const_4 cannot be placed by symbols or references; it is also compared at the
expected 0xf00f4d58 (just before _kern_serv_proto, as on x86 and m68k) and at two neighbouring controls.  The probe (plan 862)
leaves 07 unchanged.
Plan 863 (D208): the a01 text is in 07_kernel/v183.34/sparc/src/bsd/ufs/ufs_alloc.c (markers plan 863 (SPARC)); run m3p863-cc
compiles it once from m3p863-stage; counted as OBJECT_MATCH with __TEXT,__const placed explicitly at 0xf00f4d58 (D208).
  python3 10_tools/reconstruction/m5_sparc_ufsalloc.py adopt-cmd         (08_build/runs/tools/m3p863-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_ufsalloc.py adopt-compare RECORD.json

  python3 10_tools/reconstruction/m5_sparc_ufsalloc.py stage          (08_build/runs/tools/m5p862-stage)
  python3 10_tools/reconstruction/m5_sparc_ufsalloc.py cmd            (08_build/runs/tools/m5p862-sparc-1.cmd)
  python3 10_tools/reconstruction/m5_sparc_ufsalloc.py compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P

BASE = '08_build/runs/tools/m3p861-stage'
STAGE = '08_build/runs/tools/m5p862-stage'
SRC = 'src/bsd/ufs/ufs_alloc.c'
MAIN = '07_kernel/' + SRC
M68K = '07_kernel/v183.34/m68k/' + SRC
OUT0 = 'V815__L2_155__ufs_alloc.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_155__ufs_alloc.o'
CTRL_SHA_FULL = 'a1ba95f68ae4646ad0a2eb1ebb6c04dadfefda66a136cdf5aa185a808ebef9a5'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p815-cc/out/_log/76.err'
RID, OUT = 'm5p862-sparc-1', 'P862__L2_155__ufs_alloc.o'
M68K_MARK, MARK = 'plan 452 (m68k)', 'plan 862 (SPARC)'
SUBS = [('#ifndef\tm68k', '#ifndef\tsparc'), ('#if\tm68k', '#if\tsparc'), (M68K_MARK, MARK), ('the m68k original', 'the SPARC original'),
        ('on m68k', 'on SPARC')]
TEXT0, TEXT_LEN, DATA0, DATA_LEN, CONST_LEN = 0xf00487c0, 9012, 0xf010e4c8, 1320, 4
CONST_EXPECTED = 0xf00f4d58
CONST_CONTROLS = [0xf00f4d54, 0xf00f4d5c]
CONST_CANDIDATES = [0xf00f4d58, 0xf00f8c6c, 0xf00f9208, 0xf00f96e0, 0xf00f97ac, 0xf00fa4dc]
GONE_TEXT = ['_verify_and_swap_cg']
GONE_UNDEF = ['_byte_swap_cylgroup']


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_ufsalloc.py) ----
def edit(main_text, m68k_text):
    """the m68k overlay with its marked lines for sparc; the unmarked lines must be the 07 main file and no 'm68k' may
    remain in the result."""
    L, O = main_text.split('\n'), m68k_text.split('\n')
    mk = [i for i, l in enumerate(O) if M68K_MARK in l]
    assert len(mk) == 64 and [l for i, l in enumerate(O) if i not in set(mk)] == L, 'the m68k overlay is not 07 + 64 marked lines'
    out = list(O)
    for i in mk:
        l = O[i]
        for a, b in SUBS:
            l = l.replace(a, b)
        out[i] = l
    assert not any('m68k' in l for l in out) and sum(MARK in l for l in out) == 64
    for a_, b_ in SUBS[:2]:                                  # every directive converted, none left in another spelling
        assert sum(O[i].startswith(a_) for i in mk) == sum(out[i].startswith(b_) for i in mk) > 0, a_
    assert all(not l.startswith('#if') or l.startswith(('#ifndef\tsparc', '#if\tsparc')) for l in (out[i] for i in mk))
    return '\n'.join(out)


def symbol_gate(ctrl, new):
    """ctrl, new: [(name, kind, section or None, ext, value relative to its section or the COMMON size)].  Text names and
    binding = the control's less GONE_TEXT; the one constant as in the control (name, binding, offset); COMMON names and
    sizes as in the control; undefined = the control's less GONE_UNDEF; sections only __text/__const/__data; no duplicates."""
    def pick(s, kind, sec=None, val=True):
        return sorted((n, e, v) if val else (n, e) for n, k, ss, e, v in s if k == kind and (sec is None or ss == sec))
    ct = pick(ctrl, 'SECT', '__text', False)
    cu = sorted(n for n, k, *_ in ctrl if k == 'UNDF')
    R = dict(text=pick(new, 'SECT', '__text', False), const=pick(new, 'SECT', '__const'), data=pick(new, 'SECT', '__data'),
             common=pick(new, 'COMMON'), undefined=sorted(n for n, k, *_ in new if k == 'UNDF'),
             other=sorted({(k, ss) for n, k, ss, e, v in new if k not in ('SECT', 'COMMON', 'UNDF') or (k == 'SECT' and ss not in ('__text', '__const', '__data'))}))
    names = [n for n, *_ in new]
    R['ok'] = (all(any(n == g for n, _ in ct) for g in GONE_TEXT) and R['text'] == sorted(x for x in ct if x[0] not in GONE_TEXT)
               and R['const'] == pick(ctrl, 'SECT', '__const') and R['data'] == pick(ctrl, 'SECT', '__data') and R['common'] == pick(ctrl, 'COMMON')
               and set(GONE_UNDEF) <= set(cu) and R['undefined'] == sorted(set(cu) - set(GONE_UNDEF)) and not R['other']
               and len(names) == len(set(names)))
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
    json.dump(dict(plan=862, base=BASE, stage=STAGE, m68k_overlay=[M68K, sha(M68K)], changed={SRC: [bw[SRC], vw[SRC]]}),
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
        f.write('# plan 862: the ufs_alloc.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), OUT))
    print(p)


def compare_at(O, p, extra):
    pl = O.mod.placements_from_image(O.img, p)
    pl2 = dict(pl)
    pl2.update(extra)
    c = O.mod.compare(O.img, p, pl2, None, set(pl))
    return dict(verdict=c['object_verdict'], reasons=c['object_reasons'],
                placements={k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}), c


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
    S = collections.OrderedDict()
    S['control_sha_ok'] = sha(CTRL) == CTRL_SHA_FULL
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['output_manifest_ok'] = manifest_entry(rdir, 'stage/' + OUT) == (sha(p), os.path.getsize(p))
    S['tools_equal_to_control_run'] = open(os.path.join(rdir, 'tools.actual')).read() == open(CTRL_TOOLS).read()
    S['stderr'] = open(os.path.join(rdir, 'out', '_log', '00.err')).read()
    S['stderr_equal_to_control'] = S['stderr'] == open(CTRL_ERR).read() == ''
    ob, cb = macho_obj.parse(open(p, 'rb').read()), macho_obj.parse(open(CTRL, 'rb').read())
    S['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    S['symbols'] = symbol_gate(obj_symbols(cb), obj_symbols(ob))
    S['l1_default'], c = compare_at(O, p, {})
    S['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
    S['l1_const_expected'], _ = compare_at(O, p, {'__TEXT,__const': CONST_EXPECTED})
    S['l1_const_controls'] = {hex(a): compare_at(O, p, {'__TEXT,__const': a})[0] for a in CONST_CONTROLS}
    S['gates_ok'] = (S['control_sha_ok'] and S['image_sha_ok'] and S['output_manifest_ok'] and S['tools_equal_to_control_run'] and S['stderr_equal_to_control']
                     and S['symbols']['ok'] and len(S['symbols']['text']) == 17 and len(S['symbols']['const']) == 1 and len(S['symbols']['common']) == 12
                     and len(S['symbols']['undefined']) == 33)
    d0 = S['l1_default']
    S['text_data_supported'] = (d0['placements'].get('__TEXT,__text') == hex(TEXT0) and d0['placements'].get('__DATA,__data') == hex(DATA0)
                                and d0['reasons'] in ([], ['__TEXT,__const: unverified'])
                                and S['sections'] == [['__TEXT', '__text', TEXT_LEN], ['__TEXT', '__const', CONST_LEN], ['__DATA', '__data', DATA_LEN]])
    S['const_supported_at_expected'] = (S['l1_const_expected']['verdict'] == 'OBJECT_MATCH' and not S['l1_const_expected']['reasons']
                                        and S['l1_const_expected']['placements'].get('__TEXT,__const') == hex(CONST_EXPECTED)
                                        and all(v['verdict'] != 'OBJECT_MATCH' for v in S['l1_const_controls'].values()))
    S['supported'] = S['gates_ok'] and S['text_data_supported'] and (d0['verdict'] == 'OBJECT_MATCH' or S['const_supported_at_expected'])
    S['grade'] = ('OBJECT_MATCH' if d0['verdict'] == 'OBJECT_MATCH' and not d0['reasons'] else
                  'text and data match, constant by explicit (inferred) placement' if S['supported'] else 'not supported')
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=862, run=RID, stage=dict(path=STAGE, manifest_sha256=sha(STAGE + '.manifest.json')),
                   m68k_overlay=[M68K, sha(M68K)], substitutions=SUBS,
                   objects=dict(probe=[p, sha(p)], control=[CTRL, sha(CTRL)]), control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   constant=dict(expected=hex(CONST_EXPECTED), controls=[hex(a) for a in CONST_CONTROLS], candidates=[hex(a) for a in CONST_CANDIDATES],
                                 owner='plan 397: unreferenced, name and owner file without evidence'),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_ufsalloc.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py',
                                                                  'macho_obj.py')},
                   limits='SPARC only (the x86 original has the byte swap; m68k uses its plan 452 overlay); the control is not recompiled '
                          '(plan 862.1: same 52 dependencies, same tools); the constant position is inferred from link order and neighbours, '
                          'four equal bytes do not prove it; STABS not judged; byte agreement is not proof of the original source',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: v for k, v in S.items() if k != 'functions'}, indent=1))


ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p863-cc', '08_build/runs/tools/m3p863-stage', 'V863__L2_155__ufs_alloc.o'
ADOPT_GATES = '08_build/artifacts/m3p863/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
KEY = OUT0
PROBE_REC = '09_validation/reconstruction/m5-sparc-ufsalloc-20261115.json'
UFSINODE_ADOPT = '09_validation/reconstruction/m5-sparc-ufsinode-adopt-20261115.json'


def changes_863():
    """the recorded OBJECT_MATCH changes after plan 841, in order: plans 848, 850, 855, 857, 859 and 861."""
    import m5_sparc_ufsinode as UI
    return UI.changes_861() + [json.load(open(UFSINODE_ADOPT))['summary']['object_match']['changed']]


def classify(default, explicit, controls):
    """plan 863 (D208): OBJECT_MATCH when the default L1 has no reason, or when its only reason is the unplaced
    __TEXT,__const, the explicit placement at CONST_EXPECTED is a reason-free OBJECT_MATCH and every control fails;
    otherwise the default verdict."""
    if default['verdict'] == 'OBJECT_MATCH' and not default['reasons']:
        return 'OBJECT_MATCH', None
    if (default['reasons'] == ['__TEXT,__const: unverified'] and explicit is not None and explicit['verdict'] == 'OBJECT_MATCH'
            and not explicit['reasons'] and explicit['placements'].get('__TEXT,__const') == hex(CONST_EXPECTED)
            and controls and all(v['verdict'] != 'OBJECT_MATCH' for v in controls.values())):
        return 'OBJECT_MATCH', {'__TEXT,__const': hex(CONST_EXPECTED)}
    return default['verdict'], None


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 863 (D208): the ufs_alloc.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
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
    S['stderr_equal_to_plan862_run'] = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read() == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() == b''
    S['tools_equal_to_plan862_and_control_runs'] = (open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(pdir, 'tools.actual')).read()
                                                    == open(CTRL_TOOLS).read())
    S['file_identical_to_plan862_probe'] = sha(p) == sha(probe)
    S['l1_default'], _ = compare_at(O, p, {})
    S['l1_const_expected'], _ = compare_at(O, p, {'__TEXT,__const': CONST_EXPECTED})
    S['l1_const_controls'] = {hex(a): compare_at(O, p, {'__TEXT,__const': a})[0] for a in CONST_CONTROLS}
    S['counted_verdict'], S['explicit_placement'] = classify(S['l1_default'], S['l1_const_expected'], S['l1_const_controls'])
    sm = json.load(open(ADOPT_STAGE + '.manifest.json'))
    S['stage_plan'] = sm['plan']
    S['stage_precheck'] = [x['check'] for x in sm['precheck'] if x['ok']]
    S['stage_precheck_ok'] = len(sm['precheck']) == 3 and all(x['ok'] for x in sm['precheck'])
    S['stage_origin'] = {e_[0]: e_[1] for e_ in sm['files']}[SRC]
    G = json.load(open(ADOPT_GATES))
    S['gates_plan'] = G['plan']
    S['gates'] = {k: v['ok'] for k, v in G['gates'].items()}
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l.startswith(OVL_FILE + '\t')]
    S['provenance_ok'] = (len(prov) == 1 and len(prov[0]) == 7 and prov[0][1] == 'nextmach+derived' and sha(MAIN) in prov[0][2]
                          and ('file SHA-256 ' + sha(OVL_FILE)) in prov[0][5])
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    v = N.apply_changes(MM.verdicts_now(), changes_863())
    zf = json.load(open(MM.ZEROFILL))
    cbi = VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, json.load(open(VB.NFSVN_REC))['summary'], N.KEY)
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res
    v2 = dict(v)
    v2[KEY] = S['counted_verdict']
    after = MM.tally(v2, cbi, res)
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['counted_verdict']]},
                             basis=dict(decision='D208', default_l1=S['l1_default']['verdict'], explicit_placement=S['explicit_placement']))
    S['expected'] = (S['output_manifest_ok'] and S['stderr_equal_to_plan862_run'] and S['tools_equal_to_plan862_and_control_runs']
                     and S['file_identical_to_plan862_probe'] and S['l1_default']['reasons'] == ['__TEXT,__const: unverified']
                     and S['l1_default']['placements'].get('__TEXT,__text') == hex(TEXT0) and S['l1_default']['placements'].get('__DATA,__data') == hex(DATA0)
                     and S['counted_verdict'] == 'OBJECT_MATCH' and S['explicit_placement'] == {'__TEXT,__const': hex(CONST_EXPECTED)}
                     and S['stage_plan'] == 863 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE
                     and S['gates_plan'] == 863 and sorted(S['gates']) == sorted(SV.GATE_NAMES + ['sparc848', 'sparc850', 'sparc853', 'sparc855', 'sparc857', 'sparc859', 'sparc861'])
                     and all(S['gates'].values()) and S['provenance_ok'] and S['modifications_rows'] == 1
                     and before == dict(OBJECT_MATCH=172, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=24, total=221)
                     and after == dict(OBJECT_MATCH=173, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=23, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=863, decision='D208', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)}, m68k_overlay=[M68K, sha(M68K)],
                   objects=dict(adopted=[p, sha(p)], plan862_probe=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM,
                                                       '09_validation/reconstruction/m5-sparc-vfsbio-adopt-20261114.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsvn-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsdir-adopt-20261115.json', UFSINODE_ADOPT, VB.NFSVN_REC, PROBE_REC)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_ufsalloc.py', 'stage_sparc.py', 'm5_sparc_ufsinode.py', 'm5_sparc_ufsdir.py',
                                                                  'm5_sparc_ufsvn.py', 'm5_sparc_vfsbio.py', 'm5_sparc_nfsvn.py', 'm5_sparc_minimon.py',
                                                                  'm5_sparc_specvn.py', 'm5_sparc_dsort.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py')},
                   limits='SPARC only (the x86 original has the byte swap; m68k uses its plan 452 overlay); counted as OBJECT_MATCH with one '
                          'explicit placement (D208): the default L1 stays NOT_MATCH (__TEXT,__const unverified), the constant position is inferred '
                          'from link order and neighbours and four equal bytes do not prove it; byte agreement is not proof of the original source; '
                          'ufs_vfsops still references ufs_byte_order.c functions (link obligation); m68k and x86 not compiled, their stages are '
                          'shown unchanged by the gates',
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
