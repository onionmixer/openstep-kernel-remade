#!/usr/bin/env python3
"""m5_sparc_kclock.py -- plan 871 (M5-SPARC-54): SPARC probe of bsd/kern/kern_clock.c (the 183.34 common overlay) with the
SIMPLE_CLOCK hardclock elapsed time of the m68k overlay of plan 455: c01 = the five plan 455 blocks at their places in the
common overlay, the m68k asm division helper ns_div_val left out and myticks = delta_hardclock / 1000 (64-bit C division,
__udivdi3 on SPARC); markers plan 871 (SPARC) / plan 871 (Darwin).  The SPARC original _hardclock calls _clock_value and
__udivdi3 and passes myticks to _itimerdecr.  The probe (plan 871) leaves 07 unchanged; SPARC only.
Plan 872 (D213): the c01 text is in 07_kernel/v183.34/sparc/src/bsd/kern/kern_clock.c (markers plan 872), shadowing the common
overlay file; run m3p872-cc compiles it once from m3p872-stage.
  python3 10_tools/reconstruction/m5_sparc_kclock.py adopt-cmd         (08_build/runs/tools/m3p872-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_kclock.py adopt-compare RECORD.json
  python3 10_tools/reconstruction/m5_sparc_kclock.py stage          (08_build/runs/tools/m5p871-stage)
  python3 10_tools/reconstruction/m5_sparc_kclock.py cmd            (08_build/runs/tools/m5p871-sparc-1.cmd)
  python3 10_tools/reconstruction/m5_sparc_kclock.py compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P

BASE = '08_build/runs/tools/m3p870-stage'
STAGE = '08_build/runs/tools/m5p871-stage'
SRC = 'src/bsd/kern/kern_clock.c'
COMMON = '07_kernel/v183.34/common/' + SRC
M68K = '07_kernel/v183.34/m68k/' + SRC
OUT0 = 'V815__L2_172__kern_clock.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_172__kern_clock.o'
CTRL_SHA_FULL = '68e1191c5a557c758be4d718020e4abbd2380958834bee92e125dfff1ca01a73'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p832-cc/out/_log/334.err'
RID, OUT = 'm5p871-sparc-1', 'P871__L2_172__kern_clock.o'
COMMON_LINES, M68K_LINES, NEW_LINES = 351, 426, 400
# the plan 455 blocks: (common line after which the block stands, first m68k line, last m68k line), 1-based inclusive
BLOCKS = [(6, 7, 35), (99, 129, 159), (114, 175, 180), (116, 183, 188), (169, 242, 244)]
HEAD_B = '#if\tSIMPLE_CLOCK\t/* plan 871 (SPARC) begin: hardclock elapsed time (original _hardclock 0xf0009d8c; the plan 455 m68k form, D024) */'
LAST_B = 'ns_time_t\tlast_hardclock[NCPUS];\t/* original __common 0xf0134a28; as Darwin 0.1 kern_clock.c */'
HEAD_D = '#if\tSIMPLE_CLOCK\t/* plan 871 (SPARC) begin: time since the previous hardclock, in microseconds (original 0xf0009d98-0xf0009dd0) */'
DIV_D = '\tmyticks = delta_hardclock / 1000;'
M68K_ANCH = {129: '#if\tSIMPLE_CLOCK\t/* plan 455 (m68k) begin: hardclock elapsed time (original _hardclock 0x40033d2; D024, D074, D075) */',
             132: 'ns_time_t\tlast_hardclock[NCPUS];\t/* D075: original __common 0x40b605c; as Darwin 0.1 kern_clock.c */',
             183: '#if\tSIMPLE_CLOCK\t/* plan 455 (m68k) begin: time since the previous hardclock, in microseconds (D074) */',
             186: '\tmyticks = ns_div_val(delta_hardclock, 1000);', 159: '#endif\t/* SIMPLE_CLOCK; plan 455 (m68k) end */'}
FORBID = ('plan 455 (m68k)', 'plan 455 (Darwin)', 'ns_div_val', 'divul', 'asm(', '0x40')   # m68k markers and m68k-only text (plan 871.2)
TEXT0, TEXT_LEN = 0xf0009d8c, 1216
ORIG_FUNCS = [('_hardclock', 484), ('_gatherstats', 184), ('_timeout', 44), ('_untimeout', 24), ('_hzto', 180), ('_ticks_to_timeval', 64),
              ('_profil', 140), ('_add_profil', 96)]
NEW_COMMON = [('_last_hardclock', True, 8)]
NEW_UNDEF = [('__udivdi3', True), ('_clock_value', True)]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_kclock.py) ----
def m68k_blocks(common, m68k):
    """the five plan 455 blocks of the m68k overlay; asserts that the m68k overlay is exactly the common overlay with them."""
    C, M = common.split('\n'), m68k.split('\n')
    assert len(C) == COMMON_LINES + 1 and len(M) == M68K_LINES + 1 and C[-1] == M[-1] == '', 'lines'
    assert all(M[k - 1] == v for k, v in M68K_ANCH.items()), 'm68k anchors'
    blocks = [M[a - 1:b] for _, a, b in BLOCKS]
    rebuilt = list(C)
    for (after, a, b), blk in reversed(list(zip(BLOCKS, blocks))):
        rebuilt = rebuilt[:after] + blk + rebuilt[after:]
    assert rebuilt == M, 'the m68k overlay is not the common overlay with the five blocks'
    assert all('plan 455' in blk[0] and 'plan 455' in blk[-1] for blk in blocks)
    return blocks


def sparc_blocks(blocks):
    """the five blocks transformed for SPARC (plan 871.2)."""
    A, B, Cb, D, E = [list(b) for b in blocks]
    r = lambda l: l.replace('plan 455 (m68k)', 'plan 871 (SPARC)').replace('plan 455 (Darwin)', 'plan 871 (Darwin)')
    A = [r(l) for l in A]
    assert B[4] == '' and B[5] == '/*' and B[-2] == '' and B[-3] == '}' and len(B) == 31
    B = [HEAD_B, B[1], B[2], LAST_B, r(B[-1])]                    # m68k 133-158 (the ns_div_val helper and its blank lines) left out
    Cb = [r(l) for l in Cb]
    assert D[3] == M68K_ANCH[186]
    D = [HEAD_D, D[1], D[2], DIV_D, r(D[4]), r(D[5])]
    E = [r(l) for l in E]
    out = [A, B, Cb, D, E]
    assert [len(x) for x in out] == [29, 5, 6, 6, 3]
    assert not [l for x in out for l in x if any(f in l for f in FORBID)], 'm68k-only text left'
    return out


def edit(common, m68k):
    """c01: the common overlay with the SPARC blocks at the plan 455 places."""
    blocks = sparc_blocks(m68k_blocks(common, m68k))
    assert 'plan 871' not in common
    N = common.split('\n')
    for (after, _, _), blk in reversed(list(zip(BLOCKS, blocks))):
        N = N[:after] + blk + N[after:]
    assert len(N) == NEW_LINES + 1
    return '\n'.join(N)


def unedit(text):
    """inverse of edit: drop each SPARC block (from a plan 871 (SPARC) begin line to its end line)."""
    out, inside = [], False
    for l in text.split('\n'):
        if 'plan 871 (SPARC) begin' in l:
            assert not inside
            inside = True
        elif 'plan 871 (SPARC) end' in l:
            assert inside
            inside = False
        elif not inside:
            assert 'plan 871' not in l
            out.append(l)
    assert not inside
    return '\n'.join(out)


def symbol_gate(ctrl, new):
    """text names and binding as in the control; no data section symbols; COMMON = control + NEW_COMMON (name, ext, size);
    undefined (name, binding) = control + NEW_UNDEF; sections only __text; no duplicate names."""
    def pick(s):
        return dict(text=sorted((n, e) for n, k, ss, e, v in s if k == 'SECT' and ss == '__text'),
                    data=sorted((n, ss, v) for n, k, ss, e, v in s if k == 'SECT' and ss != '__text'),
                    common=sorted((n, e, v) for n, k, ss, e, v in s if k == 'COMMON'),
                    undefined=sorted((n, e) for n, k, ss, e, v in s if k == 'UNDF'),
                    other=sorted({k for n, k, ss, e, v in s if k not in ('SECT', 'COMMON', 'UNDF')}))
    R, C = pick(new), pick(ctrl)
    names = [n for n, *_ in new]
    R['ok'] = (R['text'] == C['text'] and not R['data'] and not C['data'] and not (set(NEW_COMMON) & set(C['common']))
               and R['common'] == sorted(C['common'] + NEW_COMMON) and not (set(NEW_UNDEF) & set(C['undefined']))
               and R['undefined'] == sorted(C['undefined'] + NEW_UNDEF) and not R['other'] and len(names) == len(set(names)))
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
    assert bw[SRC] == sha(COMMON)
    shutil.copytree(BASE, STAGE, symlinks=False)
    p = os.path.join(STAGE, SRC)
    n = edit(open(p, encoding='latin1').read(), open(M68K, encoding='latin1').read())
    with open(p, 'w', encoding='latin1', newline='') as f:
        f.write(n)
    vw = P.walk(STAGE)
    assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
    json.dump(dict(plan=871, base=BASE, stage=STAGE, m68k_overlay=[M68K, sha(M68K)], changed={SRC: [bw[SRC], vw[SRC]]}),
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
        f.write('# plan 871: the kern_clock.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), OUT))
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
                     and S['symbols']['ok'] and len(S['symbols']['text']) == 8 and len(S['symbols']['common']) == 3 and len(S['symbols']['undefined']) == 23)
    S['supported'] = (S['gates_ok'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                      and S['placements'] == {'__TEXT,__text': hex(TEXT0)} and S['sections'] == [['__TEXT', '__text', TEXT_LEN]]
                      and S['function_sizes'] == [list(x) for x in ORIG_FUNCS])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=871, run=RID, stage=dict(path=STAGE, manifest_sha256=sha(STAGE + '.manifest.json')),
                   m68k_overlay=[M68K, sha(M68K)], common_overlay=[COMMON, sha(COMMON)],
                   objects=dict(probe=[p, sha(p)], control=[CTRL, sha(CTRL)]), control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_kclock.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py',
                                                                  'macho_obj.py')},
                   limits='SPARC only (m68k uses its plan 455 overlay, x86 the 07 main file); the control is not recompiled (plan 871.1: same 136 '
                          'dependencies, same tools); STABS not judged; the division spelling and the block places are inferred from plan 455 and the '
                          'bytes; one line follows Darwin 0.1 (its notice is needed on adoption); COMMON _last_hardclock is checked by name and size, '
                          'its ownership in the original link is not proven; byte agreement is not proof of the original source',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: v for k, v in S.items() if k not in ('functions', 'symbols')}, indent=1))


ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p872-cc', '08_build/runs/tools/m3p872-stage', 'V872__L2_172__kern_clock.o'
ADOPT_GATES = '08_build/artifacts/m3p872/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
KEY = OUT0
PROBE_REC = '09_validation/reconstruction/m5-sparc-kclock-20261115.json'
INITMAIN_ADOPT = '09_validation/reconstruction/m5-sparc-initmain-adopt-20261115.json'


def changes_872():
    """the recorded OBJECT_MATCH changes after plan 841, in order: plans 848 ... 867 and 870."""
    import m5_sparc_initmain as IM
    return IM.changes_870() + [json.load(open(INITMAIN_ADOPT))['summary']['object_match']['changed']]


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 872 (D213): the kern_clock.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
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
    S['stderr_equal_to_plan871_run'] = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read() == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() == b''
    S['tools_equal_to_plan871_and_control_runs'] = (open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(pdir, 'tools.actual')).read()
                                                    == open(CTRL_TOOLS).read())
    S['file_identical_to_plan871_probe'] = sha(p) == sha(probe)
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    sm = json.load(open(ADOPT_STAGE + '.manifest.json'))
    S['stage_plan'] = sm['plan']
    S['stage_precheck'] = [x['check'] for x in sm['precheck'] if x['ok']]
    S['stage_precheck_ok'] = len(sm['precheck']) == 3 and all(x['ok'] for x in sm['precheck'])
    S['stage_origin'] = {e_[0]: e_[1] for e_ in sm['files']}[SRC]
    S['stage_replaced_count'] = sm['replaced'].count(SRC)         # common first, then the SPARC overlay (D068)
    G = json.load(open(ADOPT_GATES))
    S['gates_plan'] = G['plan']
    S['gates'] = {k: v['ok'] for k, v in G['gates'].items()}
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l.startswith(OVL_FILE + '\t')]
    S['provenance_ok'] = (len(prov) == 1 and len(prov[0]) == 7 and prov[0][1] == 'nextmach+darwin01' and sha(COMMON) in prov[0][2] and sha(M68K) in prov[0][2]
                          and '0c19349be454d7162f497b55a7735b443f5506694215e2f3f5f026b597a54a01' in prov[0][2] and 'D213' in prov[0][2]
                          and 'APSL' in prov[0][4] and ('file SHA-256 ' + sha(OVL_FILE)) in prov[0][5])
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    v = N.apply_changes(MM.verdicts_now(), changes_872())
    zf = json.load(open(MM.ZEROFILL))
    cbi = VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, json.load(open(VB.NFSVN_REC))['summary'], N.KEY)
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi, res)
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['l1']['verdict']]})
    S['expected'] = (S['output_manifest_ok'] and S['stderr_equal_to_plan871_run'] and S['tools_equal_to_plan871_and_control_runs']
                     and S['file_identical_to_plan871_probe'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                     and S['placements'] == {'__TEXT,__text': hex(TEXT0)}
                     and S['stage_plan'] == 872 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE and S['stage_replaced_count'] == 2
                     and S['gates_plan'] == 872 and sorted(S['gates']) == sorted(SV.GATE_NAMES + ['sparc848', 'sparc850', 'sparc853', 'sparc855', 'sparc857', 'sparc859',
                                                                                                'sparc861', 'sparc863', 'sparc865', 'sparc867', 'sparc870'])
                     and all(S['gates'].values()) and S['provenance_ok'] and S['modifications_rows'] == 1
                     and before == dict(OBJECT_MATCH=176, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=20, total=221)
                     and after == dict(OBJECT_MATCH=177, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=19, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=872, decision='D213', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, bases={COMMON: sha(COMMON), M68K: sha(M68K)},
                   objects=dict(adopted=[p, sha(p)], plan871_probe=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM,
                                                       '09_validation/reconstruction/m5-sparc-vfsbio-adopt-20261114.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsvn-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsdir-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsinode-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsalloc-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsvfsops-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-tcpin-adopt-20261115.json', INITMAIN_ADOPT, VB.NFSVN_REC, PROBE_REC)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_kclock.py', 'stage_sparc.py', 'm5_sparc_initmain.py', 'm5_sparc_tcpin.py',
                                                                  'm5_sparc_ufsvfsops.py', 'm5_sparc_ufsalloc.py', 'm5_sparc_ufsinode.py', 'm5_sparc_ufsdir.py',
                                                                  'm5_sparc_ufsvn.py', 'm5_sparc_vfsbio.py', 'm5_sparc_nfsvn.py', 'm5_sparc_minimon.py',
                                                                  'm5_sparc_specvn.py', 'm5_sparc_dsort.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py',
                                                                  'sparc_reloc.py')},
                   limits='SPARC only (m68k uses its plan 455 overlay, x86 the 07 main file); byte agreement is not proof of the original source '
                          'spelling (division spelling and block places inferred); the line marked plan 872 (Darwin) is APSL 1.0 (notice in the file); '
                          'COMMON _last_hardclock is matched by name and size, its ownership in the original link is not proven; new undefined '
                          '__udivdi3 is a SPARC link obligation; CODE+BSS_INFERRED is a diagnostic classification; m68k and x86 not compiled, their '
                          'stages are shown unchanged by the gates',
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
