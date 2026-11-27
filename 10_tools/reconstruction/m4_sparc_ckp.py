#!/usr/bin/env python3
"""m4_sparc_ckp.py -- plan 952 (D266): the plan 951 in_cksum variant v10 compiled at its real path src/machdep/i386/in_cksum.c in a copy of
m3p950-stage (only that file replaced), with the plan 949 p07 -M and compile lines (output renamed only), one run m4p952-sparc.  Judged with
the plan 949 gates and judge (l1_sparc at the original places, __data pinned) after the run-integrity checks, and further: (a) the code equals
the plan 951 v10 probe object (debug information compared apart, in order: only the N_SO path may differ), (b) the -M output equals the p07
-M output, (c) stderr empty.  07 unchanged; SPARC only; nothing is accepted here.
  python3 10_tools/reconstruction/m4_sparc_ckp.py stage | cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

RID = 'm4p952-sparc'
BASE = '08_build/runs/tools/m3p950-stage'
BASE_SHA = '0d9a72c9ec890930e18c40582d0aeec63a0a480118a0211f8f8946f7ba909925'
STAGE = '08_build/runs/tools/m4p952-stage'
V10 = 'scratch/p951/iter/v10/in_cksum.c'
V10_SHA = 'f227452eb5403e0bdb9c1c3b5db9db32a4bf0bb6543def125433e8f802d229d6'
V10_OBJ = '08_build/runs/m4p951-v02/out/v10/in_cksum.o'
V10_OBJ_SHA = '288f484db506f15c9b96ab6d4299058ee96873f3f258784068de59ecdbbd8166'
REC951 = ('09_validation/reconstruction/m4-sparc-ckd-951-20261127.json', '8673346ac07d6e123d68ab5b71b867de1dac2fbda6c172e3ac8191fa9432a770')
P07_CMD = ('08_build/runs/tools/m4p949-sparc-p07.cmd', '21ff327020eaee9e706881a61c0683c86af476277ed74f2946031deba5f6a96c')
P07_DEP = ('08_build/runs/m4p949-sparc-p07/out/_log/04.out', '439d878c193e2d8e1f62f49f4daadd95b6b3297db0f47afbe4b2d7b21ea1cd86')
REL = 'src/machdep/i386/in_cksum.c'
P07_OUT = 'stage/P949p07__L2_177__in_cksum.o'
OUT = 'P952__L2_177__in_cksum.o'
FP_REF = '08_build/artifacts/m3p950/tools-post.txt'
FP = ('08_build/artifacts/m4p952/tools-pre.txt', '08_build/artifacts/m4p952/tools-post.txt')
REC = '09_validation/reconstruction/m4-sparc-ckp-952-20261127.json'
PROBE_NSO = '/ndrv/openstep-kernel-remade/08_build/runs/m4p951-v02/src/' + os.path.join('src', 'm4probe951', 'v10', 'in_cksum.c')
HERE_NSO = os.path.join('src', REL)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m4_sparc_ckp.py) ----
def probe_lines(cmd_text):
    """the two p07 in_cksum lines (RUN entries 4 and 5, counted from 0) with only the compile output renamed."""
    R = [l for l in cmd_text.split('\n') if l.startswith('RUN ')]
    assert len(R) == 10
    dep, comp = R[4], R[5]
    assert dep.split()[-2:] == ['-M', os.path.join('src', REL)] and comp.split()[-4:] == ['-c', os.path.join('src', REL), '-o', P07_OUT]
    assert dep.split()[:-2] == comp.split()[:-4]
    c = comp[:-len(P07_OUT)] + 'stage/' + OUT
    assert c.split()[:-1] == comp.split()[:-1] and c.count(OUT) == 1
    return [dep, c], ['EXPECT ' + OUT]


def stab_list(ob):
    return [(y['name'], y['type'], y['sect'], y['desc'], y['value']) for y in ob['symbols'] if y['stab']]


def debug_only_nso(a, b, na, nb):
    """two ordered stab lists equal except entries whose name is na in a and nb in b at the same places (N_SO, type 100)."""
    if len(a) != len(b):
        return False
    d = [(x, y) for x, y in zip(a, b) if x != y]
    return len(d) >= 1 and all(x[0] == na and y[0] == nb and x[1:] == y[1:] and x[1] == 100 for x, y in d)


# ---- file parts ----
def base_check():
    import m5_sparc_probe as P
    m = json.load(open(BASE + '.manifest.json'))
    assert sha(BASE + '.manifest.json') == BASE_SHA and m['plan'] == 950
    w = P.walk(BASE)
    assert w == {e[0]: e[2] for e in m['files']}
    assert not os.path.exists('07_kernel/v183.34/sparc/' + REL) and not os.path.exists('07_kernel/v183.34/common/' + REL)
    return w


def stage_check():
    import m5_sparc_probe as P
    bw = base_check()
    assert sha(V10) == V10_SHA
    w = P.walk(STAGE)
    m = json.load(open(STAGE + '.manifest.json'))
    assert set(w) == set(bw) and sorted(k for k in w if w[k] != bw[k]) == [REL] and w[REL] == V10_SHA
    assert m == dict(plan=952, base=BASE, base_manifest_sha256=BASE_SHA, stage=STAGE, replaced={REL: V10_SHA}, sources={REL: V10})
    return w


def cmd_stage():
    base_check()
    assert sha(V10) == V10_SHA and not os.path.exists(STAGE), STAGE
    shutil.copytree(BASE, STAGE, symlinks=False)
    d = os.path.join(STAGE, REL)
    assert os.path.isfile(d)
    shutil.copyfile(V10, d)
    os.chmod(d, 0o644)
    json.dump(dict(plan=952, base=BASE, base_manifest_sha256=BASE_SHA, stage=STAGE, replaced={REL: V10_SHA}, sources={REL: V10}), open(STAGE + '.manifest.json', 'w'), indent=1)
    w = stage_check()
    print('stage', STAGE, len(w), 'replaced 1')


def lines_now():
    assert sha(P07_CMD[0]) == P07_CMD[1]
    return probe_lines(open(P07_CMD[0]).read())


def cmd_cmd():
    stage_check()
    runs, exps = lines_now()
    p = os.path.join('08_build/runs/tools', RID + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 952 (D266): in_cksum v10 at src/machdep/i386/in_cksum.c (-M and compile, the plan 949 p07 lines, output renamed only), from %s\n' % STAGE)
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_compare(outp):
    import macho_obj
    import m5_sparc_probe as P
    import m5_sparc_vmunix as V
    import m4_sparc_mdb as MDB
    import m4_sparc_ckd as CKD
    from m5_sparc_vmkern import obj_symbols
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    try:
        stage_check()
        S['stage_ok'] = True
    except (AssertionError, KeyError):
        S['stage_ok'] = False
    f2 = [open(x).read() for x in FP]
    S['fingerprints_ok'] = f2[0] == f2[1] == open(FP_REF).read()
    r951 = json.load(open(REC951[0]))
    S['inputs_ok'] = (sha(REC951[0]) == REC951[1] and sha(V10_OBJ) == V10_OBJ_SHA and r951['summary']['v02']['variants']['v10']['status'] == 'supported'
                      and r951['summary']['v02']['variants']['v10']['object'][1] == V10_OBJ_SHA and sha(P07_DEP[0]) == P07_DEP[1] and sha(P07_CMD[0]) == P07_CMD[1])
    funcs = [f for u, k, f in MDB.UNITS if u == 'in_cksum'][0]
    S['original_ok'] = all(O.single(nm) == a and O.extent(a) == s for nm, a, s in funcs)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'inputs_ok', 'original_ok'))
    runs, exps = lines_now()
    rdir = os.path.join('08_build/runs', RID)
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [RID, str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz) for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['src_is_stage'] = {l.split(' ')[2][4:]: l.split(' ')[0] for l in exp.split('\n') if l and l.split(' ')[2].startswith('src/')} == P.walk(STAGE)
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(V.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == STAGE
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(os.path.join('08_build/runs/tools', RID + '.cmd')).read().split('\n')[1:-1] == runs + exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    chk['published'] = pub
    base = os.path.join(rdir, 'out' if pub else 'stage')
    status = [l.split() for l in open(os.path.join(base, '_log', 'status')).read().splitlines()]
    chk['status'] = status == [['00', '0'], ['01', '0']]
    if pub:
        man = {l.split(' ')[2]: (l.split(' ')[0], int(l.split(' ')[1])) for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n') if l.strip()}
        outs = sorted(os.path.relpath(os.path.join(a, f), os.path.join(rdir, 'out')) for a, _, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
        chk['output_manifest'] = (sorted(k[len('stage/'):] for k in man) == [x for x in outs if x != 'run.json']
                                  and all((sha(os.path.join(rdir, 'out', k[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', k[len('stage/'):]))) == v for k, v in man.items()))
    S['run_checks'] = chk
    run_ok = all(chk.values())
    u = collections.OrderedDict(source=V10, source_sha256=sha(V10))
    p = os.path.join(base, OUT)
    u['dep_stderr'] = open(os.path.join(base, '_log', '00.err'), 'rb').read().decode('latin1')[:2000]
    u['stderr'] = open(os.path.join(base, '_log', '01.err'), 'rb').read().decode('latin1')[:2000]
    u['stderr_empty'] = u['dep_stderr'] == '' and u['stderr'] == ''
    dep = open(os.path.join(base, '_log', '00.out'), 'rb').read()
    u['dep_equal_p07'] = dep == open(P07_DEP[0], 'rb').read()
    compiled = run_ok and os.path.isfile(p)
    orig_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    if compiled:
        d = open(p, 'rb').read()
        ob = macho_obj.parse(d)
        u['object'] = [p, sha(p)]
        g = MDB.gates(ob, obj_symbols(ob), funcs, MDB.DATA['in_cksum'], MDB.LOCAL['in_cksum'], orig_names)
        u['gates'] = g
        c = O.mod.compare(O.img, p, {'__TEXT,__text': funcs[0][1], '__DATA,__data': MDB.DATA['in_cksum'][0]}, None, {'__TEXT,__text'})
        u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
        u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
        u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                               bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
        u.update(MDB.judge(run_ok, True, True, g, u['l1'], u['placements'], u['functions'], funcs, MDB.DATA['in_cksum'], S['global_ok']))
        pd = open(V10_OBJ, 'rb').read()
        pob = macho_obj.parse(pd)
        u['code_equal_probe'] = CKD.obj_view(ob, d)[0] == CKD.obj_view(pob, pd)[0]
        sa, sb = stab_list(ob), stab_list(pob)
        u['stabs'] = len(sa)
        u['debug_only_nso'] = debug_only_nso(sa, sb, HERE_NSO, PROBE_NSO)
        u['stab_differences'] = [[list(x), list(y)] for x, y in zip(sa, sb) if x != y][:10]
    else:
        u.update(MDB.judge(run_ok, True, False, None, None, None, None, funcs, MDB.DATA['in_cksum'], S['global_ok']))
        u['code_equal_probe'] = u['debug_only_nso'] = None
    u['supported_here'] = bool(u['supported'] and u['code_equal_probe'] is True and u['debug_only_nso'] is True and u['dep_equal_p07'] and u['stderr_empty'])
    S['in_cksum'] = u
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json', STAGE + '.manifest.json', V10, V10_OBJ, REC951[0], P07_CMD[0], P07_DEP[0], FP_REF] + list(FP) + \
        [os.path.join('08_build/runs/tools', RID + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected'), os.path.join(rdir, 'output.manifest')]
    json.dump(dict(plan=952, decision='D266', run=RID, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_ckp.py', 'm4_sparc_ckd.py', 'm4_sparc_mdb.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py',
                                                                    'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only; probe stage at the real path, 07 unchanged; a supported probe is not an acceptance', summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], run_ok=run_ok, status=u['status'], supported_here=u['supported_here'], code_equal_probe=u['code_equal_probe'],
                          debug_only_nso=u['debug_only_nso'], dep_equal_p07=u['dep_equal_p07'], stderr_empty=u['stderr_empty'],
                          functions=[(f['verdict'], f['bytes']) for f in u.get('functions', [])]), indent=1))


def main():
    a = sys.argv[1:]
    if a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
