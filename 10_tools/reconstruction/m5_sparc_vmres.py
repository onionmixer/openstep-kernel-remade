#!/usr/bin/env python3
"""m5_sparc_vmres.py -- plan 875 (M5-SPARC-58): SPARC probe of vm/vm_resident.c where vm_page_startup returns
round_page(virtual_avail) (the SPARC original 0xf0088d84-0xf0088da8) instead of vavail (x86 original, 07 line 425):
r01 = 07 line 425 under #if sparc / #else / #endif (plan 875 (SPARC)).  The probe leaves 07 unchanged; SPARC only.
Plan 876 (D215): the r01 text is in 07_kernel/v183.34/sparc/src/vm/vm_resident.c (markers plan 876 (SPARC)); run m3p876-cc
compiles it once from m3p876-stage.
  python3 10_tools/reconstruction/m5_sparc_vmres.py adopt-cmd         (08_build/runs/tools/m3p876-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_vmres.py adopt-compare RECORD.json
  python3 10_tools/reconstruction/m5_sparc_vmres.py stage          (08_build/runs/tools/m5p875-stage)
  python3 10_tools/reconstruction/m5_sparc_vmres.py cmd            (08_build/runs/tools/m5p875-sparc-1.cmd)
  python3 10_tools/reconstruction/m5_sparc_vmres.py compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P

BASE = '08_build/runs/tools/m3p874-stage'
STAGE = '08_build/runs/tools/m5p875-stage'
SRC = 'src/vm/vm_resident.c'
MAIN = '07_kernel/' + SRC
OUT0 = 'V815__L2_067__vm_resident.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_067__vm_resident.o'
CTRL_SHA_FULL = '35a70a6b723acb987d7a31bcc578a84f84609326ea3994917546023a593755b0'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p832-cc/out/_log/212.err'
RID, OUT = 'm5p875-sparc-1', 'P875__L2_067__vm_resident.o'
ANCHORS = {276: '\textern vm_offset_t\tvirtual_avail;', 422: '\tsimple_lock_init(&vm_pages_needed_lock);',
           424: '/* Reconstructed from the original binary (no reference source), 2026-10-02: see 07_kernel/MODIFICATIONS.md */',
           425: '\treturn(vavail);', 426: '}'}
EDIT_LINE = 425
MARK = ('#if\tsparc\t/* plan 875 (SPARC): the SPARC original returns round_page(virtual_avail) (D024) */', '#else\t/* plan 875 (SPARC) */',
        '#endif\t/* plan 875 (SPARC) */')
NEW_RET = '\treturn(round_page(virtual_avail));'
MAIN_LINES, NEW_LINES = 965, 969
TEXT0, TEXT_LEN, DATA0, DATA_LEN = 0xf0088894, 4292, 0xf0111d38, 185
ORIG_FUNCS = [('_vm_set_page_size', 108), ('_vm_page_startup', 1196), ('_vm_page_insert', 220), ('_vm_page_remove', 272), ('_vm_page_lookup', 180),
              ('_vm_page_rename', 88), ('_vm_page_init', 136), ('_vm_page_alloc_sequential', 588), ('_vm_page_free', 48), ('_vm_page_addfree', 360),
              ('_vm_page_wire', 320), ('_vm_page_unwire', 140), ('_vm_page_deactivate', 264), ('_vm_page_activate', 312), ('_vm_page_zero_fill', 20),
              ('_vm_page_copy', 24), ('_vm_page_to_phys', 16)]
NEW_UNDEF = [('_virtual_avail', True)]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_vmres.py) ----
def edit(main_text):
    """r01: 07 line 425 return(vavail) under #else of an #if sparc arm returning round_page(virtual_avail)."""
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '', 'lines'
    assert 'sparc' not in main_text and 'm68k' not in main_text and 'plan 875' not in main_text
    assert all(L[k - 1] == v for k, v in ANCHORS.items()), 'anchors'
    assert sum('virtual_avail' in l for l in L) == 1 and sum('return(vavail)' in l for l in L) == 1
    k = EDIT_LINE
    N = L[:k - 1] + [MARK[0], NEW_RET, MARK[1], L[k - 1], MARK[2]] + L[k:]
    t = '\n'.join(N)
    assert len(N) == NEW_LINES + 1 and t.count('plan 875') == 3 and sum('plan 875' in l for l in N) == 3
    return t


def unedit(text):
    """inverse of edit: drop the #if sparc arm and the three marker lines."""
    out, mode, seen = [], None, 0
    for l in text.split('\n'):
        if l == MARK[0]:
            assert mode is None
            mode, seen = 'arm', seen + 1
        elif l == MARK[1]:
            assert mode == 'arm'
            mode = 'keep'
        elif l == MARK[2]:
            assert mode == 'keep'
            mode = None
        else:
            assert 'plan 875' not in l
            if mode == 'arm':
                assert l == NEW_RET
            else:
                out.append(l)
    assert mode is None and seen == 1
    return '\n'.join(out)


def symbol_gate(ctrl, new):
    """external text names and binding as in the control (offsets are judged by the original function sizes); external data
    names and offsets, COMMON names and sizes as in the control; undefined = the control's (name, binding) + NEW_UNDEF; no
    local symbols; sections only __text/__data; no duplicate names."""
    def pick(s):
        return dict(text_ext=sorted(n for n, k, ss, e, v in s if k == 'SECT' and ss == '__text' and e),
                    local=sorted((n, k, ss, v) for n, k, ss, e, v in s if not e),
                    data_ext=sorted((n, v) for n, k, ss, e, v in s if k == 'SECT' and ss == '__data' and e),
                    common=sorted((n, e, v) for n, k, ss, e, v in s if k == 'COMMON'),
                    undefined=sorted((n, e) for n, k, ss, e, v in s if k == 'UNDF'),
                    other=sorted({(k, ss) for n, k, ss, e, v in s if k not in ('SECT', 'COMMON', 'UNDF') or (k == 'SECT' and ss not in ('__text', '__data'))}))
    R, C = pick(new), pick(ctrl)
    names = [n for n, *_ in new]
    R['ok'] = (R['text_ext'] == C['text_ext'] and not R['local'] and not C['local'] and R['data_ext'] == C['data_ext']
               and R['common'] == C['common'] and R['undefined'] == sorted(C['undefined'] + NEW_UNDEF)
               and all(n not in [x[0] for x in C['undefined']] for n, _ in NEW_UNDEF) and not R['other'] and len(names) == len(set(names)))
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
    n = edit(open(p, encoding='latin1').read())
    with open(p, 'w', encoding='latin1', newline='') as f:
        f.write(n)
    vw = P.walk(STAGE)
    assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
    json.dump(dict(plan=875, base=BASE, stage=STAGE, changed={SRC: [bw[SRC], vw[SRC]]}), open(STAGE + '.manifest.json', 'w'), indent=1)
    print('stage', STAGE)


def cmd_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + OUT
    p = os.path.join('08_build/runs/tools', RID + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 875: the vm_resident.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), OUT))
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
    S['gates_ok'] = (S['control_sha_ok'] and S['image_sha_ok'] and S['output_manifest_ok'] and S['tools_equal_to_control_run'] and S['stderr_equal_to_control']
                     and S['symbols']['ok'] and len(S['symbols']['text_ext']) == 17 and len(S['symbols']['data_ext']) == 7
                     and len(S['symbols']['common']) == 26 and len(S['symbols']['undefined']) == 19)
    S['supported'] = (S['gates_ok'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                      and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                      and S['sections'] == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN]]
                      and S['function_sizes'] == [list(x) for x in ORIG_FUNCS])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=875, run=RID, stage=dict(path=STAGE, manifest_sha256=sha(STAGE + '.manifest.json')),
                   main_file=[MAIN, sha(MAIN)], markers=list(MARK), new_line=NEW_RET,
                   objects=dict(probe=[p, sha(p)], control=[CTRL, sha(CTRL)]), control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_vmres.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py',
                                                                  'macho_obj.py')},
                   limits='SPARC only (x86 and m68k return vavail from the 07 main file); the control is not recompiled (plan 875.1: same stage '
                          'file, same tools); STABS not judged; the #if sparc arm and the round_page spelling are inferred from the bytes (other '
                          'spellings not compiled); _virtual_avail has no SPARC definer yet (existing link obligation); byte agreement is not '
                          'proof of the original source',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: v for k, v in S.items() if k not in ('functions', 'symbols')}, indent=1))


ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p876-cc', '08_build/runs/tools/m3p876-stage', 'V876__L2_067__vm_resident.o'
ADOPT_GATES = '08_build/artifacts/m3p876/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
KEY = OUT0
PROBE_REC = '09_validation/reconstruction/m5-sparc-vmres-20261115.json'
VFSDNLC_ADOPT = '09_validation/reconstruction/m5-sparc-vfsdnlc-adopt-20261115.json'


def changes_876():
    """the recorded OBJECT_MATCH changes after plan 841, in order: plans 848 ... 872 and 874."""
    import m5_sparc_vfsdnlc as VD
    return VD.changes_874() + [json.load(open(VFSDNLC_ADOPT))['summary']['object_match']['changed']]


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 876 (D215): the vm_resident.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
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
    S['stderr_equal_to_plan875_run'] = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read() == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() == b''
    S['tools_equal_to_plan875_and_control_runs'] = (open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(pdir, 'tools.actual')).read()
                                                    == open(CTRL_TOOLS).read())
    S['file_identical_to_plan875_probe'] = sha(p) == sha(probe)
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
    S['provenance_ok'] = (len(prov) == 1 and len(prov[0]) == 7 and prov[0][1] == 'darwin01' and sha(MAIN) in prov[0][2] and 'D215' in prov[0][2]
                          and 'mk-108.1/vm/vm_resident.c:1017-1038' in prov[0][2] and ('file SHA-256 ' + sha(OVL_FILE)) in prov[0][5])
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    v = N.apply_changes(MM.verdicts_now(), changes_876())
    zf = json.load(open(MM.ZEROFILL))
    cbi = VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, json.load(open(VB.NFSVN_REC))['summary'], N.KEY)
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi, res)
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['l1']['verdict']]})
    S['expected'] = (S['output_manifest_ok'] and S['stderr_equal_to_plan875_run'] and S['tools_equal_to_plan875_and_control_runs']
                     and S['file_identical_to_plan875_probe'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                     and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                     and S['stage_plan'] == 876 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE and S['stage_replaced_count'] == 1
                     and S['gates_plan'] == 876 and sorted(S['gates']) == sorted(SV.GATE_NAMES + ['sparc848', 'sparc850', 'sparc853', 'sparc855', 'sparc857', 'sparc859',
                                                                                                'sparc861', 'sparc863', 'sparc865', 'sparc867', 'sparc870', 'sparc872',
                                                                                                'sparc874'])
                     and all(S['gates'].values()) and S['provenance_ok'] and S['modifications_rows'] == 1
                     and before == dict(OBJECT_MATCH=178, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=18, total=221)
                     and after == dict(OBJECT_MATCH=179, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=17, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=876, decision='D215', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)},
                   objects=dict(adopted=[p, sha(p)], plan875_probe=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM,
                                                       '09_validation/reconstruction/m5-sparc-vfsbio-adopt-20261114.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsvn-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsdir-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsinode-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsalloc-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsvfsops-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-tcpin-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-initmain-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-kclock-adopt-20261115.json', VFSDNLC_ADOPT, VB.NFSVN_REC, PROBE_REC)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_vmres.py', 'stage_sparc.py', 'm5_sparc_vfsdnlc.py', 'm5_sparc_kclock.py',
                                                                  'm5_sparc_initmain.py', 'm5_sparc_tcpin.py', 'm5_sparc_ufsvfsops.py', 'm5_sparc_ufsalloc.py',
                                                                  'm5_sparc_ufsinode.py', 'm5_sparc_ufsdir.py', 'm5_sparc_ufsvn.py', 'm5_sparc_vfsbio.py',
                                                                  'm5_sparc_nfsvn.py', 'm5_sparc_minimon.py', 'm5_sparc_specvn.py', 'm5_sparc_dsort.py',
                                                                  'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py')},
                   limits='SPARC only (x86 and m68k return vavail from the 07 main file); STABS not judged; the #if sparc arm and the round_page '
                          'spelling are inferred from the bytes (other spellings not compiled, plan 875.4); new undefined _virtual_avail has no SPARC '
                          'definer yet (existing link obligation); byte agreement is not proof of the original source; m68k and x86 not compiled, '
                          'their stages are shown unchanged by the gates',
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
