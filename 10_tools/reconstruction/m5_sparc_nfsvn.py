#!/usr/bin/env python3
"""m5_sparc_nfsvn.py -- plan 853 (M5-SPARC-36, D203): the SPARC overlay 07_kernel/v183.34/sparc/src/bsd/nfs/nfs_vnodeops.c
(the plan 851 n03 form: nfs_pagein without the breadDirect branch and the incore() call, line 486 in the _rwvp comparison
order rp->r_size > vnode_size; 20 lines marked plan 853 (SPARC)) compiled once from m3p853-stage (run m3p853-cc), compared
with the plan 851 n03 probe object, and its __bss placed by the plan 825 method (zerofill_sparc.analyse, unchanged) plus an
overlap check against the 21 plan 825 candidates and the plan 846 miniMon candidate.  The L1 verdict stays NOT_MATCH (bss
unverified); the classification CODE+BSS_INFERRED is recorded separately.

  python3 10_tools/reconstruction/m5_sparc_nfsvn.py adopt-cmd          (08_build/runs/tools/m3p853-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_nfsvn.py adopt-compare RECORD.json
"""
import sys, os, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_probe2 as Q

SRC = 'src/bsd/nfs/nfs_vnodeops.c'
MAIN = '07_kernel/' + SRC
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p853-cc', '08_build/runs/tools/m3p853-stage', 'V853__L2_357__nfs_vnodeops.o'
ADOPT_GATES = '08_build/artifacts/m3p853/gates/gates.json'
PROBE_RUN, PROBE_OUT = 'm5p851-sparc-n03', 'P851_n03__V815__L2_357__nfs_vnodeops.o'
CTRL_ERR = '08_build/runs/m3p815-cc/out/_log/436.err'
KEY = 'V815__L2_357__nfs_vnodeops.o'
BSS_ONLY = ['__DATA,__bss: unverified']
SPECVN = '09_validation/reconstruction/m5-sparc-specvn-adopt-20261114.json'
XDRMEM = '09_validation/reconstruction/m5-sparc-xdrmem-adopt-20261114.json'
NFSPAGEIN = '09_validation/reconstruction/m5-sparc-nfspagein-20261114.json'


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_nfsvn.py) ----
def apply_changes(v, changes):
    """{object: verdict} with each recorded change {object: [before, after]} of changes (in order) applied; each change must
    start from the verdict it records as before."""
    v = dict(v)
    for ch in changes:
        for k, (a, b) in ch.items():
            assert v[k] == a, (k, v[k], a)
            v[k] = b
    return v


def candidates(zf_objects, minimon_summary, minimon_key):
    """[(lo, hi, object)]: the plan 825 candidates and the plan 846 miniMon candidate (hex strings -> int)."""
    c = [(o['candidate'][0], o['candidate'][1], o['object']) for o in zf_objects if o.get('candidate')]
    assert minimon_summary['classification'] == 'CODE+BSS_INFERRED'
    lo, hi = (int(x, 16) for x in minimon_summary['bss']['candidate'])
    assert lo < hi and minimon_key not in [x[2] for x in c]
    return c + [(lo, hi, minimon_key)]


# ---- file parts ----
def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + KEY
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 853 (D203): the nfs_vnodeops.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
    print(p)


def cmd_adopt_compare(out):
    import zerofill_sparc as Z
    import m5_sparc_minimon as MM
    import m5_sparc_specvn as SV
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
    err = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read()
    S['stderr_equal_to_plan851_n03'] = err == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read()
    S['stderr_equal_to_control'] = err == open(CTRL_ERR, 'rb').read()
    S['tools_equal_to_plan851_n03'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(pdir, 'tools.actual')).read()
    S['file_identical_to_plan851_n03'] = sha(p) == sha(probe)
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
    S['provenance_ok'] = (len(prov) == 1 and len(prov[0]) == 7 and prov[0][1] == 'nextmach+derived' and sha(MAIN) in prov[0][2]
                          and ('file SHA-256 ' + sha(OVL_FILE)) in prov[0][5])
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    # bss: the plan 825 analysis of this one object, then the overlap with the 21 plan 825 candidates and miniMon
    zr = Z.analyse(O, KEY, p)
    zf = json.load(open(MM.ZEROFILL))
    mrec = json.load(open(SV.MINIMON))['summary']
    others = candidates(zf['objects'], mrec, MM.KEY)
    assert len(others) == 22 and KEY not in [x[2] for x in others]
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
    # tally from the records: verdicts up to plan 841, then the plan 848 and plan 850 changes
    v = apply_changes(MM.verdicts_now(), [json.load(open(SPECVN))['summary']['object_match']['changed'],
                                          json.load(open(XDRMEM))['summary']['object_match']['changed']])
    cbi0 = set(zf['summary']['code_bss_inferred']) | {MM.KEY}
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi0, res)
    assert v[KEY] == 'NOT_MATCH'
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi0 | ({KEY} if S['classification'] else set()), res)
    S['tally'] = dict(before=before, after=after, verdict=S['l1']['verdict'], classification=S['classification'])
    S['expected'] = (S['stderr_equal_to_plan851_n03'] and S['stderr_equal_to_control'] and S['tools_equal_to_plan851_n03']
                     and S['file_identical_to_plan851_n03'] and S['l1']['verdict'] == 'NOT_MATCH' and S['l1_bss_only']
                     and S['stage_plan'] == 853 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE
                     and S['gates_plan'] == 853 and sorted(S['gates']) == sorted(SV.GATE_NAMES + ['sparc848', 'sparc850']) and all(S['gates'].values())
                     and S['provenance_ok'] and S['modifications_rows'] == 1 and S['classification'] == 'CODE+BSS_INFERRED'
                     and before == dict(OBJECT_MATCH=168, CODE_BSS_INFERRED=22, L1_RESOLVED_MATCH=2, remaining=29, total=221)
                     and after == dict(OBJECT_MATCH=168, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=28, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=853, decision='D203', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)},
                   objects=dict(adopted=[p, sha(p)], plan851_n03=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, SV.MINIMON, SPECVN, XDRMEM, NFSPAGEIN)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_nfsvn.py', 'stage_sparc.py', 'zerofill_sparc.py', 'm5_sparc_minimon.py',
                                                                  'm5_sparc_specvn.py', 'm5_sparc_dsort.py', 'm5_sparc_probe.py', 'm5_sparc_probe2.py',
                                                                  'l1_sparc.py')},
                   bss_records=zr['records'],
                   limits='SPARC only (the x86 and m68k originals have the 07 form); the L1 verdict stays NOT_MATCH, CODE+BSS_INFERRED is a '
                          'diagnostic classification (plan 825), not OBJECT_MATCH; byte agreement is not proof of the original source spelling; '
                          'm68k and x86 not compiled, their stages are shown unchanged by the gates',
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
