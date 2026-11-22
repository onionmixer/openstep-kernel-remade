#!/usr/bin/env python3
"""m5_sparc_minimon.py -- plan 846 (M5-SPARC-29, D200): the SPARC overlay 07_kernel/v183.34/sparc/src/kern/miniMon.c
(the plan 845 u03 form: safe_prf *p++ = '\\0', no empty do-while(0) in miniMonLoop) compiled once from m3p846-stage (run
m3p846-cc), compared with the plan 845 u03 probe object, and its __bss placed by the plan 825 method
(zerofill_sparc.analyse, unchanged) plus an overlap check against the 21 plan 825 candidates.  The L1 verdict stays
NOT_MATCH (bss unverified); the classification CODE+BSS_INFERRED is recorded separately.

  python3 10_tools/reconstruction/m5_sparc_minimon.py adopt-cmd          (08_build/runs/tools/m3p846-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_minimon.py adopt-compare RECORD.json
"""
import sys, os, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_probe2 as Q

SRC = 'src/kern/miniMon.c'
MAIN = '07_kernel/' + SRC
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p846-cc', '08_build/runs/tools/m3p846-stage', 'V846__L2_341__miniMon.o'
ADOPT_GATES = '08_build/artifacts/m3p846/gates/gates.json'
PROBE_RUN, PROBE_OUT = 'm5p845-sparc-u03', 'p845_u03__V815__L2_341__miniMon.o'
KEY = 'V815__L2_341__miniMon.o'
BSS_ONLY = ['__DATA,__bss: unverified']
ADOPT815 = '09_validation/reconstruction/m3-sparc-adopt-20261113.json'
DSORT_ADOPT = '09_validation/reconstruction/m5-sparc-dsort-adopt-20261114.json'
ZEROFILL = '09_validation/reconstruction/m5-sparc-zerofill-20261114.json'
L1RESOLVE = '09_validation/reconstruction/m5-sparc-l1resolve-20261114.json'
GATE_NAMES = ['g1', 'm68k', 'm68k822', 'm68k822_manifest', 'm68k824', 'm68k824_manifest', 'm68k830', 'm68k830_manifest', 'm68k832',
              'm68k832_manifest', 'm68k837', 'm68k837_manifest', 'sparc811', 'sparc815', 'sparc822', 'sparc824', 'sparc828', 'sparc830',
              'sparc832', 'sparc834', 'sparc837', 'sparc839', 'sparc841', 'x86']


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_minimon.py) ----
def overlaps(cand, others):
    """names of the half-open ranges in others ([(lo, hi, name)]) that overlap cand = (lo, hi); touching is no overlap."""
    return sorted(n for lo, hi, n in others if max(cand[0], lo) < min(cand[1], hi))


def tally(verdicts, cbi, resolved):
    """{object: L1 verdict} with the CODE+BSS_INFERRED and L1_RESOLVED_MATCH sets (disjoint from each other and from
    OBJECT_MATCH) -> counts."""
    om = {k for k, v in verdicts.items() if v == 'OBJECT_MATCH'}
    assert not (om & cbi) and not (om & resolved) and not (cbi & resolved), (om & cbi, om & resolved, cbi & resolved)
    assert cbi <= set(verdicts) and resolved <= set(verdicts)
    return dict(OBJECT_MATCH=len(om), CODE_BSS_INFERRED=len(cbi), L1_RESOLVED_MATCH=len(resolved),
                remaining=len(verdicts) - len(om) - len(cbi) - len(resolved), total=len(verdicts))


# ---- file parts ----
def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + KEY
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 846 (D200): the miniMon.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
    print(p)


def verdicts_now():
    """{object: L1 verdict}: the plan 815 rows with the recorded changes up to plan 841 applied."""
    import m5_sparc_dsort as D
    v = {r['output']: r['verdict'] for r in json.load(open(ADOPT815))['rows']}
    assert len(v) == 221
    for c in D.changes() + (DSORT_ADOPT,):
        for k, (a, b) in json.load(open(c))['summary']['object_match']['changed'].items():
            assert k in v
            v[k] = b
    return v


def cmd_adopt_compare(out):
    import zerofill_sparc as Z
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
    pdir = os.path.join('08_build/runs', PROBE_RUN)
    probe = os.path.join(pdir, 'out', PROBE_OUT)
    S = collections.OrderedDict()
    S['stderr_equal_to_plan845_u03'] = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read() == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read()
    S['tools_equal_to_plan845_u03'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(pdir, 'tools.actual')).read()
    S['file_identical_to_plan845_u03'] = sha(p) == sha(probe)
    S['l1'] = Q.l1(O, p)
    S['l1_bss_only'] = S['l1']['reasons'] == BSS_ONLY and all(f[1] != 'DIFF' for f in S['l1']['not_match_functions'])
    sm = json.load(open(ADOPT_STAGE + '.manifest.json'))
    S['stage_plan'] = sm['plan']
    S['stage_precheck'] = [x['check'] for x in sm['precheck'] if x['ok']]
    S['stage_precheck_ok'] = len(sm['precheck']) == 3 and all(x['ok'] for x in sm['precheck'])
    S['stage_origin'] = {e[0]: e[1] for e in sm['files']}[SRC]
    G = json.load(open(ADOPT_GATES))
    S['gates_plan'] = G['plan']
    S['gates'] = {k: v['ok'] for k, v in G['gates'].items()}
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l.startswith(OVL_FILE + '\t')]
    S['provenance_ok'] = (len(prov) == 1 and len(prov[0]) == 7 and prov[0][1] == 'authored' and ('file SHA-256 ' + sha(OVL_FILE)) in prov[0][5]
                          and sha(MAIN) in prov[0][5])
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    # bss: the plan 825 analysis of this one object, then the overlap with the 21 plan 825 candidates
    zr = Z.analyse(O, KEY, p)
    zf = json.load(open(ZEROFILL))
    others = [(o['candidate'][0], o['candidate'][1], o['object']) for o in zf['objects'] if o.get('candidate')]
    assert len(others) == 21 and KEY not in [x[2] for x in others]
    over = overlaps(zr['candidate'], others) if 'candidate' in zr else None
    zr['checks']['no_candidate_overlap'] = over == []
    ok = S['l1_bss_only'] and all(zr['checks'].values()) and not zr['problems']
    single = Z.split_single(ok, zr['negative_check']['detected'], zr['records'])
    concl = Z.conclude(ok, zr['negative_check']['detected'], single)
    S['bss'] = dict(candidate=[hex(x) for x in zr.get('candidate', [])], references=zr['references'], kinds=zr['kinds'], checks=dict(zr['checks']),
                    overlapping=over, negative_check=zr['negative_check'], checks_ok=ok, split_single=single, conclusion=concl)
    S['classification'] = 'CODE+BSS_INFERRED' if concl in ('reference-inferred', 'reference-inferred-single') else None
    # tally from the records
    v = verdicts_now()
    cbi0 = set(zf['summary']['code_bss_inferred'])
    res = set(json.load(open(L1RESOLVE))['summary']['l1_resolved_match'])
    before = tally(v, cbi0, res)
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = tally(v2, cbi0 | ({KEY} if S['classification'] else set()), res)
    S['tally'] = dict(before=before, after=after, verdict=S['l1']['verdict'], classification=S['classification'])
    S['expected'] = (S['stderr_equal_to_plan845_u03'] and S['tools_equal_to_plan845_u03'] and S['file_identical_to_plan845_u03']
                     and S['l1']['verdict'] == 'NOT_MATCH' and S['l1_bss_only'] and S['stage_plan'] == 846 and S['stage_precheck_ok']
                     and S['stage_origin'] == OVL_FILE and S['gates_plan'] == 846 and sorted(S['gates']) == GATE_NAMES and all(S['gates'].values())
                     and S['provenance_ok'] and S['modifications_rows'] == 1 and S['classification'] == 'CODE+BSS_INFERRED'
                     and before == dict(OBJECT_MATCH=166, CODE_BSS_INFERRED=21, L1_RESOLVED_MATCH=2, remaining=32, total=221)
                     and after == dict(OBJECT_MATCH=166, CODE_BSS_INFERRED=22, L1_RESOLVED_MATCH=2, remaining=31, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=846, decision='D200', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)},
                   objects=dict(adopted=[p, sha(p)], plan845_u03=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, inputs={x: sha(x) for x in (ADOPT815, DSORT_ADOPT, ZEROFILL, L1RESOLVE)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_minimon.py', 'stage_sparc.py', 'zerofill_sparc.py', 'm5_sparc_dsort.py',
                                                                  'm5_sparc_probe.py', 'm5_sparc_probe2.py', 'l1_sparc.py')},
                   bss_records=zr['records'],
                   limits='SPARC only (the x86 and m68k originals keep the empty loop); the L1 verdict stays NOT_MATCH, CODE+BSS_INFERRED is a '
                          'diagnostic classification (plan 825), not OBJECT_MATCH; byte agreement is not proof of the original source spelling',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: x for k, x in S.items() if k not in ('gates',)}, indent=1))
    assert S['expected']


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['adopt-cmd']:
        cmd_adopt_cmd()
    elif len(a) == 2 and a[0] == 'adopt-compare':
        cmd_adopt_compare(a[1])
    else:
        sys.exit(__doc__)
