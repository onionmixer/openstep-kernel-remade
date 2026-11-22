#!/usr/bin/env python3
"""m5_sparc_vmkern.py -- plan 885 (M5-SPARC-68): SPARC probe of vm/vm_kern.c with (1) the fourth argument find_space of
kmem_alloc_prim, as the m68k overlay of plan 460 (its groups moved to SPARC: only the marker lines change), and (2) the
kmem_mb_alloc check against mb_map only (no swapfs on SPARC; NeXTMach mk-108.1/vm/vm_kern.c:454) under #if sparc: d01.
The probe leaves 07 unchanged; SPARC only.
  python3 10_tools/reconstruction/m5_sparc_vmkern.py stage          (08_build/runs/tools/m5p885-stage)
  python3 10_tools/reconstruction/m5_sparc_vmkern.py cmd            (08_build/runs/tools/m5p885-sparc-1.cmd)
  python3 10_tools/reconstruction/m5_sparc_vmkern.py compare RECORD.json
Plan 886 (D219): the d01 text is in 07_kernel/v183.34/sparc/src/vm/vm_kern.c (markers plan 886 (SPARC)); run m3p886-cc compiles
it once from m3p886-stage.
  python3 10_tools/reconstruction/m5_sparc_vmkern.py adopt-cmd         (08_build/runs/tools/m3p886-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_vmkern.py adopt-compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P

BASE = '08_build/runs/tools/m3p884-stage'
STAGE = '08_build/runs/tools/m5p885-stage'
SRC = 'src/vm/vm_kern.c'
MAIN = '07_kernel/' + SRC
M68K = '07_kernel/v183.34/m68k/' + SRC
OUT0 = 'V815__L2_175__vm_kern.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_175__vm_kern.o'
CTRL_SHA_FULL = 'be57d3983c943fed83484b2a62ac92851b7fec8e63066c74387dcbc0ad8966e3'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p832-cc/out/_log/336.err'
RID, OUT = 'm5p885-sparc-1', 'P885__L2_175__vm_kern.o'
MAIN_LINES, M68K_LINES, NEW_LINES = 708, 738, 742
M68K_TAG, TAG = 'plan 460 (m68k)', 'plan 885 (SPARC)'
MB_LINE = 511
MB_OLD = '\tif (map != mb_map && map != swapfs_bit_map && map != swapfs_rem_map)'
MB_GROUP = ['#if\tsparc\t/* plan 885 (SPARC): the SPARC original checks mb_map only, as NeXTMach mk-108.1/vm/vm_kern.c:454 (no swapfs) */',
            '\tif (map != mb_map)', '#else\t/* plan 885 (SPARC) */', MB_OLD, '#endif\t/* plan 885 (SPARC) */']
WARN_LINES = [680, 706]
GONE_UNDEF = ['_swapfs_bit_map', '_swapfs_rem_map']
TEXT0, TEXT_LEN, DATA_LEN = 0xf0083530, 2756, 131
DATA0 = 0xf01119a0                                     # plan 886: the __data place found by the plan 885 probe (record m5-sparc-vmkern-20261116)
ORIG_FUNCS = [('_kmem_alloc_prim', 360), ('_kmem_alloc', 48), ('_kmem_realloc', 316), ('_kmem_alloc_wired', 44), ('_kmem_alloc_pageable', 84),
              ('_kmem_free', 48), ('_kmem_alloc_pages', 284), ('_kmem_suballoc', 212), ('_kmem_init', 80), ('_copyinmap', 100), ('_copyoutmap', 100),
              ('_kmem_alloc_zone', 44), ('_kmem_mb_alloc', 732), ('_kmem_alloc_wait', 212), ('_kmem_free_wakeup', 92)]
LOCAL = [('_kmem_alloc_prim', 'SECT', '__text', 0), ('_kmem_alloc_pages', 'SECT', '__text', 900)]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_vmkern.py) ----
def strip_arms(text, arch, tag):
    """(text without the #if arch arms and the tag marker lines, line map {kept text line: source 1-based line}). A marker
    line is any line holding tag; '#if\\tarch' opens an arm (dropped) until '#else' (kept until '#endif') or '#endif'."""
    out, src, mode = [], [], None
    for i, l in enumerate(text.split('\n')):
        if tag in l:
            if l.startswith('#if\t' + arch):
                assert mode is None, ('nested', i + 1)
                mode = 'arm'
            elif l.startswith('#else'):
                assert mode == 'arm', ('else', i + 1)
                mode = 'keep'
            elif l.startswith('#endif'):
                assert mode in ('arm', 'keep'), ('endif', i + 1)
                mode = None
            else:
                assert mode == 'arm', ('marked line outside an arm', i + 1)       # e.g. the find_space parameter line
            continue
        if mode == 'arm':
            continue
        out.append(l)
        src.append(i + 1)
    assert mode is None, 'open arm'
    return '\n'.join(out), src


def edit(main_text, m68k_text):
    """d01: asserts that the m68k overlay without its plan 460 arms is the 07 main file; the SPARC text is the m68k overlay with
    only its marker lines changed (m68k -> sparc, plan 460 (m68k) -> plan 885 (SPARC)) and the MB_GROUP at 07 line 511.
    Returns (text, {07 line: new line})."""
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '', 'lines'
    assert 'sparc' not in main_text and 'm68k' not in main_text and 'plan 88' not in main_text
    assert L[MB_LINE - 1] == MB_OLD and L.count(MB_OLD) == 1, 'anchor'
    K = m68k_text.split('\n')
    assert len(K) == M68K_LINES + 1 and strip_arms(m68k_text, 'm68k', M68K_TAG)[0] == main_text, 'the m68k overlay is not the 07 main file with the plan 460 groups'
    N = []
    for l in K:
        if M68K_TAG in l:
            l = l.replace('#if\tm68k', '#if\tsparc').replace(M68K_TAG, TAG).replace('the m68k original', 'the SPARC original')
            assert 'm68k' not in l, l
        N.append(l)
    _, srcm = strip_arms(m68k_text, 'm68k', M68K_TAG)
    k511 = srcm[MB_LINE - 1]                                  # the m68k overlay line holding 07 line 511
    assert N[k511 - 1] == MB_OLD
    N = N[:k511 - 1] + MB_GROUP + N[k511:]
    t = '\n'.join(N)
    assert len(N) == NEW_LINES + 1 and 'm68k' not in t and t.count(TAG) == sum(TAG in l for l in N)
    back, src = strip_arms(t, 'sparc', TAG)
    assert back == main_text
    return t, {k + 1: src[k] for k in range(len(src))}


def unedit(text):
    """inverse of edit: drop the #if sparc arms and the plan 885 marker lines."""
    t, _ = strip_arms(text, 'sparc', TAG)
    assert TAG not in t and 'sparc' not in t
    return t


def expected_stderr(ctrl_err, lmap):
    s = ctrl_err.decode('latin1')
    found = [int(x) for x in re.findall(r'vm_kern\.c:(\d+):', s)]
    assert found == WARN_LINES and s.count('warning:') == 2 and 'error' not in s, found
    return re.sub(r'vm_kern\.c:(\d+):', lambda m: 'vm_kern.c:%d:' % lmap[int(m.group(1))], s).encode('latin1')


def symbol_gate(ctrl, new):
    """external text names and binding as in the control; the non-external symbols exactly LOCAL; external data names and
    offsets, COMMON names and sizes as in the control; undefined = the control's without GONE_UNDEF; sections __text/__data
    only; no duplicate names."""
    def pick(s):
        return dict(text_ext=sorted(n for n, k, ss, e, v in s if k == 'SECT' and ss == '__text' and e),
                    local=sorted((n, k, ss, v) for n, k, ss, e, v in s if not e),
                    data_ext=sorted((n, v) for n, k, ss, e, v in s if k == 'SECT' and ss == '__data' and e),
                    common=sorted((n, e, v) for n, k, ss, e, v in s if k == 'COMMON'),
                    undefined=sorted((n, e) for n, k, ss, e, v in s if k == 'UNDF'),
                    other=sorted({(k, ss) for n, k, ss, e, v in s if k not in ('SECT', 'COMMON', 'UNDF') or (k == 'SECT' and ss not in ('__text', '__data'))}))
    R, C = pick(new), pick(ctrl)
    names = [n for n, *_ in new]
    R['ok'] = (R['text_ext'] == C['text_ext'] and R['local'] == sorted(LOCAL) and R['data_ext'] == C['data_ext'] and R['common'] == C['common']
               and all(g in [x[0] for x in C['undefined']] for g in GONE_UNDEF)
               and R['undefined'] == sorted(x for x in C['undefined'] if x[0] not in GONE_UNDEF) and not R['other'] and len(names) == len(set(names)))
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


# ---- file parts ----
def cmd_stage():
    assert not os.path.exists(STAGE)
    bw = P.walk(BASE)
    assert bw[SRC] == sha(MAIN)
    shutil.copytree(BASE, STAGE, symlinks=False)
    p = os.path.join(STAGE, SRC)
    n, _ = edit(open(p, encoding='latin1').read(), open(M68K, encoding='latin1').read())
    with open(p, 'w', encoding='latin1', newline='') as f:
        f.write(n)
    vw = P.walk(STAGE)
    assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
    json.dump(dict(plan=885, base=BASE, stage=STAGE, m68k_overlay=[M68K, sha(M68K)], changed={SRC: [bw[SRC], vw[SRC]]}),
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
        f.write('# plan 885: the vm_kern.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), OUT))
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
    _, lmap = edit(open(MAIN, encoding='latin1').read(), open(M68K, encoding='latin1').read())
    S = collections.OrderedDict()
    S['control_sha_ok'] = sha(CTRL) == CTRL_SHA_FULL
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['output_manifest_ok'] = manifest_entry(rdir, 'stage/' + OUT) == (sha(p), os.path.getsize(p))
    S['tools_equal_to_control_run'] = open(os.path.join(rdir, 'tools.actual')).read() == open(CTRL_TOOLS).read()
    err = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read()
    S['stderr'] = err.decode('latin1')
    S['stderr_as_expected'] = err == expected_stderr(open(CTRL_ERR, 'rb').read(), lmap)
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
    S['gates_ok'] = (S['control_sha_ok'] and S['image_sha_ok'] and S['output_manifest_ok'] and S['tools_equal_to_control_run'] and S['stderr_as_expected']
                     and S['symbols']['ok'] and len(S['symbols']['text_ext']) == 13 and len(S['symbols']['common']) == 2 and len(S['symbols']['undefined']) == 43)
    S['supported'] = (S['gates_ok'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                      and S['placements'].get('__TEXT,__text') == hex(TEXT0) and S['placements'].get('__DATA,__data') is not None
                      and S['sections'] == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN]]
                      and S['function_sizes'] == [list(x) for x in ORIG_FUNCS])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=885, run=RID, stage=dict(path=STAGE, manifest_sha256=sha(STAGE + '.manifest.json')),
                   m68k_overlay=[M68K, sha(M68K)], main_file=[MAIN, sha(MAIN)], tag=TAG, mb_group=MB_GROUP,
                   objects=dict(probe=[p, sha(p)], control=[CTRL, sha(CTRL)]), control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py',
                                                                  'macho_obj.py')},
                   limits='SPARC only (m68k uses its plan 460 overlay with the swapfs check, x86 the 07 main file); the control is not recompiled '
                          '(same stage file, same tools); STABS not judged; the #if sparc arms and the find_space name (plan 460, D078) are inferred '
                          'from the bytes; byte agreement is not proof of the original source',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: v for k, v in S.items() if k not in ('functions', 'symbols')}, indent=1))


ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p886-cc', '08_build/runs/tools/m3p886-stage', 'V886__L2_175__vm_kern.o'
ADOPT_GATES = '08_build/artifacts/m3p886/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
KEY = OUT0
PROBE_REC = '09_validation/reconstruction/m5-sparc-vmkern-20261116.json'
KPROC_ADOPT = '09_validation/reconstruction/m5-sparc-kproc-adopt-20261116.json'
MCLOCK_ADOPT = '09_validation/reconstruction/m5-sparc-mclock-adopt-20261116.json'


def changes_886():
    """the recorded OBJECT_MATCH changes after plan 841, in order: plans 848 ... 880 (plans 882 and 884 add none)."""
    import m5_sparc_kproc as KP
    return KP.changes_884()


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 886 (D219): the vm_kern.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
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
    _, lmap = edit(open(MAIN, encoding='latin1').read(), open(M68K, encoding='latin1').read())
    S['stderr_equal_to_plan885_run'] = (open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read() == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read()
                                        == expected_stderr(open(CTRL_ERR, 'rb').read(), lmap))
    S['tools_equal_to_plan885_and_control_runs'] = (open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(pdir, 'tools.actual')).read()
                                                    == open(CTRL_TOOLS).read())
    S['file_identical_to_plan885_probe'] = sha(p) == sha(probe)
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
    S['provenance_ok'] = (len(prov) == 1 and len(prov[0]) == 7 and prov[0][1] == 'nextmach+mach4' and sha(MAIN) in prov[0][5] and sha(M68K) in prov[0][5]
                          and 'D219' in prov[0][5] and prov[0][3].startswith('mk-108.1/vm/vm_kern.c') and ('file SHA-256 ' + sha(OVL_FILE)) in prov[0][5])
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    import m5_sparc_mclock as MC
    import m5_sparc_kproc as KP
    v = N.apply_changes(MM.verdicts_now(), changes_886())
    zf = json.load(open(MM.ZEROFILL))
    cbi = KP.cbi_884(MC.cbi_882(VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, json.load(open(VB.NFSVN_REC))['summary'], N.KEY),
                                json.load(open(MCLOCK_ADOPT))['summary'], MC.KEY), json.load(open(KPROC_ADOPT))['summary'], KP.KEY)
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi, res)
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['l1']['verdict']]})
    S['expected'] = (S['output_manifest_ok'] and S['stderr_equal_to_plan885_run'] and S['tools_equal_to_plan885_and_control_runs']
                     and S['file_identical_to_plan885_probe'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                     and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                     and S['stage_plan'] == 886 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE and S['stage_replaced_count'] == 1
                     and S['gates_plan'] == 886 and sorted(S['gates']) == sorted(SV.GATE_NAMES + ['sparc848', 'sparc850', 'sparc853', 'sparc855', 'sparc857', 'sparc859',
                                                                                                'sparc861', 'sparc863', 'sparc865', 'sparc867', 'sparc870', 'sparc872',
                                                                                                'sparc874', 'sparc876', 'sparc880', 'sparc882', 'sparc884'])
                     and all(S['gates'].values()) and S['provenance_ok'] and S['modifications_rows'] == 1
                     and before == dict(OBJECT_MATCH=180, CODE_BSS_INFERRED=25, L1_RESOLVED_MATCH=2, remaining=14, total=221)
                     and after == dict(OBJECT_MATCH=181, CODE_BSS_INFERRED=25, L1_RESOLVED_MATCH=2, remaining=13, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=886, decision='D219', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)}, m68k_overlay={M68K: sha(M68K)},
                   objects=dict(adopted=[p, sha(p)], plan885_probe=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM,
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
                                                       '09_validation/reconstruction/m5-sparc-vmres-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-xdrmbuf-adopt-20261115.json', MCLOCK_ADOPT, KPROC_ADOPT,
                                                       VB.NFSVN_REC, PROBE_REC)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_vmkern.py', 'stage_sparc.py', 'm5_sparc_kproc.py', 'm5_sparc_mclock.py', 'm5_sparc_xdrmbuf.py', 'm5_sparc_vmres.py', 'm5_sparc_vfsdnlc.py', 'm5_sparc_kclock.py',
                                                                  'm5_sparc_initmain.py', 'm5_sparc_tcpin.py', 'm5_sparc_ufsvfsops.py', 'm5_sparc_ufsalloc.py',
                                                                  'm5_sparc_ufsinode.py', 'm5_sparc_ufsdir.py', 'm5_sparc_ufsvn.py', 'm5_sparc_vfsbio.py',
                                                                  'm5_sparc_nfsvn.py', 'm5_sparc_minimon.py', 'm5_sparc_specvn.py', 'm5_sparc_dsort.py',
                                                                  'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py')},
                   limits='SPARC only (m68k uses its plan 460 overlay with the swapfs check, x86 the 07 main file); STABS not judged; the #if '
                          'sparc arms and the find_space name (plan 460, D078) are inferred from the bytes; byte agreement is not proof of the '
                          'original source; m68k and x86 not compiled, their stages are shown unchanged by the gates',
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
