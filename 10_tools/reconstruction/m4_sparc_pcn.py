#!/usr/bin/env python3
"""m4_sparc_pcn.py -- plan 1009 (M4-SPARC-79, D347): the notice probe of the pcb text before it goes to 07.  The n01 text
(scratch/p1009/n01/pcb.c, made by scratch/p1009/make_n01.py) differs from the plan 1007 p06 text pcb.c only in comments (a new head comment
in place of the probe comment; the MARK line removed); code() of it equals the p06 text's.  It is added at src/machdep/sparc/pcb.c (the
probe path itself) to a copy of m3p1005-stage (m4p1009-n01-stage) and compiled by the plan 1007 p06 lines (RUN 0-1 of
m4p1007-sparc-p06.cmd): the -M line unchanged and in the compile line only the output renamed, P1007p06__B__pcb.o -> N1009n01__B__pcb.o;
one run m4p1009-sparc-n01.  The unit is judged with the plan 1007 functions of m4_sparc_pcbm (gates, want_places, data_check, judge;
original_ok once; relocation targets m4_sparc_fbm.reloc_targets) and must also have the code view (m4_sparc_ckd.obj_view(...)[0]) of the
p06 probe object, the p06 -M and compile logs byte for byte (same path, no rename), empty stderr, statuses 0 and exactly the external COMMON
_pcb_zone (value 8); file and debug-entry equality are recorded only.  The probe is supported when every global check and the run checks
hold and the unit is 'supported' with these; compare writes the record and exits 1 when it is not.  compare runs only on a collected run;
the run script stops before compare on any runner failure (plan 1009.4).  m4_sparc_pcbm is used, not changed; 07 unchanged; SPARC only,
compile only.  Written on m4_sparc_fsn.py (plan 1005); the difference is kept in scratch/p1009/pcn-vs-fsn.diff.
  python3 10_tools/reconstruction/m4_sparc_pcn.py stage | cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections, re, shutil

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m5_sparc_vuadopt as VA
import m4_sparc_fbm as FBM
import m4_sparc_ckd as CKD
import m4_sparc_ckp as CKP
import m4_sparc_pcbm as X
from m5_sparc_vmkern import obj_symbols

NN = 'n01'
UNIT = 'pcb'
KEY = X.UNITS[UNIT][0]                                       # 'B', the output key of the probe
SRC = 'scratch/p1009/n01/pcb.c'
SRC_SHA = '42aab3f0'
P06 = '06'
P06_SRC = X.cand(P06, UNIT)
P06_OBJ = '3aa0085b'
REC1007 = ('09_validation/reconstruction/m4-sparc-pcbm-1007-20261213.json', '3300ef5a')
STAGE = '08_build/runs/tools/m4p1009-n01-stage'
RID = 'm4p1009-sparc-n01'
FP = ('08_build/artifacts/m4p1009/n01-tools-pre.txt', '08_build/artifacts/m4p1009/n01-tools-post.txt')
FP_BASE = '08_build/artifacts/m4p1007/p06-tools-post.txt'
COMMONS_WANT = [['_pcb_zone', 8]]
out = lambda: 'N1009%s__%s__%s.o' % (NN, KEY, UNIT)
rel = X.rel


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m4_sparc_pcn.py) ----
def code(t):
    """the text without comments and blank lines, white space folded (the make_n01.py comparison)."""
    t = re.sub(r'/\*.*?\*/', ' ', t, flags=re.S)
    return [re.sub(r'\s+', ' ', l).strip() for l in t.split('\n') if l.strip()]


def lines_from(runs06, exps06):
    """the n01 lines from the p06 lines: RUN 0 (-M) unchanged, RUN 1 (compile) with only the output renamed
    P1007p06__B__pcb.o -> N1009n01__B__pcb.o; EXPECT renamed."""
    assert len(runs06) == 2 and exps06 == ['EXPECT ' + X.out(P06, UNIT)]
    dep, comp = runs06[0].split(), runs06[1].split()
    ic = comp.index('-c')
    assert dep[-2:] == ['-M', 'src/' + rel(UNIT)] and comp[ic + 1] == 'src/' + rel(UNIT) and comp[-2:] == ['-o', 'stage/' + X.out(P06, UNIT)]
    nc = list(comp)
    nc[-1] = 'stage/' + out()
    assert [i for i in range(len(comp)) if comp[i] != nc[i]] == [len(comp) - 1]
    R, E = [runs06[0], ' '.join(nc)], ['EXPECT ' + out()]
    assert sum(l.count('P1007') for l in R + E) == 0 and R[0] == runs06[0]
    return R, E


def unit_ok(u):
    """the pcbm judgement 'supported', the p06 code view and logs, empty stderr, statuses 0, data check true, exactly the external COMMON
    _pcb_zone (value 8)."""
    return bool(u.get('status') == 'supported' and u.get('supported') is True and u.get('code_equal_p06') is True and u.get('logs_equal_p06') is True
                and u.get('stderr_empty') is True and u.get('cmd_status') == ['0', '0'] and (u.get('data') or {}).get('ok') is True
                and u.get('commons') == COMMONS_WANT and u.get('commons_external') is True)


def verdict(S):
    return bool(S.get('global_ok') is True and S.get('run_ok') is True and unit_ok(S.get('unit') or {}))


# ---- file parts ----
def commands():
    runs, exps = X.commands(P06)
    frozen = open(os.path.join('08_build/runs/tools', X.rid(P06) + '.cmd')).read().split('\n')
    assert [l for l in frozen if l.startswith('RUN ')] == runs and [l for l in frozen if l.startswith('EXPECT ')] == exps
    return lines_from(runs, exps)


def sources_ok():
    s = open(SRC, encoding='ascii').read()
    p = open(P06_SRC, encoding='ascii').read()
    r = json.load(open(REC1007[0]))
    return bool(sha(SRC).startswith(SRC_SHA) and code(s) == code(p) and s != p and sha(P06_SRC) == r['summary']['units'][UNIT]['source_sha256'])


def manifest():
    return dict(plan=1009, iteration=NN, base=X.BASE, base_manifest_sha256=X.BASE_SHA, stage=STAGE, added={rel(UNIT): sha(SRC)},
                sources={rel(UNIT): SRC})


def stage_check():
    bw = X.base_check()
    assert sources_ok()
    assert rel(UNIT) not in bw
    m = json.load(open(STAGE + '.manifest.json'))
    w = P.walk(STAGE)
    assert set(w) == set(bw) | {rel(UNIT)} and len(w) == len(bw) + 1 and all(w[k] == bw[k] for k in bw)
    assert w[rel(UNIT)] == sha(SRC)
    assert m == manifest()
    return w


def cmd_stage():
    X.base_check()
    assert sources_ok()
    assert not os.path.exists(STAGE) and not os.path.exists(STAGE + '.manifest.json'), STAGE
    shutil.copytree(X.BASE, STAGE, symlinks=False)
    d = os.path.join(STAGE, rel(UNIT))
    assert not os.path.exists(d)
    shutil.copyfile(SRC, d)
    os.chmod(d, 0o644)
    json.dump(manifest(), open(STAGE + '.manifest.json', 'w'), indent=1)
    w = stage_check()
    print('stage', STAGE, len(w), 'added', 1)


def cmd_cmd():
    stage_check()
    runs, exps = commands()
    p = os.path.join('08_build/runs/tools', RID + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 1009 (n01): the notice probe of the pcb unit compiled for SPARC (the plan 1007 p06 lines, compile output renamed), from %s\n'
                % STAGE)
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def run_info(runs, exps):
    """the plan 1005 notice-probe run checks for this run; only a collected run is compared (plan 1009.4)."""
    rdir = os.path.join('08_build/runs', RID)
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [RID, str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, r_)) == h and os.path.getsize(os.path.join(rdir, r_)) == int(sz)
                                 for h, sz, r_ in (l.split(' ') for l in exp.split('\n') if l))
    chk['src_is_stage'] = {l.split(' ')[2][4:]: (l.split(' ')[0], int(l.split(' ')[1])) for l in exp.split('\n') if l and l.split(' ')[2].startswith('src/')} == \
        {k: (h, os.path.getsize(os.path.join(STAGE, k))) for k, h in P.walk(STAGE).items()}
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(V.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == STAGE
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(os.path.join('08_build/runs/tools', RID + '.cmd')).read().split('\n')[1:-1] == runs + exps
    chk['published'] = os.path.isdir(os.path.join(rdir, 'out'))
    status = [l.split() for l in open(os.path.join(rdir, 'out', '_log', 'status')).read().splitlines()] if chk['published'] else []
    chk['status'] = VA.status_ok(status, len(runs))
    chk['output_manifest'] = chk['published'] and VA.output_manifest_ok(rdir, [e.split()[1] for e in exps])
    return rdir, status, chk


def compare_unit(O, rdir, status, run_ok, global_ok, original_names, image_names):
    """m4_sparc_fsn.compare_unit for the one pcb object (paths of this run), with the p06 code view and logs."""
    import macho_obj
    logd = os.path.join(rdir, 'out', '_log')
    plog = os.path.join('08_build/runs', X.rid(P06), 'out', '_log')
    u = collections.OrderedDict(index=[0, 1], p06_index=[0, 1], probe_key=KEY, source=SRC, source_sha256=sha(SRC))
    p = os.path.join(rdir, 'out', out())
    dd = open(p, 'rb').read()
    u['object'] = [p, sha(p)]
    u['cmd_status'] = [status[0][1], status[1][1]] if len(status) > 1 else None
    de, do = VA.log(logd, 0)
    ce, co = VA.log(logd, 1)
    u['logs_equal_p06'] = (de, do) == VA.log(plog, 0) and (ce, co) == VA.log(plog, 1)
    u['dep_stdout_bytes'] = [len(do), len(VA.log(plog, 0)[1])]
    u['stderr'] = ce.decode('latin1')[:6000]
    u['stderr_empty'] = de == b'' and ce == b''
    pp = os.path.join('08_build/runs', X.rid(P06), 'out', X.out(P06, UNIT))
    pd = open(pp, 'rb').read()
    ob, pob = macho_obj.parse(dd), macho_obj.parse(pd)
    u['p06_object'] = [pp, sha(pp)]
    u['code_equal_p06'] = CKD.obj_view(ob, dd)[0] == CKD.obj_view(pob, pd)[0]
    sa, sb = CKP.stab_list(ob), CKP.stab_list(pob)
    u['stabs'] = [len(sa), len(sb)]
    u['stab_differences'] = sum(1 for x, y in zip(sa, sb) if x != y) + abs(len(sa) - len(sb))
    u['file_equal_p06'] = dd == pd
    u['sections'] = [[x['segname'], x['sectname'], x['size'], x.get('nreloc')] for x in ob['sections']]
    syms = obj_symbols(ob)
    u['commons'] = sorted([x[0], x[4]] for x in syms if x[1] == 'COMMON')
    u['commons_external'] = all(x[3] is True for x in syms if x[1] == 'COMMON')
    tg = FBM.reloc_targets(ob, dd)
    u['targets_outside'] = [list(t) for t in tg if not t[5]][:20]
    g = X.gates(ob, syms, UNIT, original_names, image_names, tg)
    u['gates'] = g
    s = X.spec(UNIT)
    places = {k: int(v, 16) for k, v in X.want_places(UNIT).items()}
    sname = {x['index']: '%s,%s' % (x['segname'], x['sectname']) for x in ob['sections']}
    c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})
    u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                           bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']),
                           data_sections={sname[k]: v for k, v in sorted(f['data_sections'].items())}) for f in c['functions']]
    ds = [x for x in ob['sections'] if (x['segname'], x['sectname']) == ('__DATA', '__data')]
    l1d = (c.get('sections') or {}).get('__DATA,__data')
    orig = O.img.read(s['data']['addr'], s['data']['orig'])
    u['data'] = X.data_check(UNIT, dd[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None,
                             ds[0]['relocs'] if len(ds) == 1 else [], orig, l1d)
    dep_ok = run_ok and u['cmd_status'] is not None and u['cmd_status'][0] == '0'
    compiled = run_ok and u['cmd_status'] is not None and u['cmd_status'][1] == '0'
    u.update(X.judge(UNIT, run_ok, dep_ok, compiled, g, u['l1'], u['placements'], u['functions'], global_ok, u['data']['ok'], u['stderr_empty']))
    u['ok'] = unit_ok(u)
    return u


def cmd_compare(outp):
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['sources_ok'] = sources_ok()
    try:
        stage_check()
        S['stage_ok'] = True
    except (AssertionError, KeyError):
        S['stage_ok'] = False
    f2 = [open(x).read() for x in FP]
    S['fingerprints_ok'] = f2[0] == f2[1] == open(FP_BASE).read()
    S['original_ok'] = X.original_ok(O)
    r = json.load(open(REC1007[0]))
    pobj = os.path.join('08_build/runs', X.rid(P06), 'out', X.out(P06, UNIT))
    S['previous_ok'] = bool(sha(REC1007[0]).startswith(REC1007[1]) and r['plan'] == 1007 and r['iteration'] == 'p' + P06
                            and r['summary']['forms'] == {'P1': True} and r['summary']['units'][UNIT]['status'] == 'supported'
                            and sha(pobj).startswith(P06_OBJ) and sha(pobj) == r['summary']['units'][UNIT]['object'][1]
                            and sha(FP_BASE) == r['inputs'][FP_BASE])
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'sources_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok'))
    original_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    runs, exps = commands()
    rdir, status, chk = run_info(runs, exps)
    S['run_checks'] = chk
    S['run_ok'] = all(chk.values())
    S['unit'] = compare_unit(O, rdir, status, S['run_ok'], S['global_ok'], original_names, image_names)
    S['status'] = S['unit']['status']
    S['supported_n01'] = verdict(S)
    here = os.path.dirname(os.path.abspath(__file__))
    files = [X.BASE + '.manifest.json', STAGE + '.manifest.json', FP_BASE, REC1007[0], SRC, P06_SRC] + list(FP) + \
        [os.path.join('08_build/runs/tools', X.rid(P06) + '.cmd'), os.path.join('08_build/runs/tools', RID + '.cmd'), os.path.join(rdir, 'run.cmd'),
         os.path.join(rdir, 'output.manifest'), pobj]
    json.dump(dict(plan=1009, decision=['D347'], iteration=NN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m4_sparc_pcn.py', 'm4_sparc_pcbm.py', 'm4_sparc_fbm.py', 'm4_sparc_mdc.py',
                                                                  'm4_sparc_ckd.py', 'm4_sparc_ckp.py', 'm5_sparc_vuadopt.py', 'm5_sparc_vmunix.py',
                                                                  'm3_sparc_wide.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                  'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); probe stage only, 07 unchanged; the n01 text differs from the plan 1007 p06 '
                          'text in comments only (no reference text; authored from the bytes); one file is the probed form and the original file '
                          'division is not decided; where the original had volatile is not decided; names are provisional; a supported probe is '
                          'not an acceptance',
                   summary=S), open(outp, 'w'), indent=1)
    u = S['unit']
    print(json.dumps(dict(global_checks={k: S[k] for k in ('image_sha_ok', 'sources_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'previous_ok')},
                          run_ok=S['run_ok'], supported_n01=S['supported_n01'],
                          unit=dict(status=u['status'], ok=u['ok'], code_equal_p06=u['code_equal_p06'], logs_equal_p06=u['logs_equal_p06'],
                                    dep_stdout_bytes=u['dep_stdout_bytes'], file_equal_p06=u['file_equal_p06'], stabs=u['stabs'],
                                    stab_differences=u['stab_differences'], l1=u['l1'], data=u['data'], commons=u['commons'],
                                    commons_external=u['commons_external'], cmd_status=u['cmd_status'], stderr=u['stderr'][:1500])), indent=1))
    return S['supported_n01']


def main():
    a = sys.argv[1:]
    if a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'compare':
        sys.exit(0 if cmd_compare(a[1]) else 1)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
