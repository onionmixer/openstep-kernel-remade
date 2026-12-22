#!/usr/bin/env python3
"""m6_sparc_g2adopt.py -- plan 1055 (SPARC-M6-5, D393): the five libDriver files of plan 1054 (generalFuncsPrivate.m, IOBufDevice.m, IONetwork.m,
IONetbufQueue.m, devswAndVfssw.m) in the SPARC build at -O3, and the three lock classes of plan 1052 at -O3 instead of -O2.
Run m3p1055-cc = the m3p1052-cc lines (prefix V1052__ -> V1055__; the six lock lines are the -O3 ones of m6p1051-sparc-p01) + the ten lines of
m6p1054-sparc-p05 (output renamed), from m3p1055-stage.  compare accepts only if every *_ok entry below holds (plan 1055.3).
SPARC only, compile only (no link, no boot).
  python3 10_tools/reconstruction/m6_sparc_g2adopt.py cmd | compare RECORD.json
"""
import sys, os, json, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import l1_sparc as L
import m5_sparc_dfp as DF
import m5_sparc_dfadopt as DA
import m5_sparc_probe as P
import m4_sparc_faadopt as FA
import m4_sparc_pradopt as PR
import m5_sparc_vuadopt as VA
import m6_sparc_lkp as K
import m6_sparc_lkadopt as A

ROOT, R, NDRV, sha, rb = A.ROOT, A.R, A.NDRV, A.sha, A.rb
RUN, PREFIX, BASE_RUN, BASE_PREFIX = 'm3p1055-cc', 'V1055__', 'm3p1052-cc', 'V1052__'
BASE_CMD = ('08_build/runs/tools/m3p1052-cc.cmd', '5e32a2c4290aa8b0728fde070dfe0b74b3907a0ba752f73587b3eb356b2427e7')
LOCK_CMD = ('08_build/runs/tools/m6p1051-sparc-p01.cmd', '09eea5ec90ee8e00079a1943b90568486388dc829fc4c15e64c327d00ec4ff1f')
G2_CMD = ('08_build/runs/tools/m6p1054-sparc-p05.cmd', '2354003450730325df687b38d45ede3103079cb2ce802b219be726467dc03a9e')
LOCK_RID, G2_RID = 'm6p1051-sparc-p01', 'm6p1054-sparc-p05'
STAGE, STAGE_BASE, STAGE_G2 = R + 'tools/m3p1055-stage', R + 'tools/m3p1052-stage', R + 'tools/m6p1054-p05-stage'
STAGE_N = (968, 76, 86, 40)
GATES, GATES1052 = '08_build/artifacts/m3p1055/gates/gates.json', '08_build/artifacts/m3p1052/gates/gates.json'
RECS = collections.OrderedDict([
    (1050, ('09_validation/reconstruction/sparc-m6-survey-1050-20261221.json', 'fb138664b72875fb9cbc3f5fbc96c7f65ef65bb9a6fa6bb67da57c92e57ea9b6')),
    (1051, ('09_validation/reconstruction/m6-sparc-locks-1051-20261221.json', '95600a84eab5292edf58646af9c7f3ff659dcf7dd4792d0502870948d24b8fb1')),
    (1052, ('09_validation/reconstruction/m6-sparc-locks-adopt-1052-20261221.json', '2e6c81e336be2fcedc1889c4473b42e0c5f4a6cd5c36c576269c1affd0ed22c0')),
    (1054, ('09_validation/reconstruction/m6-sparc-g2-1054-20261222.json', 'e03165024dad2d2b80138e8741bd0039ab42223fe9279cc5473a43546eccf42c')),
    ('x86', ('09_validation/reconstruction/m6-sparc-g2-x86-1054-20261222.json', '427a57ebb8b3ee3ea754d9bdc0c313394271a59f20ba0cd8163ca28b09db96ea'))])
FP = tuple('08_build/artifacts/m6p1055/full-tools-%s.txt' % x for x in ('pre', 'post'))
LOCKS = A.UNITS
NEW = collections.OrderedDict([('generalFuncsPrivate', 359), ('IOBufDevice', 217), ('IONetwork', 241), ('IONetbufQueue', 215), ('devswAndVfssw', 310)])   # order of p05
OUTNAME = {u: '%sL2_%03d__%s.o' % (PREFIX, n, u) for u, n in list(LOCKS.items()) + list(NEW.items())}
GONE = ['_IOGetKernPort']
WANT = ['.objc_class_name_IODirectDevice', '__io_convert_port_in', '__io_convert_port_out', '__io_get_kern_port', '__io_host_priv_self', '__io_task_get_port',
        '__io_vm_task', '__io_vm_task_current', '__io_vm_task_pmap', '__io_vm_task_self']
COUNTS = dict(all=(206, 215), strict=(361, 370))
BSS_UNIT, BSS = 'generalFuncsPrivate', (0xf01330b4, 0xf01330c4)
NET = 'src/driverkit/libDriver/Kernel/IONetwork.m'
NET_SHA = '88cbf154665c072c7d3ba3696f6482b7bddc4414e74829518bd1c0e83f26c636'
X86_STAGED = R + 'm6p1054-x86-net03/src/src/driverkit/libDriver_neg/Kernel/IONetwork.m'
DOCS = ['07_kernel/PROVENANCE.tsv', '07_kernel/MODIFICATIONS.md', '06_reconstruction/evidence/x86-IONetwork.md']


def split(p, pin):
    assert sha(p) == pin
    t = rb(p).decode('latin1').split('\n')
    return [l for l in t if l.startswith(('RUN ', 'RUNIN '))], [l for l in t if l.startswith('EXPECT ')]


def lines_now():
    br, be = split(*BASE_CMD)
    assert (len(br), len(be)) == (630, 316) and all(l.startswith('RUN ') for l in br[:624]) and all(l.startswith('RUNIN ') for l in br[624:])
    assert all(l.count(BASE_PREFIX) == l.count('stage/' + BASE_PREFIX) <= 1 and PREFIX not in l for l in br)
    runs = [l.replace('stage/' + BASE_PREFIX, 'stage/' + PREFIX) for l in br]
    exps = ['EXPECT ' + PREFIX + l.split()[1][len(BASE_PREFIX):] for l in be]
    lr, _ = split(*LOCK_CMD)
    for j, u in enumerate(LOCKS):
        i, k = 624 + 2 * j, 4 * j + 2 * K.OPTS.index('O3')
        o = '@R/stage/' + K.out('01', u, 'O3')
        now = [lr[k], lr[k + 1].replace(o, '@R/stage/' + OUTNAME[u])]
        assert lr[k + 1].count(o) == 1 and [x.replace(' -O3 ', ' -O2 ') for x in now] == runs[i:i + 2] and all(x.count(' -O3 ') == 1 for x in now), u
        runs[i:i + 2] = now
    gr, ge = split(*G2_CMD)
    assert (len(gr), len(ge)) == (10, 5)
    for j, u in enumerate(NEW):
        o = 'P1054p05__%s.o' % u
        assert ge[j] == 'EXPECT ' + o and gr[2 * j].endswith(' -M Kernel/%s.m' % u) and gr[2 * j + 1].endswith(' -o @R/stage/' + o) and all(' -O3 ' in x for x in gr[2 * j:2 * j + 2])
        runs += [gr[2 * j], gr[2 * j + 1].replace('@R/stage/' + o, '@R/stage/' + OUTNAME[u])]
        exps.append('EXPECT ' + OUTNAME[u])
    assert (len(runs), len(exps), len(set(exps))) == (640, 321, 321)
    return runs, exps


def cmd_cmd():
    import kr_run
    os.chdir(ROOT)
    runs, exps = lines_now()
    FA.write_cmd(RUN, 'plan 1055 (D393): the m3p1052-cc lines (prefix renamed, the lock classes at -O3) and the five units of m6p1054-sparc-p05, from %s' % STAGE, runs, exps)
    r, e = kr_run.parse_cmdfile(R + 'tools/' + RUN + '.cmd')
    assert (len(r), len(e)) == (640, 321)


def same_as(u, k, old, old_rid, pk):
    """object u of RUN (its lines k, k+1) against the probe object old of old_rid (lines pk, pk+1): canon, the logs with the run directory renamed."""
    p, q, v = R + RUN + '/out/' + OUTNAME[u], R + old_rid + '/out/' + old, collections.OrderedDict()
    a, na = A.canon(p, RUN)
    b, nb = A.canon(q, old_rid)
    x, y = [VA.log(R + RUN + '/out/_log', i) for i in (k, k + 1)], [VA.log(R + old_rid + '/out/_log', i) for i in (pk, pk + 1)]
    ren = lambda t: t.replace((NDRV + R + RUN + '/').encode(), (NDRV + R + old_rid + '/').encode())
    v['object'] = [OUTNAME[u], sha(p), sha(q)]
    v['equal_probe'] = a == b and na == nb
    v['run_dir_names'] = na
    v['stderr_empty'] = x[0][0] == x[1][0] == b''
    v['deps_equal_probe'] = ren(x[0][1]) == y[0][1] and x[1][1] == y[1][1] == b''
    v['ok'] = v['equal_probe'] and v['stderr_empty'] and v['deps_equal_probe']
    return v


def others39():
    r = json.load(open(PR.REC))['summary']['units'][PR.BSS_UNIT]['bss']
    assert r['classification'] == 'CODE+BSS_INFERRED'
    return PR.others38() + [(int(r['candidate'][0], 16), int(r['candidate'][1], 16), PR.OUTNAME[PR.BSS_UNIT])]


def bss_of(path, oth):
    """the plan 1035 rule: zerofill_sparc.analyse unique with its seven checks, the expected place, no overlap, the negative check detected."""
    import zerofill_sparc as Z
    import m5_sparc_minimon as MM
    import m4_sparc_ksadopt as KSA
    z = Z.analyse(P.OrigImg('sparc'), OUTNAME[BSS_UNIT], path)
    ov = MM.overlaps(BSS, oth)
    ck = (z['problems'] == [] and z['solve'] == 'unique' and len(z['checks']) == 7 and all(z['checks'].values()) and tuple(z.get('candidate') or ()) == BSS and ov == []
          and (z['references'], dict(z['kinds'])) == (17, {'LO10 local': 9, 'HI22 local': 8}))
    con = Z.conclude(ck, z['negative_check']['detected'] is True)
    return dict(candidate=[hex(x) for x in BSS], against=len(oth), overlapping=ov, neighbours=KSA.neighbours(BSS, oth), analysis={k: v for k, v in z.items() if k != 'records'},
                conclusion=con, classification='CODE+BSS_INFERRED' if con == 'reference-inferred' else None)


def documents_ok():
    pv = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n')]
    r = [x for x in pv if x[0] == '07_kernel/' + NET]
    md = [l for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n') if 'plan 1055 (D393)' in l]
    return (len(r) == 1 and 'plan 1055 (D393)' in r[0][5] and r[0][5].endswith('file SHA-256 ' + NET_SHA) and len(md) == 1 and '`%s`' % NET in md[0]
            and open(DOCS[2], encoding='utf-8').read().count(NET_SHA) == 1)


def cmd_compare(outp):
    import stage_sparc as SS
    import objc_sparc_place as Q
    os.chdir(ROOT)
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    S = collections.OrderedDict()
    rec = {k: json.load(open(p)) for k, (p, _) in RECS.items()}
    S['image_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['records_ok'] = (all(sha(p) == h for p, h in RECS.values()) and rec[1052]['summary']['accepted'] is True and all(rec[1051]['summary']['supported'][u]['O3'] for u in LOCKS)
                       and rec[1054]['iteration'] == 'p05' and all(rec[1054]['integrity'].values()) and 'not supported' not in rec[1054]['status'].values()
                       and list(sorted(rec[1054]['status'])) == sorted(NEW) and rec['x86']['run_ok'] and rec['x86']['equal_to_reference'] == {'base': True, 'neg': True})
    S['texts_ok'] = (sorted(SS.ADD_07) == sorted(SS.PS1055) and {v[1] for v in SS.ADD_07.values()} == {1055} and all(sha(SS.ADD_07[k][0]) == h for k, h in SS.PS1055.items())
                     and SS.PS1055[NET] == NET_SHA == sha(X86_STAGED) == sha(STAGE_G2 + '/' + NET))
    S['documents_ok'] = documents_ok()
    S['fingerprints_ok'] = rb(FP[0]) == rb(FP[1]) == rb(DA.FP_BASE)
    m, b = json.load(open(STAGE + '.manifest.json')), {e[0]: e for e in json.load(open(STAGE_BASE + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(files=len(f), replaced=len(m['replaced']), added=len(m['added']), precheck=len(m['precheck']), manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 1055 and m['test_stage'] == STAGE_BASE and m['test_stage_manifest_sha256'] == SS.STAGE_1052_SHA == sha(STAGE_BASE + '.manifest.json')
                     and (len(f), len(m['replaced']), len(m['added']), len(m['precheck'])) == STAGE_N and all(x['ok'] for x in m['precheck'])
                     and set(f) == set(b) | set(SS.ADD_07) and all(f[k] == b[k] for k in b) and P.walk(STAGE) == {k: e[2] for k, e in f.items()} == P.walk(STAGE_G2))
    g, g0 = json.load(open(GATES)), json.load(open(GATES1052))
    S['gates_ok'] = g['plan'] == 1055 and set(g['gates']) == set(g0['gates']) | {'sparc1052'} and len(g['gates']) == 101 and all(v['ok'] for v in g['gates'].values())
    runs, exps = lines_now()
    S['run'], names = A.integrity(RUN, STAGE)
    S['run_ok'] = all(S['run'].values())
    S['commands_ok'] = A.run_lines(RUN) == runs and ['EXPECT ' + x for x in names] == exps
    bd, rd = R + BASE_RUN + '/out/', R + RUN + '/out/'
    bn = [l.split()[1] for l in split(*BASE_CMD)[1]]
    S['cohort'] = dict(objects=313, differ=[x for x in bn[:313] if rb(bd + x) != rb(rd + PREFIX + x[len(BASE_PREFIX):])],
                       logs_differ=[k for k in range(624) if VA.log(bd + '_log', k) != VA.log(rd + '_log', k)])
    S['cohort_ok'] = S['run_ok'] and not S['cohort']['differ'] and not S['cohort']['logs_differ']
    img = L.Image(P.IMG['sparc'])
    recs, syms = Q.image_records(img), DF.orig_symbols(macho_obj.parse(rb(P.IMG['sparc'])))
    S['locks'], S['units'] = collections.OrderedDict(), collections.OrderedDict()
    for j, u in enumerate(LOCKS):
        v = same_as(u, 624 + 2 * j, K.out('01', u, 'O3'), LOCK_RID, 4 * j + 2 * K.OPTS.index('O3'))
        w = A.judge(img, syms, recs, set(f), rd + OUTNAME[u], u)
        v['verdict'], v['module'] = w['verdict'], w['module']
        v['sections_equal_O2'] = A.canon(rd + OUTNAME[u], RUN)[0]['sections'] == A.canon(bd + BASE_PREFIX + OUTNAME[u][len(PREFIX):], BASE_RUN)[0]['sections']
        v['probe_sha_ok'] = v['object'][2] == rec[1051]['summary']['units'][u]['O3']['object_sha256']
        v['ok'] = v['ok'] and w['ok'] and v['sections_equal_O2'] and v['probe_sha_ok']
        S['locks'][u] = v
    S['locks_ok'] = all(v['ok'] for v in S['locks'].values())
    oth = others39()
    for j, u in enumerate(NEW):
        r = rec[1054]['units'][u]
        v = same_as(u, 630 + 2 * j, 'P1054p05__%s.o' % u, G2_RID, 2 * j)
        v['probe_sha_ok'], v['probe_status'], v['row'], v['kind'], v['bss'] = v['object'][2] == r['object_sha256'], r['status'], r['row'], r['kind'], None
        if r['kind'] == 'objc':
            q = Q.compare(img, rd + OUTNAME[u], recs)
            v['verdict'] = q['object_verdict']
        elif u == BSS_UNIT:
            v['bss'] = bss_of(rd + OUTNAME[u], oth)
            v['verdict'] = v['bss']['classification'] if r['status'] == 'text+data supported, bss unverified' else None
        else:
            sp = L.placements_from_image(img, rd + OUTNAME[u])
            v['verdict'] = L.compare(img, rd + OUTNAME[u], sp, by_symbol=set(sp))['object_verdict']
        v['ok'] = v['ok'] and v['probe_sha_ok'] and v['verdict'] == ('CODE+BSS_INFERRED' if u == BSS_UNIT else 'OBJECT_MATCH')
        S['units'][u] = v
    S['units_ok'] = all(v['ok'] for v in S['units'].values())
    old, five = [rd + x for x in names[:316]], [rd + OUTNAME[u] for u in NEW]
    bd_, bu, bc, b2 = DA.cohort(old)
    ad, au, ac, a2 = DA.cohort(old + five)
    sd, su, sc, s2 = DA.cohort(five)
    S['names'] = collections.OrderedDict(defined_twice=a2, overlap=sorted(sd & bd_), defined=len(sd), common_sizes_differ=sorted(n for n in sc if len(ac[n]) != 1),
                                         common_added=sorted(set(sc) - set(bc) - bd_))
    for k, cc in (('all', True), ('strict', False)):
        x, y = DA.missing(bd_, bu, bc, cc), DA.missing(ad, au, ac, cc)
        S['names'][k] = dict(before=len(x), after=len(y), gone=sorted(x - y), new=sorted(y - x))
    n_ = S['names']
    S['names_ok'] = (not a2 and not n_['overlap'] and n_['defined'] == 31 and not n_['common_sizes_differ'] and n_['common_added'] == ['_IOTask', '_IOTask_kern']
                     and all((n_[k]['before'], n_[k]['after'], n_[k]['gone'], n_[k]['new']) == COUNTS[k] + (GONE, WANT) for k in COUNTS))
    was, now = FA.bss_objects(R + BASE_RUN, bn), FA.bss_objects(R + RUN, names)
    S['bss_set'] = dict(before=len(was), now=len(now), new=sorted(set(now) - set(was)))
    S['bss_set_ok'] = len(was) == 39 and set(was) < set(now) and len(now) == 40 and len(S['bss_set']['new']) == 1 and BSS_UNIT in S['bss_set']['new'][0]
    S['accepted'] = all(S[k] for k in S if k.endswith('_ok'))
    om = [K.MODULE[u] for u in LOCKS] + ['Kernel/%s.m' % u for u in ('IOBufDevice', 'IONetwork', 'IONetbufQueue')]
    S['m6_objc_modules'] = dict(modules=73, OBJECT_MATCH=om, CODE_BSS_INFERRED=['Kernel/generalFuncsPrivate.m'], remaining=73 - len(om) - 1) if S['accepted'] else None
    S['m6_other_files'] = ['Kernel/devswAndVfssw.m'] if S['accepted'] else None
    S['m4_ledger'] = dict(accepted=DA.LEDGER_M4[0], by_grade=DA.LEDGER_M4[1], changed=False)
    files = ([P.IMG['sparc'], BASE_CMD[0], LOCK_CMD[0], G2_CMD[0], STAGE + '.manifest.json', STAGE_BASE + '.manifest.json', STAGE_G2 + '.manifest.json', GATES, GATES1052, PR.REC]
             + [p for p, _ in RECS.values()] + [R + 'tools/' + RUN + '.cmd', R + RUN + '/run.cmd', R + RUN + '/output.manifest', DA.FP_BASE] + list(FP) + [v[0] for v in SS.ADD_07.values()] + DOCS)
    here = os.path.dirname(os.path.abspath(__file__))
    out = dict(plan=1055, decisions=['D392', 'D393'], run=RUN, stage=STAGE, inputs={x: sha(x) for x in files},
               tools={t: sha(os.path.join(here, t)) for t in ('m6_sparc_g2adopt.py', 'm6_sparc_lkadopt.py', 'm6_sparc_lkp.py', 'objc_sparc_place.py', 'objc_meta_sparc.py', 'stage_sparc.py',
                                                             'pre1055_tree.py', 'pre1055.json', 'zerofill_sparc.py', 'm4_sparc_pradopt.py', 'm5_sparc_dfadopt.py', 'm5_sparc_probe.py',
                                                             'm4_sparc_faadopt.py', 'm5_sparc_vuadopt.py', 'l1_sparc.py', 'l1_compare.py', 'macho_obj.py', 'sparc_reloc.py', 'kr_run.py')},
               limits='SPARC only, compile only (no link, no boot); the level of the lock classes, IOBufDevice and IONetbufQueue is not decided by the bytes; the __bss place is inferred from '
                      'the references to it; COMMON allocation, link-time name resolution, __OBJC section order, selector and string pooling are not verified; of the x86 kernel only the '
                      'IONetwork object of the changed text was compiled again',
               summary=S)
    with open(outp, 'x') as f_:
        f_.write(json.dumps(out, indent=1) + '\n')
    print({k: S[k] for k in S if k.endswith('_ok') or k == 'accepted'})
    print(S['stage'], S['bss_set'], S['m6_objc_modules'])
    for u, v in list(S['locks'].items()) + list(S['units'].items()):
        print('%-20s %-18s %s' % (u, v['verdict'], v['ok']))
    return S['accepted']


def main():
    a = sys.argv[1:]
    if a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'compare':
        sys.exit(0 if cmd_compare(a[1]) else 1)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
