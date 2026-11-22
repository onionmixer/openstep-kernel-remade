#!/usr/bin/env python3
"""m5_sparc_specvn.py -- plan 848 (M5-SPARC-31, D201): the 183.34 common overlay
07_kernel/v183.34/common/src/bsd/specfs/spec_vnodeops.c (the spec_open VBLK case of plan 847 s01) compiled once for SPARC
(m3p848-cc from m3p848-stage) and m68k (m4p848-cc from m4p848-stage), compared with the plan 847 s01 objects (canon,
obj_sig, STABS through the composed line map) and, for m68k, with M5_spec_vnodeops.o.

  python3 10_tools/reconstruction/m5_sparc_specvn.py adopt-cmd          (08_build/runs/tools/m3p848-cc.cmd, m4p848-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_specvn.py adopt-compare RECORD.json
"""
import sys, os, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_probe2 as Q

SRC = 'src/bsd/specfs/spec_vnodeops.c'
MAIN = '07_kernel/' + SRC
OVL = '07_kernel/v183.34/common/' + SRC
ADOPT = {'sparc': ('m3p848-cc', '08_build/runs/tools/m3p848-stage', 'V848__', 'V815__'),
         'm68k': ('m4p848-cc', '08_build/runs/tools/m4p848-stage', 'M848_', 'M5_')}
PROBE = {'sparc': ('m5p847-sparc-s01', 'p847_s01__V815__L2_307__spec_vnodeops.o'), 'm68k': ('m5p847-m68k-s01', 'p847_s01__M5_spec_vnodeops.o')}
M5REF = '08_build/runs/m7p787-cc1/out/M5_spec_vnodeops.o'
ADOPT_GATES = '08_build/artifacts/m3p848/gates/gates.json'
KEY = 'V815__L2_307__spec_vnodeops.o'
MINIMON = '09_validation/reconstruction/m5-sparc-minimon-adopt-20261114.json'
PAD_AT = 247                       # plan 847 s01 line 247 is its padding comment (not adopted)
GATE_NAMES = ['g1', 'm68k', 'm68k822', 'm68k822_manifest', 'm68k824', 'm68k824_manifest', 'm68k830', 'm68k830_manifest', 'm68k832',
              'm68k832_manifest', 'm68k837', 'm68k837_manifest', 'm68k848', 'sparc811', 'sparc815', 'sparc822', 'sparc824', 'sparc828', 'sparc830',
              'sparc832', 'sparc834', 'sparc837', 'sparc839', 'sparc841', 'sparc846', 'x86']


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure part (tested by test_m5_sparc_specvn.py) ----
def line_map(stage_text):
    """staged line -> plan 847 s01 file line: through view_lines to the view line k, then k (k < PAD_AT) or k + 1."""
    import common_18334 as C18
    out = {}
    for k, n in enumerate(C18.view_lines(stage_text), 1):
        out[n] = k if k < PAD_AT else k + 1
    return out


# ---- file parts ----
def adopt_line(arch):
    rid, st, new, old = ADOPT[arch]
    _, t = P.compile_line(open(P.CMDS[arch]).read().split('\n'), SRC)
    u = list(t)
    o = u[u.index('-o') + 1]
    assert o.startswith('stage/' + old), o
    u[u.index('-o') + 1] = 'stage/' + new + o[len('stage/' + old):]
    return t, u


def cmd_adopt_cmd():
    for arch in ('sparc', 'm68k'):
        t, u = adopt_line(arch)
        p = os.path.join('08_build/runs/tools', ADOPT[arch][0] + '.cmd')
        assert not os.path.exists(p), p
        with open(p, 'w') as f:
            f.write('# plan 848 (D201): the spec_vnodeops.c line of %s with the output prefix %s -> %s only\n%s\nEXPECT %s\n'
                    % (P.CMDS[arch], ADOPT[arch][3], ADOPT[arch][2], ' '.join(u), u[u.index('-o') + 1][len('stage/'):]))
        print(p)


def cmd_adopt_compare(out):
    import m5_sparc_probe3 as V
    import m5_sparc_minimon as MM
    import zerofill_sparc as Z
    O = P.OrigImg('sparc')
    rows = collections.OrderedDict()
    for arch in ('sparc', 'm68k'):
        rid, st = ADOPT[arch][:2]
        rdir = os.path.join('08_build/runs', rid)
        for f in ('DONE', 'output.manifest', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
            assert os.path.exists(os.path.join(rdir, f)), (rid, f)
        assert not os.path.exists(os.path.join(rdir, 'FAILED'))
        assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
        assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
        assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == st
        assert open(os.path.join(rdir, 'out', '_log', 'status')).read().split() == ['00', '0'], rid
        t, u = adopt_line(arch)
        p = os.path.join(rdir, 'out', u[u.index('-o') + 1][len('stage/'):])
        prd = os.path.join('08_build/runs', PROBE[arch][0])
        q = os.path.join(prd, 'out', PROBE[arch][1])
        r = dict(object=p, sha256=sha(p), probe=q, probe_sha256=sha(q),
                 canon_equal_probe=P.canon(p) == P.canon(q), sig_equal_probe=P.obj_sig(p) == P.obj_sig(q),
                 stderr=open(os.path.join(rdir, 'out', '_log', '00.err')).read(),
                 tools_equal_probe=open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(prd, 'tools.actual')).read(),
                 stabs=V.stabs_check(p, q, line_map(open(os.path.join(st, SRC), encoding='latin1').read())))
        if arch == 'sparc':
            r['l1'] = Q.l1(O, p)
        else:
            r.update(reference=M5REF, canon_equal_ref=P.canon(p) == P.canon(M5REF), sig_equal_ref=P.obj_sig(p) == P.obj_sig(M5REF))
        rows[arch] = r
    sm = {a: json.load(open(ADOPT[a][1] + '.manifest.json')) for a in ADOPT}
    G = json.load(open(ADOPT_GATES))
    S = collections.OrderedDict()
    S['stderr_empty'] = {a: r['stderr'] == '' for a, r in rows.items()}
    S['tools_equal_probe'] = {a: r['tools_equal_probe'] for a, r in rows.items()}
    S['equal_to_probe'] = {a: r['canon_equal_probe'] and r['sig_equal_probe'] for a, r in rows.items()}
    S['stabs'] = {a: r['stabs'] for a, r in rows.items()}
    S['sparc_l1'] = rows['sparc']['l1']
    S['m68k_equal_to_reference'] = rows['m68k']['canon_equal_ref'] and rows['m68k']['sig_equal_ref']
    S['stage_precheck'] = sm['sparc']['plan'] == 848 and len(sm['sparc']['precheck']) == 3 and all(x['ok'] for x in sm['sparc']['precheck'])
    S['stage_origins'] = {a: {e[0]: e[1] for e in sm[a]['files']}[SRC] for a in ADOPT}
    S['gates_plan'] = G['plan']
    S['gates'] = {k: v['ok'] for k, v in G['gates'].items()}
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l.startswith(OVL + '\t')]
    S['provenance_ok'] = (len(prov) == 1 and len(prov[0]) == 7 and prov[0][1] == 'nextmach+derived' and sha(MAIN) in prov[0][2]
                          and ('file SHA-256 ' + sha(OVL)) in prov[0][5])
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/common/' + SRC + '`') in l)
    # tally: the plan 815 rows with the changes up to plan 841, the classification sets (825 + 846's miniMon, 826), this row
    v = MM.verdicts_now()
    zf = json.load(open(MM.ZEROFILL))
    mrec = json.load(open(MINIMON))['summary']
    cbi = set(zf['summary']['code_bss_inferred']) | ({MM.KEY} if mrec['classification'] == 'CODE+BSS_INFERRED' else set())
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    v2 = dict(v)
    assert v2[KEY] == 'NOT_MATCH'
    v2[KEY] = S['sparc_l1']['verdict']
    after = MM.tally(v2, cbi, res)
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['sparc_l1']['verdict']]})
    S['expected'] = (all(S['stderr_empty'].values()) and all(S['tools_equal_probe'].values()) and all(S['equal_to_probe'].values())
                     and all(x['ok'] for x in S['stabs'].values()) and S['sparc_l1']['verdict'] == 'OBJECT_MATCH' and not S['sparc_l1']['reasons']
                     and S['m68k_equal_to_reference'] and S['stage_precheck'] and S['stage_origins'] == {'sparc': OVL, 'm68k': OVL}
                     and S['gates_plan'] == 848 and sorted(S['gates']) == GATE_NAMES and all(S['gates'].values()) and S['provenance_ok']
                     and S['modifications_rows'] == 1
                     and before == dict(OBJECT_MATCH=166, CODE_BSS_INFERRED=22, L1_RESOLVED_MATCH=2, remaining=31, total=221)
                     and after == dict(OBJECT_MATCH=167, CODE_BSS_INFERRED=22, L1_RESOLVED_MATCH=2, remaining=30, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=848, decision='D201', runs={a: x[0] for a, x in ADOPT.items()},
                   stages={a: dict(path=x[1], manifest_sha256=sha(x[1] + '.manifest.json')) for a, x in ADOPT.items()},
                   overlay={OVL: sha(OVL)}, main_file={MAIN: sha(MAIN)}, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), gates=G,
                   inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, MINIMON)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_specvn.py', 'common_18334.py', 'stage_sparc.py', 'stage_m68k.py',
                                                                  'm5_sparc_probe3.py', 'm5_sparc_minimon.py', 'm5_sparc_probe.py', 'm5_sparc_probe2.py', 'l1_sparc.py')},
                   limits='canon/obj_sig compare executable content without STABS, STABS checked separately by the composed line map; x86 builds '
                          'use the 07 main tree (unchanged), covered by the stage gates; byte agreement is not proof of the original source',
                   summary=S, rows=rows), open(out, 'w'), indent=1)
    print(json.dumps({k: x for k, x in S.items() if k != 'gates'}, indent=1))
    assert S['expected']


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['adopt-cmd']:
        cmd_adopt_cmd()
    elif len(a) == 2 and a[0] == 'adopt-compare':
        cmd_adopt_compare(a[1])
    else:
        sys.exit(__doc__)
