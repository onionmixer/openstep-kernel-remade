#!/usr/bin/env python3
"""m5_sparc_mclock.py -- plan 881 (M5-SPARC-64): SPARC probe of kern/mach_clock.c without time_of_boot and its two
adjustments (the x86-only plan 235 lines), as the m68k overlay of plan 473: d01 = the three plan 473 groups at the same
places with #ifndef sparc / plan 881 (SPARC).  The SPARC original has no _time_of_boot and a 400 B clock_interrupt.
The probe leaves 07 unchanged; SPARC only.
  python3 10_tools/reconstruction/m5_sparc_mclock.py stage          (08_build/runs/tools/m5p881-stage)
  python3 10_tools/reconstruction/m5_sparc_mclock.py cmd            (08_build/runs/tools/m5p881-sparc-1.cmd)
  python3 10_tools/reconstruction/m5_sparc_mclock.py compare RECORD.json
Plan 882 (D217): the d01 text is in 07_kernel/v183.34/sparc/src/kern/mach_clock.c (markers plan 882 (SPARC)); run m3p882-cc
compiles it once from m3p882-stage; the __bss is placed by the plan 825 method (zerofill_sparc.analyse, unchanged) with an
overlap check against the 23 earlier candidates, classification CODE+BSS_INFERRED (the L1 verdict stays NOT_MATCH).
  python3 10_tools/reconstruction/m5_sparc_mclock.py adopt-cmd         (08_build/runs/tools/m3p882-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_mclock.py adopt-compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P

BASE = '08_build/runs/tools/m3p876-stage'
STAGE = '08_build/runs/tools/m5p881-stage'
SRC = 'src/kern/mach_clock.c'
MAIN = '07_kernel/' + SRC
M68K = '07_kernel/v183.34/m68k/' + SRC
OUT0 = 'V815__L2_339__mach_clock.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_339__mach_clock.o'
CTRL_SHA_FULL = '18a1f212a2efc5125d2ef5df20a9254700dca0293599d41772b88e593e983110'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p832-cc/out/_log/416.err'
RID, OUT = 'm5p881-sparc-1', 'P881__L2_339__mach_clock.o'
LINES = [63, 182, 187]                                # 07 lines of time_of_boot and its two adjustments
ANCHOR = {63: 'unsigned long long\ttime_of_boot;\t/* plan 235: adjusted with timedelta */',
          182: '\t\t    time_of_boot -= tickdelta * 1000;\t/* plan 235 */', 187: '\t\t    time_of_boot += tickdelta * 1000;\t/* plan 235 */'}
M68K_MARK = ('#ifndef\tm68k\t/* plan 473 (m68k): no _time_of_boot in the m68k original */', '#endif\t/* plan 473 (m68k) */')
SPARC_MARK = ('#ifndef\tsparc\t/* plan 881 (SPARC): no _time_of_boot in the SPARC original */', '#endif\t/* plan 881 (SPARC) */')
MARKED = [63, 65, 184, 186, 191, 193]                 # 1-based marker lines of the edited text (= the m68k overlay's)
MAIN_LINES, NEW_LINES = 382, 388
TEXT0, TEXT_LEN, DATA0, DATA_LEN = 0xf00697b8, 1448, 0xf010fbe0, 59
ORIG_FUNCS = [('_clock_interrupt', 400), ('_service_timer', 104), ('_init_timeout_element', 32), ('_set_timeout', 132), ('_reset_timeout', 140),
              ('_init_timeout', 20), ('_host_get_time', 76), ('_host_set_time', 120), ('_host_adjust_time', 280), ('_mach_clock_bootstrap', 144)]
LOCAL = [('_service_timer', 'SECT', '__text', 400), ('_timer_lock', 'SECT', '__bss', 0)]
GONE_COMMON = ['_time_of_boot']
BSS_ONLY = ['__DATA,__bss: unverified']


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_mclock.py) ----
def groups(main_text, mark):
    """the 07 main text with each LINES line between mark[0] and mark[1]."""
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '', 'lines'
    assert all(L[k - 1] == v for k, v in ANCHOR.items()) and sum('time_of_boot' in l for l in L) == 3, 'anchors'
    for k in reversed(LINES):
        L = L[:k - 1] + [mark[0], L[k - 1], mark[1]] + L[k:]
    return '\n'.join(L)


def edit(main_text, m68k_text):
    """d01: asserts that the m68k overlay is exactly the 07 main file with the plan 473 groups, then the same groups for SPARC."""
    assert 'sparc' not in main_text and 'plan 881' not in main_text and 'plan 473 (m68k)' not in main_text
    assert groups(main_text, M68K_MARK) == m68k_text, 'the m68k overlay is not the 07 main file with the plan 473 groups'
    t = groups(main_text, SPARC_MARK)
    N = t.split('\n')
    assert len(N) == NEW_LINES + 1 and [i + 1 for i, l in enumerate(N) if 'plan 881' in l] == MARKED and t.count('plan 881') == 6
    assert 'plan 473 (m68k)' not in t
    return t


def unedit(text):
    """inverse of edit: drop each marker pair around exactly one ANCHOR line, in order."""
    L = text.split('\n')
    out, i, seen = [], 0, []
    while i < len(L):
        if L[i] == SPARC_MARK[0]:
            assert i + 2 < len(L) and L[i + 2] == SPARC_MARK[1] and 'time_of_boot' in L[i + 1], ('group', i + 1)
            out.append(L[i + 1])
            seen.append(L[i + 1])
            i += 3
            continue
        assert 'plan 881' not in L[i], ('marker', i + 1)
        out.append(L[i])
        i += 1
    assert seen == [ANCHOR[k] for k in LINES], seen
    return '\n'.join(out)


def symbol_gate(ctrl, new):
    """external text names and binding as in the control (offsets by the original sizes); the non-external symbols exactly
    LOCAL (name, kind, section, offset); external data names and offsets as in the control; COMMON = the control's without
    GONE_COMMON (names and sizes); undefined names and binding as in the control; sections __text/__data/__bss only; no
    duplicate names."""
    def pick(s):
        return dict(text_ext=sorted(n for n, k, ss, e, v in s if k == 'SECT' and ss == '__text' and e),
                    local=sorted((n, k, ss, v) for n, k, ss, e, v in s if not e),
                    data_ext=sorted((n, v) for n, k, ss, e, v in s if k == 'SECT' and ss == '__data' and e),
                    common=sorted((n, e, v) for n, k, ss, e, v in s if k == 'COMMON'),
                    undefined=sorted((n, e) for n, k, ss, e, v in s if k == 'UNDF'),
                    other=sorted({(k, ss) for n, k, ss, e, v in s if k not in ('SECT', 'COMMON', 'UNDF') or (k == 'SECT' and ss not in ('__text', '__data', '__bss'))}))
    R, C = pick(new), pick(ctrl)
    names = [n for n, *_ in new]
    R['ok'] = (R['text_ext'] == C['text_ext'] and R['local'] == sorted(LOCAL) and R['data_ext'] == C['data_ext']
               and all(any(n == g for n, e, v in C['common']) for g in GONE_COMMON)
               and R['common'] == sorted(x for x in C['common'] if x[0] not in GONE_COMMON)
               and R['undefined'] == C['undefined'] and not R['other'] and len(names) == len(set(names)))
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
    n = edit(open(p, encoding='latin1').read(), open(M68K, encoding='latin1').read())
    with open(p, 'w', encoding='latin1', newline='') as f:
        f.write(n)
    vw = P.walk(STAGE)
    assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
    json.dump(dict(plan=881, base=BASE, stage=STAGE, m68k_overlay=[M68K, sha(M68K)], changed={SRC: [bw[SRC], vw[SRC]]}),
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
        f.write('# plan 881: the mach_clock.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), OUT))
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
                     and S['symbols']['ok'] and len(S['symbols']['text_ext']) == 9 and len(S['symbols']['data_ext']) == 8
                     and len(S['symbols']['common']) == 1 and len(S['symbols']['undefined']) == 25)
    S['text_data_supported'] = (S['gates_ok'] and S['l1']['reasons'] in ([], BSS_ONLY)
                                and S['placements'].get('__TEXT,__text') == hex(TEXT0) and S['placements'].get('__DATA,__data') == hex(DATA0)
                                and S['sections'] == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN], ['__DATA', '__bss', 4]]
                                and S['function_sizes'] == [list(x) for x in ORIG_FUNCS]
                                and all(f['verdict'] != 'DIFF' and f['bytes'] == 0 and f['refs_differ'] == 0 for f in S['functions']))
    S['bss_only_unverified'] = S['text_data_supported'] and S['l1']['reasons'] == BSS_ONLY
    S['supported'] = S['text_data_supported'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=881, run=RID, stage=dict(path=STAGE, manifest_sha256=sha(STAGE + '.manifest.json')),
                   m68k_overlay=[M68K, sha(M68K)], main_file=[MAIN, sha(MAIN)], markers=list(SPARC_MARK), marked_lines=MARKED,
                   objects=dict(probe=[p, sha(p)], control=[CTRL, sha(CTRL)]), control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_mclock.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py',
                                                                  'macho_obj.py')},
                   limits='SPARC only (m68k uses its plan 473 overlay, x86 the 07 main file with time_of_boot); the control is not recompiled (same '
                          'stage file, same tools); STABS not judged; the #ifndef sparc arm is inferred from the bytes; __bss placement is not '
                          'judged here (deferred to the adoption step); byte agreement is not proof of the original source',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: v for k, v in S.items() if k not in ('functions', 'symbols')}, indent=1))


ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p882-cc', '08_build/runs/tools/m3p882-stage', 'V882__L2_339__mach_clock.o'
ADOPT_GATES = '08_build/artifacts/m3p882/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
KEY = OUT0
PROBE_REC = '09_validation/reconstruction/m5-sparc-mclock-20261115.json'
XDRMBUF_ADOPT = '09_validation/reconstruction/m5-sparc-xdrmbuf-adopt-20261115.json'
MINIMON_ADOPT = '09_validation/reconstruction/m5-sparc-minimon-adopt-20261114.json'


def changes_882():
    """the recorded OBJECT_MATCH changes after plan 841, in order: plans 848 ... 876 and 880."""
    import m5_sparc_xdrmbuf as XB
    return XB.changes_880() + [json.load(open(XDRMBUF_ADOPT))['summary']['object_match']['changed']]


def cbi_882(cbi_before, mclock_summary, mclock_key):
    """plan 882: the CODE+BSS_INFERRED set after plan 882: the set before (cbi_now: plan 825, miniMon, nfs_vnodeops) and
    mach_clock when the plan 882 record classifies it so (and its L1 verdict stays NOT_MATCH)."""
    assert mclock_key not in cbi_before
    if mclock_summary['classification'] != 'CODE+BSS_INFERRED':
        return set(cbi_before)
    assert mclock_summary['l1']['verdict'] == 'NOT_MATCH'
    return set(cbi_before) | {mclock_key}


def bss_candidates(zf_objects, minimon_summary, minimon_key, nfsvn_summary, nfsvn_key):
    """[(lo, hi, object)]: the 21 plan 825 candidates, the plan 846 miniMon and the plan 853 nfs_vnodeops candidates."""
    c = [(o['candidate'][0], o['candidate'][1], o['object']) for o in zf_objects if o.get('candidate')]
    for s, k in ((minimon_summary, minimon_key), (nfsvn_summary, nfsvn_key)):
        assert s['classification'] == 'CODE+BSS_INFERRED' and k not in [x[2] for x in c]
        lo, hi = (int(x, 16) for x in s['bss']['candidate'])
        assert lo < hi
        c.append((lo, hi, k))
    return c


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 882 (D217): the mach_clock.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
    print(p)


def cmd_adopt_compare(out):
    import zerofill_sparc as Z
    import m5_sparc_minimon as MM
    import m5_sparc_specvn as SV
    import m5_sparc_nfsvn as N
    import m5_sparc_vfsbio as VB
    import m5_sparc_probe2 as Q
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
    S['stderr_equal_to_plan881_run'] = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read() == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() == b''
    S['tools_equal_to_plan881_and_control_runs'] = (open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(pdir, 'tools.actual')).read()
                                                    == open(CTRL_TOOLS).read())
    S['file_identical_to_plan881_probe'] = sha(p) == sha(probe)
    S['l1'] = Q.l1(O, p)
    S['l1_bss_only'] = S['l1']['reasons'] == BSS_ONLY and all(f[1] != 'DIFF' for f in S['l1']['not_match_functions'])
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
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
    S['provenance_ok'] = (len(prov) == 1 and len(prov[0]) == 7 and prov[0][1] == 'mach4' and sha(MAIN) in prov[0][5] and 'D217' in prov[0][5]
                          and prov[0][3].startswith('mach4/kernel/kern/mach_clock.c') and ('file SHA-256 ' + sha(OVL_FILE)) in prov[0][5])
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    # bss: the plan 825 analysis of this one object, then the overlap with the 21 plan 825 candidates, miniMon and nfs_vnodeops
    zr = Z.analyse(O, KEY, p)
    zf = json.load(open(MM.ZEROFILL))
    mrec = json.load(open(MINIMON_ADOPT))['summary']
    nrec = json.load(open(VB.NFSVN_REC))['summary']
    others = bss_candidates(zf['objects'], mrec, MM.KEY, nrec, N.KEY)
    assert len(others) == 23 and KEY not in [x[2] for x in others]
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
    v = N.apply_changes(MM.verdicts_now(), changes_882())
    cbi = VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, nrec, N.KEY)
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi_882(cbi, S, KEY), res)
    S['tally'] = dict(before=before, after=after, verdict=S['l1']['verdict'], classification=S['classification'])
    S['expected'] = (S['output_manifest_ok'] and S['stderr_equal_to_plan881_run'] and S['tools_equal_to_plan881_and_control_runs']
                     and S['file_identical_to_plan881_probe'] and S['l1']['verdict'] == 'NOT_MATCH' and S['l1_bss_only']
                     and S['placements'].get('__TEXT,__text') == hex(TEXT0) and S['placements'].get('__DATA,__data') == hex(DATA0)
                     and S['stage_plan'] == 882 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE and S['stage_replaced_count'] == 1
                     and S['gates_plan'] == 882 and sorted(S['gates']) == sorted(SV.GATE_NAMES + ['sparc848', 'sparc850', 'sparc853', 'sparc855', 'sparc857', 'sparc859',
                                                                                                'sparc861', 'sparc863', 'sparc865', 'sparc867', 'sparc870', 'sparc872',
                                                                                                'sparc874', 'sparc876', 'sparc880'])
                     and all(S['gates'].values()) and S['provenance_ok'] and S['modifications_rows'] == 1
                     and S['bss']['conclusion'] == 'reference-inferred' and not S['bss']['split_single'] and S['bss']['negative_check']['detected']
                     and S['bss']['candidate'] == ['0xf012f680', '0xf012f684'] and S['placements'].get('__DATA,__bss') == '0xf012f680'
                     and S['classification'] == 'CODE+BSS_INFERRED'
                     and before == dict(OBJECT_MATCH=180, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=16, total=221)
                     and after == dict(OBJECT_MATCH=180, CODE_BSS_INFERRED=24, L1_RESOLVED_MATCH=2, remaining=15, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=882, decision='D217', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)},
                   objects=dict(adopted=[p, sha(p)], plan881_probe=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM, MINIMON_ADOPT,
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
                                                       '09_validation/reconstruction/m5-sparc-vmres-adopt-20261115.json', XDRMBUF_ADOPT, VB.NFSVN_REC, PROBE_REC)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_mclock.py', 'stage_sparc.py', 'zerofill_sparc.py', 'm5_sparc_xdrmbuf.py',
                                                                  'm5_sparc_vmres.py', 'm5_sparc_vfsdnlc.py', 'm5_sparc_kclock.py', 'm5_sparc_initmain.py',
                                                                  'm5_sparc_tcpin.py', 'm5_sparc_ufsvfsops.py', 'm5_sparc_ufsalloc.py', 'm5_sparc_ufsinode.py',
                                                                  'm5_sparc_ufsdir.py', 'm5_sparc_ufsvn.py', 'm5_sparc_vfsbio.py', 'm5_sparc_nfsvn.py',
                                                                  'm5_sparc_minimon.py', 'm5_sparc_specvn.py', 'm5_sparc_dsort.py', 'm5_sparc_probe.py',
                                                                  'm5_sparc_probe2.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py')},
                   bss_records=zr['records'],
                   limits='SPARC only (m68k uses its plan 473 overlay, x86 the 07 main file with time_of_boot); the L1 verdict stays NOT_MATCH, '
                          'CODE+BSS_INFERRED is a diagnostic classification (plan 825), not OBJECT_MATCH; the #ifndef sparc arm is inferred from '
                          'the bytes; byte agreement is not proof of the original source; m68k and x86 not compiled, their stages are shown '
                          'unchanged by the gates',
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
