#!/usr/bin/env python3
"""m4_sparc_zcp.py -- plan 971 (D289): the ZC candidate with `register short v` in zslevel6intr (the plan 969 p06 text with that one line
changed = the plan 970 v05 text without its marker) compiled at its unit path src/bsd/dev/sparc/zs_common.c in a copy of m3p968-stage (only
that file added), with the p06 -M and compile lines (output renamed only), one run m4p971-sparc.  Judged with the plan 969 gates, original
facts, data check and judge (L1 at the original places) after the run-integrity checks, and further (plan 971.1/971.2): (a) the code equals
the plan 970 v05 probe object, the debug information compared apart (ordered stabs equal except the N_SO source path), (b) the -M output equals
the p06 -M output, (c) both stderr logs empty.  07 unchanged; SPARC only; nothing is accepted here.
  python3 10_tools/reconstruction/m4_sparc_zcp.py cand | stage | cmd | compare OUT.json | record OUT.json CMP-1.json
"""
import sys, os, json, hashlib, collections, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_zcm as ZCM

RID = 'm4p971-sparc'
BASE = '08_build/runs/tools/m3p968-stage'
BASE_SHA = 'a86ec0ab5ebc3cd7e46f80eda4fd50641de74bdd186fcb391ce7833d6d3b05fd'
STAGE = '08_build/runs/tools/m4p971-stage'
P06 = ('scratch/p969/iter/p06/zs_common.c', '15c366ac62c9a8496d3479d1be745bed042f441f3e58f1e3451c4a516d009da2')
V05 = ('scratch/p970/iter/v05/zs_common.c', '6e5585135a7a46893e54d0b64e003e099b2e4dbf036ee5feecaf70b942838f77')
V05_OBJ = ('08_build/runs/m4p970-v01/out/v05/zs_common.o', '3d52cca54d8d24a915b298cd73014242d9afd127fdeed154b107541114c49485')
REC970 = ('09_validation/reconstruction/m4-sparc-zcd-970-20261204.json', '99904ac76592b878402751ddf25d2838c605894ef0b6e42f5193660657a509da')
P06_CMD = ('08_build/runs/tools/m4p969-sparc-p06.cmd', '5d501a29fc5fb6f92e271c8d3d856a3cd293642693a09f70cd1ac082c40c50f7')
P06_DEP = ('08_build/runs/m4p969-sparc-p06/out/_log/00.out', 'fb5e080db40e6b5fc1ec2eed4ca1b8df6a98b1ff515459b5adaee962e4998147')
G1X_SHA = ZCM.G1X_SHA
FP_REF = ('08_build/artifacts/m3p968/tools-post.txt', '999e65712e5d2fc67aa63da8e766b14f14df8637ee404e6e42ae4bf46995d8e7')
FP = ('08_build/artifacts/m4p971/tools-pre.txt', '08_build/artifacts/m4p971/tools-post.txt')
CAND = 'scratch/p971/zs_common.c'
CAND_SHA = '345bdd72'                                    # prefix observed in plan 971.2; the full value is asserted against the derivation
REL = ZCM.REL
P06_OUT = 'stage/P969p06__Z1__zs_common.o'
OUT = 'P971__Z1__zs_common.o'
V05_NSO = '/ndrv/openstep-kernel-remade/08_build/runs/m4p970-v01/src/src/m4probe970/v05/zs_common.c'
REC = '09_validation/reconstruction/m4-sparc-zcp-971-20261204.json'
TOOLS = ('m4_sparc_zcp.py', 'm4_sparc_zcm.py', 'm4_sparc_zcd.py', 'm4_sparc_ckd.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py',
         'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m4_sparc_zcp.py) ----
def derive(p06_text, v05_text):
    """the candidate: p06 with its one line '\\tint v;' made '\\tregister short v;'; it must equal v05 without its marker."""
    assert p06_text.count('\tint v;\n') == 1 and v05_text.count('\t/* plan 970 v05 */') == 1
    c = p06_text.replace('\tint v;\n', '\tregister short v;\n')
    assert c == v05_text.replace('\t/* plan 970 v05 */', '')
    return c


def rename(cmd_lines):
    """the p06 [dep, comp] lines and EXPECT with only the compile output renamed (stage/P969p06... -> stage/P971...)."""
    (dep, comp), exps = cmd_lines
    assert dep.split()[-2:] == ['-M', 'src/' + REL] and comp.split()[-2:] == ['-o', P06_OUT] and exps == ['EXPECT P969p06__Z1__zs_common.o']
    c = comp[:-len(P06_OUT)] + 'stage/' + OUT
    assert c.split()[:-1] == comp.split()[:-1] and c.count(OUT) == 1
    return [dep, c], ['EXPECT ' + OUT]


def stab_list(ob):
    return [(y['name'], y['type'], y['sect'], y['desc'], y['value']) for y in ob['symbols'] if y['stab']]


def debug_only_nso(a, b, na, nb):
    """two ordered stab lists equal except entries whose name is na in a and nb in b at the same places (N_SO, type 100) (as plan 952)."""
    if len(a) != len(b):
        return False
    d = [(x, y) for x, y in zip(a, b) if x != y]
    return len(d) >= 1 and all(x[0] == na and y[0] == nb and x[1:] == y[1:] and x[1] == 100 for x, y in d)


# ---- file parts ----
def pins_check():
    for p, h in (P06, V05, V05_OBJ, REC970, P06_CMD, P06_DEP, FP_REF):
        assert sha(p) == h, p
    r = json.load(open(REC970[0]))
    v = r['summary']['v01']['variants']['v05']
    assert 'v05' in r['summary']['v01']['supported'] and v['status'] == 'supported' and v['source'] == list(V05) and v['object'] == list(V05_OBJ)
    import m3_sparc_wide as W
    assert sha(W.G1X_CMD) == G1X_SHA


def base_check():
    import m5_sparc_probe as P
    m = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json') == BASE_SHA and m['plan'] == 968
    w = P.walk(BASE)
    assert w == {e[0]: e[2] for e in m['files']} and REL not in w and len(w) == 906
    assert not os.path.exists('07_kernel/v183.34/sparc/' + REL) and not os.path.exists('07_kernel/v183.34/common/' + REL)
    return w


def cand_check():
    pins_check()
    c = derive(open(P06[0]).read(), open(V05[0]).read())
    assert open(CAND).read() == c and sha(CAND).startswith(CAND_SHA)
    return sha(CAND)


def stage_check():
    import m5_sparc_probe as P
    bw = base_check()
    h = cand_check()
    w = P.walk(STAGE)
    m = json.load(open(STAGE + '.manifest.json'))
    assert set(w) == set(bw) | {REL} and all(w[k] == bw[k] for k in bw) and w[REL] == h and len(w) == 907
    assert m == dict(plan=971, run=RID, base=BASE, base_manifest_sha256=BASE_SHA, stage=STAGE, added={REL: h}, sources={REL: CAND})
    return w


def commands():
    import m3_sparc_wide as W
    pins_check()
    cl = ZCM.commands_from(open(W.G1X_CMD).read(), '06')
    assert [l for l in open(P06_CMD[0]).read().split('\n') if l.startswith(('RUN ', 'EXPECT '))] == cl[0] + cl[1]
    return rename(cl)


def cmd_cand():
    pins_check()
    assert not os.path.exists(CAND), CAND
    c = derive(open(P06[0]).read(), open(V05[0]).read())
    os.makedirs(os.path.dirname(CAND), exist_ok=True)
    open(CAND, 'w').write(c)
    print(CAND, cand_check())


def cmd_stage():
    base_check()
    h = cand_check()
    assert not os.path.exists(STAGE), STAGE
    shutil.copytree(BASE, STAGE, symlinks=False)
    d = os.path.join(STAGE, REL)
    assert not os.path.exists(d)
    os.makedirs(os.path.dirname(d), exist_ok=True)
    shutil.copyfile(CAND, d)
    os.chmod(d, 0o644)
    json.dump(dict(plan=971, run=RID, base=BASE, base_manifest_sha256=BASE_SHA, stage=STAGE, added={REL: h}, sources={REL: CAND}),
              open(STAGE + '.manifest.json', 'w'), indent=1)
    print('stage', STAGE, len(stage_check()), 'added 1')


def cmd_cmd():
    stage_check()
    runs, exps = commands()
    p = os.path.join('08_build/runs/tools', RID + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 971 (D289): the ZC candidate with register short v at its unit path (p06 -M and compile lines, output renamed), from %s\n' % STAGE)
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def run_checks(runs, exps):
    import m5_sparc_probe as P
    import m5_sparc_vmunix as V
    rdir = os.path.join('08_build/runs', RID)
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [RID, str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['src_is_stage'] = {l.split(' ')[2][4:]: l.split(' ')[0] for l in exp.split('\n') if l and l.split(' ')[2].startswith('src/')} == P.walk(STAGE)
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(V.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == STAGE
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(os.path.join('08_build/runs/tools', RID + '.cmd')).read().split('\n')[1:-1] == runs + exps
    chk['published'] = os.path.isdir(os.path.join(rdir, 'out'))
    base = os.path.join(rdir, 'out' if chk['published'] else 'stage')
    status = [l.split() for l in open(os.path.join(base, '_log', 'status')).read().splitlines()]
    chk['status'] = status == [['00', '0'], ['01', '0']]
    if chk['published']:
        man = {}
        for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
            if l.strip():
                h, sz, rel = l.split(' ')
                man[rel] = (h, int(sz))
        outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
        chk['output_manifest'] = (sorted(x[len('stage/'):] for x in man) == [x for x in outset if x != 'run.json']
                                  and all((sha(os.path.join(rdir, 'out', x[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', x[len('stage/'):]))) == man[x]
                                          for x in man))
    return rdir, base, status, chk


def cmd_compare(outp):
    import macho_obj
    import m5_sparc_probe as P
    import m4_sparc_ckd as CKD
    from m5_sparc_vmkern import obj_symbols
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    try:
        pins_check()
        S['pins_ok'] = True
    except (AssertionError, KeyError):
        S['pins_ok'] = False
    try:
        stage_check()
        S['stage_ok'] = True
    except (AssertionError, KeyError):
        S['stage_ok'] = False
    f2 = [open(x).read() for x in FP]
    S['fingerprints_ok'] = f2[0] == f2[1] == open(FP_REF[0]).read()
    ook, data_defs, strings, orig_data = ZCM.original_facts(O)
    S['original_ok'] = ook
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'pins_ok', 'stage_ok', 'fingerprints_ok', 'original_ok'))
    runs, exps = commands()
    rdir, base, status, chk = run_checks(runs, exps)
    run_ok = all(chk.values())
    S['run'] = dict(status_lines=status, run_checks=chk, run_ok=run_ok)
    orig_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    u = collections.OrderedDict(source=CAND, source_sha256=sha(CAND))
    p = os.path.join(base, OUT)
    dep_ok = run_ok and status[0][1] == '0'
    compiled = run_ok and status[1][1] == '0' and os.path.isfile(p)
    e0, e1 = (open(os.path.join(base, '_log', '%02d.err' % k), 'rb').read() for k in (0, 1))
    u['dep_stderr'], u['stderr'] = e0.decode('latin1')[:3000], e1.decode('latin1')[:6000]
    u['stderr_empty'] = e0 == b'' and e1 == b''
    if compiled:
        d = open(p, 'rb').read()
        ob = macho_obj.parse(d)
        u['object'] = [p, sha(p)]
        u['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
        g = ZCM.gates(ob, obj_symbols(ob), orig_names, data_defs, image_names)
        u['gates'] = g
        places = {k: int(x, 16) for k, x in ZCM.want_places().items()}
        c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})
        u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
        u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
        u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                               bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
        ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
        l1d = (c.get('sections') or {}).get('__DATA,__data')
        u['data'] = ZCM.data_check_z(d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if ds else None, ds[0]['relocs'] if ds else [],
                                     orig_data, strings, l1d)
        u.update(ZCM.judge(run_ok, dep_ok, True, g, u['l1'], u['placements'], u['functions'], S['global_ok'], u['data']['ok'], u['stderr_empty']))
        vd = open(V05_OBJ[0], 'rb').read()
        vo = macho_obj.parse(vd)
        u['code_equal_v05'] = CKD.obj_view(ob, d)[0] == CKD.obj_view(vo, vd)[0]
        u['debug_only_nso'] = debug_only_nso(stab_list(ob), stab_list(vo), os.path.join('src', REL), V05_NSO)
    else:
        u.update(ZCM.judge(run_ok, dep_ok, False, None, None, None, None, S['global_ok'], False, None))
        u['code_equal_v05'] = u['debug_only_nso'] = False
    u['dep_equal_p06'] = run_ok and open(os.path.join(base, '_log', '00.out'), 'rb').read() == open(P06_DEP[0], 'rb').read()
    u['probe_supported'] = bool(u['supported'] and u['code_equal_v05'] and u['debug_only_nso'] and u['dep_equal_p06'] and u['stderr_empty'])
    S['unit'] = u
    here = os.path.dirname(os.path.abspath(__file__))
    import m3_sparc_wide as W
    files = [BASE + '.manifest.json', STAGE + '.manifest.json', FP_REF[0], REC970[0], P06[0], V05[0], V05_OBJ[0], P06_CMD[0], P06_DEP[0], W.G1X_CMD, CAND] + \
        list(FP) + [os.path.join('08_build/runs/tools', RID + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')]
    json.dump(dict(plan=971, decision='D289', run=RID, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files}, tools={nm: sha(os.path.join(here, nm)) for nm in TOOLS},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the candidate is written from the original bytes '
                          '(register short v chosen by the user, D289; the bytes do not separate it from the other narrow forms of plan 970); '
                          'a supported probe is not an acceptance',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], run_ok=run_ok, status=u['status'], probe_supported=u['probe_supported'], l1=u.get('l1'),
                          data_ok=(u.get('data') or {}).get('ok'), code_equal_v05=u['code_equal_v05'], debug_only_nso=u['debug_only_nso'],
                          dep_equal_p06=u['dep_equal_p06'], stderr_empty=u['stderr_empty'],
                          functions=[(f['names'][0], f['verdict'], f['bytes']) for f in u.get('functions', []) if f['verdict'] != 'MATCH']), indent=1))


def cmd_record(outp, c1):
    """the plan 971 record = the first comparison, after asserting the second is the same bytes."""
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    c2 = c1.replace('-1.json', '-2.json')
    a, b = open(c1, 'rb').read(), open(c2, 'rb').read()
    assert c1 != c2 and a != b'' and a == b, (c1, c2)
    assert json.loads(a)['run'] == RID
    open(outp, 'wb').write(a)
    print(outp, sha(outp))


def main():
    a = sys.argv[1:]
    if a == ['cand']:
        cmd_cand()
    elif a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    elif len(a) == 3 and a[0] == 'record':
        cmd_record(a[1], a[2])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
