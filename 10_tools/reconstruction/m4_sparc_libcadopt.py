#!/usr/bin/env python3
"""m4_sparc_libcadopt.py -- plan 935 (D239, D240, D242): the five SPARC libc overlays 07_kernel/v183.34/sparc/src/machdep/i386/libc/
{index,strchr,strrchr,memchr,strncat}.c (stage_sparc.py --plan 935).  Run m3p935-cc recompiles from m3p935-stage the 226 objects of the
plan 930 run m3p930-cc (output prefix V930__ -> V935__ only) and then the six libc units (the plan 932 k -M and compile lines, output prefix
P932k__ -> V935__ only).  The 226 objects must be file-identical to m3p930-cc and the shared commands 0-449 must have its status and logs;
each libc object must be supported by its probe judgement and file-identical to its probe object (plan 933 v2: index, strrchr, strchr,
memchr; plan 932 k: strcat; plan 934 s01: strncat), with the same -M and compile logs.
SPARC only, compile only; the plan 930 and 932-934 tools are used, not changed.
  python3 10_tools/reconstruction/m4_sparc_libcadopt.py cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections, difflib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m5_sparc_vmimpact as VI
import m4_sparc_libc as L
import m4_sparc_libc2 as A
import m4_sparc_sccs as SC
import m3_sparc_wide as W
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p935-cc', '08_build/runs/tools/m3p935-stage'
PREFIX = 'V935__'
BASE_RUN, BASE_PREFIX = 'm3p930-cc', 'V930__'
BASE_CMD = '08_build/runs/tools/m3p930-cc.cmd'
BASE_N = (450, 226)                                          # RUN and EXPECT lines of m3p930-cc
STAGE_930 = '08_build/runs/tools/m3p930-stage'
STAGE_930_SHA = 'd8dbc661dc6a67e076683395dce0455ac61e7811ded9f753c01b61dfc56c044b'
STAGE_809 = '08_build/runs/tools/m3p809-stage'
STAGE_809_SHA = '59becee0e91acec5563ca4ddb682f30b220e38db2b52fb3a193c1e906814cdaa'
GATES = '08_build/artifacts/m3p935/gates/gates.json'
GATES930 = '08_build/artifacts/m3p930/gates/gates.json'
FP935 = ('08_build/artifacts/m3p935/tools-pre.txt', '08_build/artifacts/m3p935/tools-post.txt')
FP934_POST = ('08_build/artifacts/m4p934/tools-post.txt', '999e65712e5d2fc67aa63da8e766b14f14df8637ee404e6e42ae4bf46995d8e7')
ADOPT930 = ('09_validation/reconstruction/m5-sparc-ptrace-adopt-20261121.json', '925be63c956a52eeb31fb66c6878362b419734aa6a45db38ae942ea81666a15b')
REC932 = ('09_validation/reconstruction/m4-sparc-libc-932-20261121.json', '8f7085ac4303587689a7d4bdefa14c1ae75533e843b0cc71d365f737e7cb1152')
REC933 = ('09_validation/reconstruction/m4-sparc-libc-933-20261121.json', 'b91c0fd3ffe7648500b40863f035980cd35b4bcf65a7b73d7dd1e47bc57cd757')
REC934 = ('09_validation/reconstruction/m4-sparc-sccs-934-20261122.json', 'b3322cdc969d138154227e91a3b0e9a2b54de2dcff009ea62bf832df52a4fcdc')
TOOLS_REF = '08_build/runs/m3p832-cc/tools.actual'
REC = '09_validation/reconstruction/m4-sparc-libc-adopt-20261122.json'
README = '07_kernel/v183.34/README.md'
OVL_STEMS = ('index', 'strchr', 'strrchr', 'memchr', 'strncat')
OVL = lambda s: '07_kernel/v183.34/sparc/' + L.SRC(s)
DIFF = lambda s: '06_reconstruction/evidence/sparc-%s.diff' % s
OVL_SHA = {'index': 'd3e6f2c3b4a3eb668fcbf66082d318b0c8b957db084159ea3f2d012cbe17fcd3', 'strchr': 'e3f8d15498e9d33586bbc902d8c33f6ac774239e7d71f58bd0f7f3187f34c00a',
           'strrchr': '462fbcba8d49fb2147adebd00142f1bae27261fc0f41eae280085365159052cf', 'memchr': '4d8a89bb1b13ba1f0564559ee7a1935af48b4862897a1f4309aa9184a0088c3d',
           'strncat': 'b775a00041a56d56b0278075522b058e2b42abbf0480d9bfb6e6383eb14a8fc1'}
DIFF_LINES = {'index': [3, 1], 'strchr': [3, 1], 'strrchr': [2, 1], 'memchr': [8, 14], 'strncat': [1, 0]}
# the plan 935 document rows (SHA-256 of the exact row text, written by scratch/p935/write935.py; time-independent: only these rows are read)
PROV_ROW_SHA = {'index': 'fcbbace37fc0a186d4a0bc323ddf43eacdb64cafa0902a8799f41afa43bb3dfe', 'strchr': '72775f396841cfcb437ac77f44ca7ae704ec5a0daa52c7edc218bf0308a1fdb0',
                'strrchr': '4b5ca9867e67c3bd7809e3fe66f1038de94e9f5c85e81462353d6001d622094f', 'memchr': 'bea614cec45bfad8305a32675640bf7d735c9416240dac33bb407ee4f5307e0d',
                'strncat': '1530c8ca59bcb918581586626e4b094bf523bc6b54c0f5a7725bdc98d9b40e21'}
MOD_ROW_SHA = {'index': 'c5b9f45e3a728c8a6125377e56ac083a01279768334aff60145a4d64be950c16', 'strchr': 'ac510c4a2a2e65809e8e5d672e4294ba82d75d1e0c4f9e2043539cbf980da769',
               'strrchr': '409a09b004700df00f6fcf8cade6c719e92500ef19037e9c248df962a09e9437', 'memchr': '5f46fd1f686414659e23d77d7b216483213632331bbc1cebd9ec41a0dbe59db5',
               'strncat': 'd86be357c6bd9ff8ac45eb5da1e9624bcbd9718d30f06928676a7d4bb8505490'}
README_SENT_SHA = 'c27f19c633116e2e21e9db4cc5259640d9fd398b15bdff40e0dc2c15558730f3'
README_SENT_LEN = 820                                     # characters of the plan 935 sentence
DECISIONS = {'D239': 'v2 지역 char (Recommended)', 'D240': '같은 경로 SPARC 덮어쓰기 (Recommended)', 'D242': 's01 로 SPARC 덮어쓰기 (Recommended)'}
# per libc unit (L.UNITS order): the probe source of the accepted object: (kind, run, index of its -M line in that run)
PROBE = {'index': ('933', 'm4p933-sparc-v2', 0), 'strcat': ('932', 'm4p932-sparc-k', 2), 'strrchr': ('933', 'm4p933-sparc-v2', 2),
         'strchr': ('933', 'm4p933-sparc-v2', 4), 'memchr': ('933', 'm4p933-sparc-v2', 6), 'strncat': ('934', 'm4p934-sparc-s01', 0)}
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'libc_ok', 'tally221_ok', 'provenance_ok', 'modifications_ok', 'readme_ok',
               'decision_ok', 'diff_ok')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_libcadopt.py) ----
def rename(lines, old, n_out, n_exp):
    """lines with the output prefix old -> PREFIX only: every RUN -o and EXPECT name renamed, nothing else (word by word)."""
    out, n_o, n_e = VI.rename_cmd(lines, PREFIX, old)
    assert (n_o, n_e) == (n_out, n_exp), (n_o, n_e)
    for a, b in zip(lines, out):
        wa, wb = a.split(), b.split()
        assert len(wa) == len(wb) and [i for i, (x, y) in enumerate(zip(wa, wb)) if x != y] == \
            ([wa.index('-o') + 1] if wa[0] == 'RUN' and '-o' in wa else [1] if wa[0] == 'EXPECT' else []), a[:80]
    return out


def adopt_lines(base_text, k_runs, k_exps):
    """the m3p935-cc RUN and EXPECT lines: the m3p930-cc lines (V930__ -> V935__) then the plan 932 k libc -M and compile lines
    (P932k__ -> V935__, L.UNITS order); EXPECT in the same order, the six libc names last."""
    Ls = base_text.split('\n')
    assert all(l.startswith(('RUN ', 'EXPECT ', '# ')) or l == '' for l in Ls) and Ls[0].startswith('# ') and sum(1 for l in Ls if l.startswith('#')) == 1
    br, be = [l for l in Ls if l.startswith('RUN ')], [l for l in Ls if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N and all(e.split()[1].startswith(BASE_PREFIX) for e in be)
    assert len(k_runs) == 12 and all(' -M ' in k_runs[i] for i in range(0, 12, 2)) and all(' -c ' in k_runs[i] for i in range(1, 12, 2))
    assert k_exps == ['EXPECT ' + L.OUT('k', u[1], u[0]) for u in L.UNITS]
    runs = rename(br, BASE_PREFIX, sum(1 for l in br if '-o' in l.split()), 0) + rename(k_runs, 'P932k__', 6, 0)
    exps = rename(be, BASE_PREFIX, 0, len(be)) + rename(k_exps, 'P932k__', 0, 6)
    assert len(runs) == 462 and len(exps) == 232 and len(set(exps)) == 232
    assert exps[226:] == ['EXPECT %s%s__%s.o' % (PREFIX, u[1], u[0]) for u in L.UNITS]
    assert runs[450::2] == k_runs[0::2] and sum(1 for l in runs if ' -c ' in l) == 232 and sum(1 for l in runs if ' -M ' in l) == 230
    for i in range(6):                                       # each libc pair: the -M line of its compile line, the output = its EXPECT name
        assert runs[451 + 2 * i].split()[-1] == 'stage/' + exps[226 + i].split()[1] and W.dep_line(runs[451 + 2 * i]) == runs[450 + 2 * i], i
    assert sum(l.count(BASE_PREFIX) for l in runs + exps) == 0 and sum(l.count('P932k__') for l in runs + exps) == 0
    return runs, exps


def gates_ok(g935, g930):
    """the gate names = the plan 930 names + sparc930, every one ok."""
    return set(g935) == set(g930) | {'sparc930'} and 'sparc930' not in g930 and all(v['ok'] for v in g935.values())


def readme_ok(lines, before):
    """61 split lines; line 46 = the line 46 of the plan 935 backup followed by the plan 935 sentence (pinned by length and SHA;
    time-independent: later sentences may follow it); the libc overlay directory named once in the file."""
    if len(lines) != 61 or len(before) != 61 or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    return (shab(tail[:README_SENT_LEN].encode('utf-8')) == README_SENT_SHA
            and sum(l.count('sparc/src/machdep/i386/libc/') for l in lines) == 1
            and all(sum(l.count('`%s.c`' % s) for l in lines) >= 1 for s in OVL_STEMS))


def decision_ok(lines):
    """exactly one row each of D239, D240, D242: user-confirmed, with the chosen option."""
    for d, choice in DECISIONS.items():
        r = [l for l in lines if l.startswith('| %s |' % d)]
        if len(r) != 1 or not r[0].startswith('| %s | 사용자 확정 |' % d) or choice not in r[0]:
            return False
    return True


def accept(S, U):
    """every gate true and each libc unit supported and file-identical to its probe object with equal logs (equal judgement alone is not enough)."""
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS) and len(U) == 6
                and all(u.get('supported') is True and u.get('probe_file_equal') is True and u.get('logs_equal_probe') is True for u in U.values()))


# ---- file parts ----
def probe_lines():
    """the plan 932 k lines = its frozen command file."""
    r, e = L.commands('k')
    frozen = open(os.path.join('08_build/runs/tools', L.RID % 'k' + '.cmd')).read().split('\n')
    assert [l for l in frozen if l.startswith('RUN ')] == r and [l for l in frozen if l.startswith('EXPECT ')] == e
    return r, e


def lines_now():
    r, e = probe_lines()
    return adopt_lines(open(BASE_CMD).read(), r, e)


def cmd_cmd():
    runs, exps = lines_now()
    p = os.path.join('08_build/runs/tools', RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 935 (D239, D240, D242): the plan 930 m3p930-cc lines (226 objects; output prefix renamed only) and the plan 932 k libc -M and '
                'compile lines of the six units (output prefix renamed only), from m3p935-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def probe_runs():
    """the probe runs, each checked by its own tool's run checks: {kind: (log dir, object dir, checks ok)}."""
    out = {}
    r, e = L.commands('k')
    rdir, pub, base, status, chk, logs, failed = L.run_info('k', r, e)
    out['932'] = (os.path.join(base, '_log'), base, all(chk.values()) and not pub and sorted(failed) == [9])
    r, e = A.commands('v2')
    rdir, pub, base, status, chk, failed = A.run_info('v2', r, e)
    out['933'] = (os.path.join(base, '_log'), base, all(chk.values()) and pub and not failed)
    r, e = SC.commands()
    rdir, pub, base, status, chk, failed, state = SC.run_info(r, e)
    out['934'] = (os.path.join(base, '_log'), base, all(chk.values()) and pub and state == 'ok')
    return out


def probe_object(stem):
    """the probe object path and SHA as its record states it (records pinned)."""
    kind = PROBE[stem][0]
    if kind == '932':
        o = json.load(open(REC932[0]))['summary']['k']['units'][stem]['object']
    elif kind == '933':
        o = json.load(open(REC933[0]))['summary']['v2']['units'][stem]['object']
    else:
        o = json.load(open(REC934[0]))['summary']['s01']['unit']['object']
    return o[0], o[1]


def cmd_compare(out):
    import macho_obj
    import stage_sparc as SS
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    mains = {u[0]: open('07_kernel/' + L.SRC(u[0]), 'rb').read() for u in L.UNITS}
    S['main_sha_ok'] = all(shab(mains[u[0]]) == u[5] for u in L.UNITS)
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    ovl = {s: open(OVL(s), 'rb').read() for s in OVL_STEMS}
    S['overlay_ok'] = all(shab(ovl[s]) == OVL_SHA[s] and ovl[s] == SS.libc_build(s, mains[s].decode('latin1'), 935).encode('latin1')
                          and SS.libc_restore(s, ovl[s], mains[s]) == mains[s]
                          and SS.libc_number_back(s, ovl[s]) == open(os.path.join(SS.LIBC[s][2], L.SRC(s)), 'rb').read() for s in OVL_STEMS)
    S['no_strcat_overlay'] = not os.path.exists('07_kernel/v183.34/sparc/' + L.SRC('strcat')) and not os.path.exists('07_kernel/v183.34/common/' + L.SRC('strcat'))
    fp = [open(x).read() for x in FP935]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP934_POST[0]).read() and sha(FP934_POST[0]) == FP934_POST[1]
    S['records_ok'] = all(sha(p) == h for p, h in (ADOPT930, REC932, REC933, REC934))
    pobj = {u[0]: probe_object(u[0]) for u in L.UNITS}
    S['probe_objects_ok'] = all(sha(p) == h for p, h in pobj.values())
    S['global_ok'] = all(S[k] for k in ('main_sha_ok', 'image_sha_ok', 'overlay_ok', 'no_strcat_overlay', 'fingerprints_ok', 'records_ok', 'probe_objects_ok'))
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_930 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    lrel = sorted(L.SRC(s) for s in OVL_STEMS)
    S['stage'] = dict(plan=m['plan'], base=m['base'], base_manifest_sha256=m['base_manifest_sha256'], overlays=m['overlays'], test_stage=m['test_stage'],
                      test_stage_manifest_sha256=m['test_stage_manifest_sha256'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      replaced_counts={r: m['replaced'].count(r) for r in lrel}, precheck=[x['check'] for x in m['precheck']],
                      precheck_ok=len(m['precheck']) == 3 and all(x['ok'] for x in m['precheck']),
                      differ_from_930=sorted(k for k in f if k in b and f[k][2] != b[k][2]), same_paths=set(f) == set(b),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 935 and m['base'] == STAGE_809 and m['base_manifest_sha256'] == STAGE_809_SHA == sha(STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_930
                     and m['test_stage_manifest_sha256'] == STAGE_930_SHA == sha(STAGE_930 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (67, 9) and all(v == 1 for v in S['stage']['replaced_counts'].values())
                     and S['stage']['precheck_ok'] and all(f[L.SRC(s)] == [L.SRC(s), OVL(s), OVL_SHA[s]] for s in OVL_STEMS)
                     and S['stage']['same_paths'] and S['stage']['differ_from_930'] == lrel and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    S['gates_plan'] = g['plan']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = g['plan'] == 935 and gates_ok(g['gates'], json.load(open(GATES930))['gates'])
    # the run
    runs, exps = lines_now()
    rdir = os.path.join('08_build/runs', RUN)
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [RUN, str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['src_is_stage'] = SC.src_entries(exp) == {k: (h, os.path.getsize(os.path.join(STAGE, k))) for k, h in P.walk(STAGE).items()}
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == STAGE
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(os.path.join('08_build/runs/tools', RUN + '.cmd')).read().split('\n')[1:-1] == runs + exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    logd = os.path.join(rdir, 'out', '_log')
    status = [l.split() for l in open(os.path.join(logd, 'status')).read().splitlines()] if pub else []
    chk['published'] = pub
    chk['status'] = VA.status_ok(status, len(runs))
    names = [e.split()[1] for e in exps]
    chk['output_manifest'] = pub and VA.output_manifest_ok(rdir, names)
    S['run_checks'] = chk
    S['run_ok'] = all(chk.values())
    # the 226 objects and the shared commands against m3p930-cc
    bdir = os.path.join('08_build/runs', BASE_RUN)
    bnames = [l.split()[1] for l in open(BASE_CMD).read().split('\n') if l.startswith('EXPECT ')]
    keys = [n[len(PREFIX):] for n in names[:226]]
    S['cohort_keys_ok'] = keys == [n[len(BASE_PREFIX):] for n in bnames] and len(keys) == 226
    rows = [dict(key=k, base_equal=sha(os.path.join(rdir, 'out', PREFIX + k)) == sha(os.path.join(bdir, 'out', bn))) for k, bn in zip(keys, bnames)]
    n = BASE_N[0]
    bst = [l.split() for l in open(os.path.join(bdir, 'out', '_log', 'status')).read().splitlines()]
    S['cohort'] = dict(objects=len(rows), file_identical=sum(r['base_equal'] for r in rows), not_identical=sorted(r['key'] for r in rows if not r['base_equal']),
                       logs_differ=[k for k in range(n) if VA.log(os.path.join(bdir, 'out', '_log'), k) != VA.log(logd, k)],
                       shared_status_equal=len(bst) == n and status[:n] == bst)
    S['cohort_ok'] = (S['cohort_keys_ok'] and S['run_ok'] and S['cohort']['objects'] == 226 and not S['cohort']['not_identical']
                      and not S['cohort']['logs_differ'] and S['cohort']['shared_status_equal'])
    # the six libc units
    pr = probe_runs()
    S['probe_runs_ok'] = {k: v[2] for k, v in pr.items()}
    U = collections.OrderedDict()
    for i, (stem, key, name, addr, size, msha, xsha) in enumerate(L.UNITS):
        u = collections.OrderedDict(index=[450 + 2 * i, 451 + 2 * i])
        p = os.path.join(rdir, 'out', '%s%s__%s.o' % (PREFIX, key, stem))
        d = open(p, 'rb').read()
        u['object'] = [p, shab(d)]
        kind, prun, pk = PROBE[stem]
        plog = pr[kind][0]
        u['probe'] = dict(kind=kind, run=prun, object=list(pobj[stem]), run_ok=pr[kind][2])
        u['probe_file_equal'] = u['object'][1] == pobj[stem][1] and sha(pobj[stem][0]) == pobj[stem][1]
        u['logs_equal_probe'] = (pr[kind][2] and VA.log(logd, 450 + 2 * i) == VA.log(plog, pk) and VA.log(logd, 451 + 2 * i) == VA.log(plog, pk + 1)
                                 and VA.log(logd, 450 + 2 * i)[0] == b'' and VA.log(logd, 451 + 2 * i)[0] == b'')
        u['dep_lists_source'] = L.SRC(stem) in VA.log(logd, 450 + 2 * i)[1].decode('latin1').replace('\\', ' ').split() or \
            ('src/' + L.SRC(stem)) in VA.log(logd, 450 + 2 * i)[1].decode('latin1').replace('\\', ' ').split()
        ob = macho_obj.parse(d)
        u['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
        syms = obj_symbols(ob)
        u['symbols'] = sorted(syms)
        run_ok = S['run_ok'] and u['dep_lists_source']
        if stem != 'strncat':
            g_ = L.gates(ob, syms, name, size)
            pl = O.mod.placements_from_image(O.img, p)
            pin = {'__TEXT,__text': addr}
            c = O.mod.compare(O.img, p, dict(pin), None, set(pin))
            u['gates'] = g_
            u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
            u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
            u['functions'] = [dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                                   bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for x in c['functions']]
            u.update(L.judge(run_ok, True, g_, u['l1'], u['placements'], u['functions'], addr, size, S['global_ok'] and pl == pin))
        else:
            g_ = SC.gates(ob, syms)
            d932 = open(SC.OBJ932[0], 'rb').read()
            tw, tw932 = A.text_words(ob, d), A.text_words(macho_obj.parse(d932), d932)
            u['gates'] = g_
            u['text_equal_932k'] = tw is not None and tw == tw932 and sha(SC.OBJ932[0]) == SC.OBJ932[1]
            pl = O.mod.placements_from_image(O.img, p)
            u['placement_from_name'] = {k: hex(v) for k, v in pl.items()}
            c = O.mod.compare(O.img, p, {'__TEXT,__text': SC.TEXT_ADDR, '__DATA,__data': SC.DATA_ADDR}, None, {'__TEXT,__text'})
            u['l1'] = SC.l1_summary(c)
            u.update(SC.judge('ok' if run_ok else 'bad', S['global_ok'], g_, u['l1'], u['text_equal_932k'], u['placement_from_name']))
        U[stem] = u
    S['libc'] = U
    S['libc_ok'] = (all(u['supported'] and u['probe_file_equal'] and u['logs_equal_probe'] for u in U.values()) and all(S['probe_runs_ok'].values())
                    and [len(U)] == [6])
    S['m4_ledger'] = dict(units=collections.OrderedDict((s, 'OBJECT_MATCH' if U[s]['supported'] and U[s]['probe_file_equal'] else 'not accepted') for s in U),
                          note='the first SPARC M4 unit (D238): the six libc string functions; strncat with its __data (the Sun SCCS array)')
    S['m4_ledger']['counts'] = dict(collections.Counter(S['m4_ledger']['units'].values()))
    # the 221 tally and the M5 residue (the 226 objects are file-identical to m3p930-cc, whose record carries them)
    v930 = json.load(open(ADOPT930[0]))['summary']
    S['tally221'] = dict(after=v930['tally221']['after'], basis='the 226 objects of this run = the m3p930-cc objects (file-identical), whose record carries the tally')
    S['residue'] = v930['residue']
    S['tally221_ok'] = (v930['tally221']['after'] == dict(OBJECT_MATCH=189, CODE_BSS_INFERRED=28, L1_RESOLVED_MATCH=2, remaining=2, total=221)
                        and v930['expected'] is True and v930['residue']['counts'] == {'OBJECT_MATCH': 3, 'CODE+BSS_INFERRED': 2} and S['cohort_ok'])
    # documents (time-independent: own rows only)
    prov = [l for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    pr_rows = {s: [l for l in prov if l.split('\t')[0] == OVL(s)] for s in OVL_STEMS}
    S['provenance_ok'] = all(len(r) == 1 and shab(r[0].encode('utf-8')) == PROV_ROW_SHA[s] and len(r[0].split('\t')) == 7
                             and r[0].split('\t')[5].endswith('file SHA-256 ' + OVL_SHA[s]) and DIFF(s) in r[0].split('\t')[5] and REC in r[0].split('\t')[6]
                             for s, r in pr_rows.items())
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    S['modifications_rows'] = {s: sum(1 for l in md if '`v183.34/sparc/%s`' % L.SRC(s) in l) for s in OVL_STEMS}
    S['modifications_ok'] = all(S['modifications_rows'][s] == 1 and any(shab(l.encode('utf-8')) == MOD_ROW_SHA[s] for l in md) for s in OVL_STEMS)
    S['readme_ok'] = readme_ok(open(README, encoding='utf-8').read().split('\n'), open('scratch/p935/README.md.before935', encoding='utf-8').read().split('\n'))
    dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
    S['decision_ok'] = decision_ok(dl)
    S['diff_lines'] = {}
    dok = []
    for s in OVL_STEMS:
        dd = open(DIFF(s), encoding='latin1').read()
        S['diff_lines'][s] = [sum(1 for x in dd.split('\n') if x.startswith('+') and not x.startswith('+++')), sum(1 for x in dd.split('\n') if x.startswith('-') and not x.startswith('---'))]
        dok.append(dd == ''.join(difflib.unified_diff(mains[s].decode('latin1').splitlines(True), ovl[s].decode('latin1').splitlines(True), '07_kernel/' + L.SRC(s), OVL(s)))
                   and S['diff_lines'][s] == DIFF_LINES[s])
    S['diff_ok'] = all(dok)
    S['expected'] = accept(S, U)
    here = os.path.dirname(os.path.abspath(__file__))
    files = ([STAGE + '.manifest.json', STAGE_930 + '.manifest.json', STAGE_809 + '.manifest.json', GATES, GATES930, BASE_CMD,
              os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest'),
              os.path.join(bdir, 'output.manifest'), ADOPT930[0], REC932[0], REC933[0], REC934[0], FP934_POST[0], 'scratch/p935/README.md.before935']
             + list(FP935) + [OVL(s) for s in OVL_STEMS] + [DIFF(s) for s in OVL_STEMS] + ['07_kernel/' + L.SRC(u[0]) for u in L.UNITS]
             + [pobj[u[0]][0] for u in L.UNITS] + [os.path.join(SS.LIBC[s][2], L.SRC(s)) for s in OVL_STEMS])
    json.dump(dict(plan=935, decision=['D239', 'D240', 'D242'], run=RUN, stage=STAGE, overlay={OVL(s): OVL_SHA[s] for s in OVL_STEMS},
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), base_run=BASE_RUN, inputs={x: sha(x) for x in files},
                   documents=dict(provenance_rows=PROV_ROW_SHA, modifications_rows=MOD_ROW_SHA, readme_sentence=README_SENT_SHA),
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_libcadopt.py', 'stage_sparc.py', 'm4_sparc_libc.py', 'm4_sparc_libc2.py',
                                                                     'm4_sparc_sccs.py', 'm5_sparc_vuadopt.py', 'm5_sparc_vmimpact.py', 'm5_sparc_vmunix.py',
                                                                     'm3_sparc_wide.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py',
                                                                     'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); the 226 objects are the m3p930-cc cohort; the 221 tally and the M5 residue are '
                          'carried from the plan 930 record because its objects are file-identical; the libc lines are authored from the original bytes '
                          '(D024); byte agreement does not fix the original spelling; strncat\'s __data placement is given at the string\'s address (plan '
                          '934); the Sun SCCS string in source is the user\'s licence decision (D242); the document checks read only the rows of this plan',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: S[k] for k in ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'cohort', 'libc_ok', 'm4_ledger', 'probe_runs_ok', 'tally221_ok',
                                        'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok', 'diff_ok', 'expected')}, indent=1))
    print(json.dumps({s: {k: u[k] for k in ('status', 'supported', 'probe_file_equal', 'logs_equal_probe', 'sections')} for s, u in U.items()}, indent=1))


def main():
    a = sys.argv[1:]
    if a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
