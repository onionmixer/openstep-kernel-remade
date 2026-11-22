#!/usr/bin/env python3
"""m5_sparc_xdrmem.py -- plan 849 (M5-SPARC-32): SPARC probe of xdr_mem.c (bsd/rpc/xdr_mem.c) with the alignment checks
of the SPARC original written from its bytes (D024): xdrmem_getlong / xdrmem_putlong copy with bcopy when x_private or lp
is not 4-byte aligned, xdrmem_inline returns 0 for an unaligned x_private.  Variants t01 and t02 (inline form).  The
probe (plan 849) leaves 07 unchanged; SPARC only (the m68k and x86 originals have the 07 form).
Plan 850 (D202): the t01 text is in 07_kernel/v183.34/sparc/src/bsd/rpc/xdr_mem.c (markers plan 850 (SPARC)); run m3p850-cc
compiles it once from m3p850-stage.
  python3 10_tools/reconstruction/m5_sparc_xdrmem.py adopt-cmd         (08_build/runs/tools/m3p850-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_xdrmem.py adopt-compare RECORD.json

  python3 10_tools/reconstruction/m5_sparc_xdrmem.py stage          (08_build/runs/tools/m5p849-tNN)
  python3 10_tools/reconstruction/m5_sparc_xdrmem.py cmd            (08_build/runs/tools/m5p849-sparc-tNN.cmd)
  python3 10_tools/reconstruction/m5_sparc_xdrmem.py compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_probe2 as Q

BASE = '08_build/runs/tools/m3p848-stage'
SRC = 'src/bsd/rpc/xdr_mem.c'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_086__xdr_mem_118.o'
OUT0 = 'V815__L2_086__xdr_mem_118.o'
M = '\t/* plan 849 (SPARC) */'
GETL = '\t*lp = (long)ntohl((u_long)(*((long *)(xdrs->x_private))));'
PUTL = '\t*(long *)xdrs->x_private = (long)htonl((u_long)(*lp));'
CHK = '\tif (((int)xdrs->x_private & 3) || ((int)lp & 3))' + M
INL = '\tif (xdrs->x_handy >= len) {'
GETL_NEW = [CHK, '\t\tbcopy(xdrs->x_private, (caddr_t)lp, sizeof(long));' + M, '\telse' + M, '\t' + GETL]
PUTL_NEW = [CHK, '\t\tbcopy((caddr_t)lp, xdrs->x_private, sizeof(long));' + M, '\telse' + M, '\t' + PUTL]
INL_T01 = [INL, '\t\tif ((int)xdrs->x_private & 3)' + M, '\t\t\treturn (0);' + M]
INL_T02 = ['\tif (xdrs->x_handy >= len && ((int)xdrs->x_private & 3) == 0) {' + M]
VARIANTS = collections.OrderedDict([('t01', 'getlong/putlong alignment checks, inline returns 0 when unaligned'),
                                    ('t02', 't01 with the inline check joined to the capacity test')])
TEXT0, TEXT_LEN, DATA_LEN = 0xf00460e0, 580, 32


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def edit(text, vid):
    """lines 80, 93 and 156 of the 07 file (1-based); every anchor checked."""
    L = text.split('\n')
    assert (L[79], L[92], L[155]) == (GETL, PUTL, INL) and L.count(GETL) == L.count(PUTL) == L.count(INL) == 1, (L[79], L[92], L[155])
    inl = INL_T01 if vid == 't01' else INL_T02
    return '\n'.join(L[:79] + GETL_NEW + L[80:92] + PUTL_NEW + L[93:155] + inl + L[156:])


def stage_dir(vid):
    return '08_build/runs/tools/m5p849-%s' % vid


def rid(vid):
    return 'm5p849-sparc-%s' % vid


def outname(vid):
    return 'P849_%s__%s' % (vid, OUT0)


def cmd_stage():
    bw = P.walk(BASE)
    assert bw[SRC] == sha('07_kernel/' + SRC)
    man = {}
    for vid in VARIANTS:
        st = stage_dir(vid)
        assert not os.path.exists(st), st
        shutil.copytree(BASE, st, symlinks=False)
        p = os.path.join(st, SRC)
        n = edit(open(p, encoding='latin1').read(), vid)
        with open(p, 'w', encoding='latin1', newline='') as f:
            f.write(n)
        vw = P.walk(st)
        assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
        man[vid] = dict(stage=st, changed={SRC: [bw[SRC], vw[SRC]]})
    json.dump(dict(plan=849, base=BASE, variants=man), open('08_build/runs/tools/m5p849-stage.manifest.json', 'w'), indent=1)
    print(json.dumps(man, indent=1))


def cmd_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    for vid, name in VARIANTS.items():
        u = list(t)
        assert u[u.index('-o') + 1] == 'stage/' + OUT0
        u[u.index('-o') + 1] = 'stage/' + outname(vid)
        p = os.path.join('08_build/runs/tools', rid(vid) + '.cmd')
        assert not os.path.exists(p), p
        with open(p, 'w') as f:
            f.write('# plan 849: SPARC %s (%s); the xdr_mem.c line of %s with only -o changed\n%s\nEXPECT %s\n'
                    % (vid, name, P.CMDS['sparc'], ' '.join(u), outname(vid)))
        print(p)


def run_ok(vid):
    rdir = os.path.join('08_build/runs', rid(vid))
    for f in ('DONE', 'output.manifest', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
        assert os.path.exists(os.path.join(rdir, f)), (vid, f)
    assert not os.path.exists(os.path.join(rdir, 'FAILED'))
    assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
    assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == stage_dir(vid)
    assert open(os.path.join(rdir, 'out', '_log', 'status')).read().split() == ['00', '0'], vid
    return rdir


def cmd_compare(out):
    import macho_obj
    O = P.OrigImg('sparc')
    res = collections.OrderedDict()
    for vid, name in VARIANTS.items():
        rdir = run_ok(vid)
        p = os.path.join(rdir, 'out', outname(vid))
        ob = macho_obj.parse(open(p, 'rb').read())
        sec = {s['sectname']: s['size'] for s in ob['sections']}
        l1 = Q.l1(O, p)
        pl = O.mod.placements_from_image(O.img, p)
        r = collections.OrderedDict(variant=name, object=p, sha256=sha(p), stderr=open(os.path.join(rdir, 'out', '_log', '00.err')).read(),
                                    sections=sec, placement={k: hex(v) for k, v in pl.items()}, l1=l1,
                                    functions={n: v['status'] for n, v in P.func_report(O, p, None).items()})
        r['supported'] = (r['stderr'] == '' and l1['verdict'] == 'OBJECT_MATCH' and not l1['reasons'] and sec.get('__text') == TEXT_LEN
                          and sec.get('__data') == DATA_LEN and pl.get('__TEXT,__text') == TEXT0)
        res[vid] = r
    S = collections.OrderedDict((vid, dict(supported=r['supported'], l1=r['l1']['verdict'], reasons=r['l1']['reasons'], sections=r['sections'],
                                           placement=r['placement'], not_match=r['l1']['not_match_functions'])) for vid, r in res.items())
    sup = [v for v, r in res.items() if r['supported']]
    S['conclusion'] = ('both supported (the bytes do not tell t01 from t02)' if len(sup) == 2 else
                       ('%s supported' % sup[0]) if sup else 'neither supported')
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=849, base=BASE, stage_manifest_sha256=sha('08_build/runs/tools/m5p849-stage.manifest.json'), control=[CTRL, sha(CTRL)],
                   runs={v: rid(v) for v in VARIANTS}, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_xdrmem.py', 'm5_sparc_probe.py', 'm5_sparc_probe2.py', 'l1_sparc.py', 'macho_obj.py')},
                   limits='SPARC only (the m68k and x86 originals have the 07 form); written from the original bytes (D024); byte agreement '
                          'is not proof of the original source spelling',
                   summary=S, variants=res), open(out, 'w'), indent=1)
    print(json.dumps(S, indent=1))


ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p850-cc', '08_build/runs/tools/m3p850-stage', 'V850__L2_086__xdr_mem_118.o'
ADOPT_GATES = '08_build/artifacts/m3p850/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
MAIN = '07_kernel/' + SRC
KEY = OUT0
SPECVN = '09_validation/reconstruction/m5-sparc-specvn-adopt-20261114.json'


def verdicts_850(v, specvn_changed):
    """plan 850: the m5_sparc_minimon verdicts (changes up to plan 841) with the plan 848 changes applied; each change must
    start from the recorded earlier verdict."""
    v = dict(v)
    for k, (a, b) in specvn_changed.items():
        assert v[k] == a, (k, v[k], a)
        v[k] = b
    return v


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 850 (D202): the xdr_mem.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
    print(p)


def cmd_adopt_compare(out):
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
    pdir = os.path.join('08_build/runs', rid('t01'))
    probe = os.path.join(pdir, 'out', outname('t01'))
    S = collections.OrderedDict()
    S['stderr_empty'] = open(os.path.join(rdir, 'out', '_log', '00.err')).read() == ''
    S['tools_equal_to_plan849_t01'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(pdir, 'tools.actual')).read()
    S['file_identical_to_plan849_t01'] = sha(p) == sha(probe)
    S['l1'] = Q.l1(O, p)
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
    v = verdicts_850(MM.verdicts_now(), json.load(open(SPECVN))['summary']['object_match']['changed'])
    zf = json.load(open(MM.ZEROFILL))
    mrec = json.load(open(SV.MINIMON))['summary']
    cbi = set(zf['summary']['code_bss_inferred']) | ({MM.KEY} if mrec['classification'] == 'CODE+BSS_INFERRED' else set())
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    v2 = dict(v)
    assert v2[KEY] == 'NOT_MATCH'
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi, res)
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['l1']['verdict']]})
    S['expected'] = (S['stderr_empty'] and S['tools_equal_to_plan849_t01'] and S['file_identical_to_plan849_t01'] and S['l1']['verdict'] == 'OBJECT_MATCH'
                     and not S['l1']['reasons'] and S['stage_plan'] == 850 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE
                     and S['gates_plan'] == 850 and sorted(S['gates']) == sorted(SV.GATE_NAMES + ['sparc848']) and all(S['gates'].values())
                     and S['provenance_ok'] and S['modifications_rows'] == 1
                     and before == dict(OBJECT_MATCH=167, CODE_BSS_INFERRED=22, L1_RESOLVED_MATCH=2, remaining=30, total=221)
                     and after == dict(OBJECT_MATCH=168, CODE_BSS_INFERRED=22, L1_RESOLVED_MATCH=2, remaining=29, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=850, decision='D202', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)},
                   objects=dict(adopted=[p, sha(p)], plan849_t01=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, SV.MINIMON, SPECVN)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_xdrmem.py', 'stage_sparc.py', 'm5_sparc_minimon.py', 'm5_sparc_specvn.py',
                                                                  'm5_sparc_probe.py', 'm5_sparc_probe2.py', 'l1_sparc.py')},
                   limits='SPARC only (the x86 and m68k originals have the 07 form); written from the original bytes (D024); byte agreement is '
                          'not proof of the original source; m68k and x86 not compiled, their stages are shown unchanged by the gates',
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
