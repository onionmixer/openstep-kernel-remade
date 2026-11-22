#!/usr/bin/env python3
"""m5_sparc_vuadopt.py -- plan 928 (D235): the plan 927 p01 form of vm/vm_unix.c as the SPARC overlay
07_kernel/v183.34/sparc/src/vm/vm_unix.c (stage_sparc.py --plan 928).  Run m3p928-cc recompiles from m3p928-stage the 224
objects of the plan 925 run m3p925-cc (output prefix V925__ -> V928__ only) and then vm_unix (the plan 927 p01 -M and compile
lines, output prefix P927p01__ -> V928__ only).  The 224 objects must be file-identical to m3p925-cc and the shared commands
0-445 must have its status and logs; vm_unix must be supported by the plan 927 judgement and file-identical to the p01 object.
SPARC only, compile only; the plan 926 and 927 tools are used, not changed.
  python3 10_tools/reconstruction/m5_sparc_vuadopt.py cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections, difflib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m5_sparc_procdup as Q
import m5_sparc_vmimpact as VI
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p928-cc', '08_build/runs/tools/m3p928-stage'
PREFIX = 'V928__'
BASE_RUN, BASE_PREFIX = 'm3p925-cc', 'V925__'
BASE_CMD = '08_build/runs/tools/m3p925-cc.cmd'
BASE_N = (446, 224)                                          # RUN and EXPECT lines of m3p925-cc
STAGE_925 = '08_build/runs/tools/m3p925-stage'
STAGE_925_SHA = '10d7eee0d84c825520af796aea8de21d27814f4487839ef9c193e120660f5053'
STAGE_809 = '08_build/runs/tools/m3p809-stage'
STAGE_809_SHA = '59becee0e91acec5563ca4ddb682f30b220e38db2b52fb3a193c1e906814cdaa'
GATES = '08_build/artifacts/m3p928/gates/gates.json'
GATES925 = '08_build/artifacts/m3p925/gates/gates.json'
FP928 = ('08_build/artifacts/m3p928/tools-pre.txt', '08_build/artifacts/m3p928/tools-post.txt')
FP927_POST = ('08_build/artifacts/m5p927/tools-post.txt', '999e65712e5d2fc67aa63da8e766b14f14df8637ee404e6e42ae4bf46995d8e7')
OVL_FILE = '07_kernel/v183.34/sparc/' + V.SRC
OVL_SHA = '405daeae7ffc5c44f371543b846026dce02afc5ba94512d0ca3999da6f1c7301'
DIFF = '06_reconstruction/evidence/sparc-vm_unix.diff'
PROBE_REC = ('09_validation/reconstruction/m5-sparc-procdup-927-20261120.json', '7eb704fda6ffda6ecae2389f0c08f98b18c769858b82a889d34a933ddce5f438')
KXXX_ADOPT = ('09_validation/reconstruction/m5-sparc-kxxx-adopt-20261117.json', '8976bf8d8bf649c238656780bfbc0a0fd70022da53558b4c5f614c90e39735d8')
P01_OBJ = ('08_build/runs/m5p927-sparc-p01/out/' + Q.OUT, '351385852398ec791879927005b714084c629c87e8c80b732628f173d91a4382')
P01_RUN = '08_build/runs/m5p927-sparc-p01'
KEY = 'L2_160__vm_unix.o'                                    # an M5 residue unit (plan 919), not one of the 221
RESIDUE_KEYS = ('L2_138__kern_xxx.o', 'L2_324__kalloc.o', 'L2_338__ns_timer.o')   # the residue units among the 224
TOOLS_REF = '08_build/runs/m3p832-cc/tools.actual'
REC = '09_validation/reconstruction/m5-sparc-vmunix-adopt-20261120.json'
README = '07_kernel/v183.34/README.md'
PROV_ROW = [OVL_FILE, 'nextmach',
            'https://github.com/johnsonjh/NeXTMach.git f6bdb9c3268f0eadc545d41bcc0564453b17001e, through ' + V.MAIN + ' (SHA-256 ' + V.MAIN_SHA
            + '); D013, D024, D235',
            'mk-108.1/vm/vm_unix.c',
            "notices in the file (D013; license judgement is the user's); authored lines (D024); the SPARC arm (plan 928) is authored from the "
            'original bytes (D024), no reference text',
            '2026-11-20 plan 928 (D235): SPARC overlay = 07 main file with 3 lines added (2 marked plan 928 (SPARC)): after line 318 (the last '
            'declaration of procdup) an #if sparc arm calling flush_user_windows_to_stack(); -- the SPARC original _procdup calls '
            '_flush_user_windows_to_stack first (0xf008a084, right after save); no reference text has this call (authored from the bytes, D024); '
            'plan 927 p01: L1 OBJECT_MATCH with no reasons, all 24 functions MATCH, __text 2368 B at 0xf0089dc8 and __data 142 B at 0xf0111df8 '
            'equal to the original; x86 and m68k use the 07 main file; vm_unix is an M5 residue unit, not one of the 221; not proof of the '
            'original source spelling (declaration, #if sparc form); diff ' + DIFF + '; file SHA-256 ' + OVL_SHA,
            '09_validation/reconstruction/m5-sparc-vmunix-926-20261118.json; 09_validation/reconstruction/m5-sparc-procdup-927-20261120.json; ' + REC]
MOD_ROW = ('| 2026-11-20 | `v183.34/sparc/src/vm/vm_unix.c` | 07 main `src/vm/vm_unix.c` (nextmach `f6bdb9c3268f0eadc545d41bcc0564453b17001e` '
           '`mk-108.1/vm/vm_unix.c`) | plan 928 (D235): new SPARC overlay, 3 lines (2 marked plan 928 (SPARC)), notices kept: after the last '
           'declaration of `procdup` (line 318) an `#if sparc` arm calling `flush_user_windows_to_stack()`, as the SPARC original `_procdup` '
           'does first (0xf008a084); authored from the bytes (D024), no reference text (plan 927 p01) | `' + DIFF + '` |')
README_SENT = (' `sparc/src/vm/vm_unix.c` 는 07 본 파일(NeXTMach 바탕, 고지 그대로)의 `procdup` 마지막 선언(318 행) 뒤에 `#if sparc` 팔로 '
               '`flush_user_windows_to_stack();` 를 둔 것입니다(SPARC 원본 `_procdup` 이 맨 먼저 부름, 0xf008a084; 참조 글 없이 원본 바이트에서 '
               '작성, D024; 표지 `plan 928 (SPARC)` 2 줄, D235; 계획 927 `p01`). x86·m68k 는 07 본 파일을 씁니다. 차이 `' + DIFF + '`, `--plan 928` 부터 스테이징됩니다.')
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'tally221_ok', 'provenance_ok', 'modifications_ok', 'readme_ok',
               'decision_ok', 'diff_ok')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m5_sparc_vuadopt.py) ----
def rename(lines, old, n_out, n_exp):
    """lines with the output prefix old -> PREFIX only: every RUN -o and EXPECT name renamed, nothing else (word by word)."""
    out, n_o, n_e = VI.rename_cmd(lines, PREFIX, old)
    assert (n_o, n_e) == (n_out, n_exp), (n_o, n_e)
    for a, b in zip(lines, out):
        wa, wb = a.split(), b.split()
        assert len(wa) == len(wb) and [i for i, (x, y) in enumerate(zip(wa, wb)) if x != y] == \
            ([wa.index('-o') + 1] if wa[0] == 'RUN' and '-o' in wa else [1] if wa[0] == 'EXPECT' else []), a[:80]
    return out


def adopt_lines(base_text, p01_runs, p01_exps):
    """the m3p928-cc RUN and EXPECT lines: the m3p925-cc lines (V925__ -> V928__) then the p01 -M and compile lines
    (P927p01__ -> V928__); EXPECT in the same order, vm_unix last."""
    L = base_text.split('\n')
    assert all(l.startswith(('RUN ', 'EXPECT ', '# ')) or l == '' for l in L) and L[0].startswith('# ') and sum(1 for l in L if l.startswith('#')) == 1
    br, be = [l for l in L if l.startswith('RUN ')], [l for l in L if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N and all(e.split()[1].startswith(BASE_PREFIX) for e in be)
    assert len(p01_runs) == 2 and ' -M ' in p01_runs[0] and ' -c ' in p01_runs[1] and p01_exps == ['EXPECT ' + Q.OUT]
    runs = rename(br, BASE_PREFIX, sum(1 for l in br if '-o' in l.split()), 0) + rename(p01_runs, 'P927p01__', 1, 0)
    exps = rename(be, BASE_PREFIX, 0, len(be)) + rename(p01_exps, 'P927p01__', 0, 1)
    assert len(runs) == 448 and len(exps) == 225 and exps[-1] == 'EXPECT ' + PREFIX + KEY and len(set(exps)) == 225
    assert runs[446] == p01_runs[0] and sum(1 for l in runs if ' -c ' in l) == 225 and sum(1 for l in runs if ' -M ' in l) == 223
    return runs, exps


def status_ok(status, n):
    """n status lines, indices %02d 0..n-1 in order, every exit 0."""
    return V.status_ok(status, n) and all(s[1] == '0' for s in status)


def residue(vm_class):
    units = collections.OrderedDict([('kern_xxx', 'OBJECT_MATCH'), ('mach_process', 'not compiled'), ('kalloc', 'CODE+BSS_INFERRED'),
                                     ('ns_timer', 'CODE+BSS_INFERRED'), ('vm_unix', vm_class)])
    return dict(units=units, counts=dict(collections.Counter(units.values())), total=5)


def gates_ok(g928, g925):
    """the gate names = the plan 925 names + sparc925, every one ok."""
    return set(g928) == set(g925) | {'sparc925'} and 'sparc925' not in g925 and all(v['ok'] for v in g928.values())


def readme_ok(lines):
    """61 split lines (60 newlines); the plan 928 sentence once, at the end of line 46 when written (time-independent: later sentences may follow)."""
    return len(lines) == 61 and lines[45].count(README_SENT) == 1 and sum(l.count('sparc/src/vm/vm_unix.c') for l in lines) == 1


def accept(S, R):
    """every gate true, vm_unix supported and file-identical to the plan 927 p01 object (equal judgement alone is not enough)."""
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS) and R.get('supported') is True and R.get('p01_sha_ok') is True and R.get('p01_file_equal') is True)


# ---- file parts ----
def p01_lines():
    """the plan 927 p01 lines (Q.commands) = its frozen command file."""
    r, e = Q.commands()
    frozen = open(os.path.join('08_build/runs/tools', Q.RID + '.cmd')).read().split('\n')
    assert [l for l in frozen if l.startswith('RUN ')] == r and [l for l in frozen if l.startswith('EXPECT ')] == e
    return r, e


def lines_now():
    r, e = p01_lines()
    return adopt_lines(open(BASE_CMD).read(), r, e)


def cmd_cmd():
    runs, exps = lines_now()
    p = os.path.join('08_build/runs/tools', RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 928 (D235): the plan 925 m3p925-cc lines (224 objects; V925__ -> V928__ only) and the plan 927 p01 vm_unix -M and '
                'compile lines (P927p01__ -> V928__ only), from m3p928-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def read_manifest(rdir):
    man = {}
    for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
        if l.strip():
            h, sz, rel = l.split(' ')
            assert rel not in man, ('duplicate manifest entries', rel)
            man[rel] = (h, int(sz))
    return man


def output_manifest_ok(rdir, names):
    man = read_manifest(rdir)
    outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
    return (all('stage/' + n in man for n in names) and sorted(x[len('stage/'):] for x in man) == [x for x in outset if x != 'run.json']
            and all((sha(os.path.join(rdir, 'out', x[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', x[len('stage/'):]))) == man[x] for x in man))


def log(logd, k):
    return open(os.path.join(logd, '%02d.err' % k), 'rb').read(), open(os.path.join(logd, '%02d.out' % k), 'rb').read()


def cmd_compare(out):
    import macho_obj
    import stage_sparc as SS
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    main = open(V.MAIN, 'rb').read()
    S['main_sha_ok'] = shab(main) == V.MAIN_SHA and main.count(b'\n') == V.MAIN_LINES
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    ovl = open(OVL_FILE, 'rb').read()
    S['overlay_ok'] = (shab(ovl) == OVL_SHA and ovl == SS.vu_build(main.decode('latin1'), 928).encode('latin1') and SS.vu_restore(ovl, main) == main
                       and SS.vu_number_back(ovl) == open(os.path.join(Q.STAGE, V.SRC), 'rb').read())
    fp = [open(x).read() for x in FP928]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP927_POST[0]).read() and sha(FP927_POST[0]) == FP927_POST[1]
    S['records_ok'] = all(sha(p) == h for p, h in (PROBE_REC, KXXX_ADOPT, P01_OBJ))
    S['global_ok'] = all(S[k] for k in ('main_sha_ok', 'image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok'))
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_925 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(plan=m['plan'], base=m['base'], base_manifest_sha256=m['base_manifest_sha256'], overlays=m['overlays'], test_stage=m['test_stage'],
                      test_stage_manifest_sha256=m['test_stage_manifest_sha256'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      replaced_count=m['replaced'].count(V.SRC), precheck=[x['check'] for x in m['precheck']],
                      precheck_ok=len(m['precheck']) == 3 and all(x['ok'] for x in m['precheck']), entry=f.get(V.SRC),
                      differ_from_925=sorted(k for k in f if k in b and f[k][2] != b[k][2]), same_paths=set(f) == set(b),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 928 and m['base'] == STAGE_809 and m['base_manifest_sha256'] == STAGE_809_SHA == sha(STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_925
                     and m['test_stage_manifest_sha256'] == STAGE_925_SHA == sha(STAGE_925 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (61, 9) and S['stage']['replaced_count'] == 1 and S['stage']['precheck_ok']
                     and f[V.SRC] == [V.SRC, OVL_FILE, OVL_SHA] and S['stage']['same_paths'] and S['stage']['differ_from_925'] == [V.SRC]
                     and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    S['gates_plan'] = g['plan']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = g['plan'] == 928 and gates_ok(g['gates'], json.load(open(GATES925))['gates'])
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
    chk['status'] = status_ok(status, len(runs))
    names = [e.split()[1] for e in exps]
    chk['output_manifest'] = pub and output_manifest_ok(rdir, names)
    S['run_checks'] = chk
    S['run_ok'] = all(chk.values())
    # the 224 objects and the shared commands against m3p925-cc
    bdir = os.path.join('08_build/runs', BASE_RUN)
    bnames = [l.split()[1] for l in open(BASE_CMD).read().split('\n') if l.startswith('EXPECT ')]
    keys = [n[len(PREFIX):] for n in names[:-1]]
    S['cohort_keys_ok'] = keys == [n[len(BASE_PREFIX):] for n in bnames] and len(keys) == 224 and KEY not in keys and names[-1] == PREFIX + KEY
    rows = [dict(key=k, object_sha256=sha(os.path.join(rdir, 'out', PREFIX + k)), base_equal=sha(os.path.join(rdir, 'out', PREFIX + k)) == sha(os.path.join(bdir, 'out', bn)))
            for k, bn in zip(keys, bnames)]
    n = BASE_N[0]
    bst = [l.split() for l in open(os.path.join(bdir, 'out', '_log', 'status')).read().splitlines()]
    S['cohort'] = dict(objects=len(rows), file_identical=sum(r['base_equal'] for r in rows), not_identical=sorted(r['key'] for r in rows if not r['base_equal']),
                       logs_differ=[k for k in range(n) if log(os.path.join(bdir, 'out', '_log'), k) != log(logd, k)],
                       shared_status_equal=len(bst) == n and status[:n] == bst)
    S['cohort_ok'] = (S['cohort_keys_ok'] and S['run_ok'] and S['cohort']['objects'] == 224 and not S['cohort']['not_identical']
                      and not S['cohort']['logs_differ'] and S['cohort']['shared_status_equal'])
    # vm_unix
    R = collections.OrderedDict(index=[446, 447])
    p = os.path.join(rdir, 'out', PREFIX + KEY)
    R['object'] = [p, sha(p)]
    q_logd = os.path.join(P01_RUN, 'out', '_log')
    R['dep_out_equal_p01'] = log(logd, 446)[1] == log(q_logd, 0)[1] and log(logd, 446)[0] == b'' == log(q_logd, 0)[0]
    R['dep_lists_source'] = 'src/src/vm/vm_unix.c' in log(logd, 446)[1].decode('latin1').replace('\\', ' ').split()
    R['stderr_equal_p01'] = log(logd, 447)[0] == log(q_logd, 1)[0] and log(logd, 447)[1] == log(q_logd, 1)[1]
    R['stderr'] = log(logd, 447)[0].decode('latin1')
    nd = open(p, 'rb').read()
    ob = macho_obj.parse(nd)
    R['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    R['section_kind'] = V.section_kind(R['sections'])
    X = obj_symbols(macho_obj.parse(open(V.X86_OBJ[0], 'rb').read()))
    M = obj_symbols(macho_obj.parse(open(V.M68K_OBJ[0], 'rb').read()))
    R['symbols'] = Q.symbol_gate(X, M, obj_symbols(ob))
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    R['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    R['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    sname = {s['index']: '%s,%s' % (s['segname'], s['sectname']) for s in ob['sections']}
    R['functions'] = [dict(names=x['names'], section=x['section'], range=x['object_range'], verdict=x['verdict'], bytes=x['byte_differences'],
                           refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified']), data_sections=V.section_names(x['data_sections'], sname))
                      for x in c['functions']]
    run_ok = S['run_ok'] and R['dep_out_equal_p01'] and R['dep_lists_source'] and R['stderr_equal_p01']
    j = V.judge(run_ok, True, R['symbols']['ok'], R['section_kind'], R['l1'], R['placements'], R['functions'], S['global_ok'])
    R.update(Q.verdict(j, Q.data_gate(R['sections'], R['placements'])))
    R['p01_sha_ok'] = sha(P01_OBJ[0]) == P01_OBJ[1]
    R['p01_file_equal'] = R['object'][1] == P01_OBJ[1]
    S['vm_unix'] = R
    S['classification'] = 'OBJECT_MATCH' if R['supported'] and R['p01_file_equal'] else 'not accepted'
    # the 221 tally (its objects are file-identical to m3p925-cc, whose record carries it) and the residue ledger
    k5 = json.load(open(KXXX_ADOPT[0]))['summary']
    t221 = k5['tally221']['after']
    S['tally221'] = dict(before=t221, after=t221, changed={}, basis='the 224 objects of this run = the m3p925-cc objects (file-identical), whose record carries the tally')
    S['tally221_ok'] = (t221 == dict(OBJECT_MATCH=189, CODE_BSS_INFERRED=28, L1_RESOLVED_MATCH=2, remaining=2, total=221) and k5['expected'] is True
                        and S['cohort_ok'] and len([k for k in keys if k not in RESIDUE_KEYS]) == 221 and all(k in keys for k in RESIDUE_KEYS))
    S['residue'] = residue(S['classification'])
    # documents (time-independent: own rows only; later appends keep these true)
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    pr = [r for r in prov if r[0] == OVL_FILE]
    S['provenance_ok'] = pr == [PROV_ROW]
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    S['modifications_rows'] = sum(1 for l in md if '`v183.34/sparc/src/vm/vm_unix.c`' in l)
    S['modifications_ok'] = S['modifications_rows'] == 1 and MOD_ROW in md
    S['readme_ok'] = readme_ok(open(README, encoding='utf-8').read().split('\n'))
    dec = [l for l in open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n') if l.startswith('| D235 |')]
    S['decision_ok'] = len(dec) == 1 and dec[0].startswith('| D235 | 사용자 확정 |') and OVL_FILE in dec[0] and 'p01, SPARC 덮어쓰기 (Recommended)' in dec[0]
    dd = open(DIFF, encoding='latin1').read()
    S['diff_ok'] = dd == ''.join(difflib.unified_diff(main.decode('latin1').splitlines(True), ovl.decode('latin1').splitlines(True), V.MAIN, OVL_FILE))
    S['diff_lines'] = [sum(1 for x in dd.split('\n') if x.startswith('+') and not x.startswith('+++')), sum(1 for x in dd.split('\n') if x.startswith('-') and not x.startswith('---'))]
    S['diff_ok'] = S['diff_ok'] and S['diff_lines'] == [3, 0]
    S['expected'] = accept(S, R)
    here = os.path.dirname(os.path.abspath(__file__))
    files = [STAGE + '.manifest.json', STAGE_925 + '.manifest.json', STAGE_809 + '.manifest.json', GATES, GATES925, BASE_CMD,
             os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest'),
             os.path.join(bdir, 'output.manifest'), os.path.join('08_build/runs/tools', Q.RID + '.cmd'), os.path.join(P01_RUN, 'output.manifest'),
             OVL_FILE, DIFF, V.MAIN, os.path.join(Q.STAGE, V.SRC), V.X86_OBJ[0], V.M68K_OBJ[0], PROBE_REC[0], KXXX_ADOPT[0], P01_OBJ[0], FP927_POST[0]] + list(FP928)
    json.dump(dict(plan=928, decision='D235', run=RUN, stage=STAGE, overlay={OVL_FILE: OVL_SHA}, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   base_run=BASE_RUN, inputs={x: sha(x) for x in files},
                   documents=dict(provenance_row=shab('\t'.join(PROV_ROW).encode('utf-8')), modifications_row=shab(MOD_ROW.encode('utf-8')),
                                  readme_sentence=shab(README_SENT.encode('utf-8')), decision_row=shab(dec[0].encode('utf-8')) if dec else None),
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m5_sparc_vuadopt.py', 'stage_sparc.py', 'm5_sparc_procdup.py', 'm5_sparc_vmunix.py',
                                                                     'm5_sparc_vmimpact.py', 'm3_sparc_wide.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py',
                                                                     'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); the 224 objects are the m3p925-cc cohort (221 + kalloc + ns_timer + kern_xxx); '
                          'the 221 tally is carried from the plan 925 record because its objects are file-identical; vm_unix is an M5 residue unit '
                          '(plan 919), not one of the 221; the call line is authored from the original bytes (D024); byte agreement does not fix the '
                          'original spelling; the document checks read only the rows of this plan (other rows may be appended later)',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: S[k] for k in ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'cohort', 'classification', 'tally221_ok', 'residue',
                                        'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok', 'diff_ok', 'expected')}, indent=1))
    print(json.dumps({k: R[k] for k in ('status', 'supported', 'dep_out_equal_p01', 'stderr_equal_p01', 'l1', 'placements', 'sections', 'data_gate',
                                        'p01_file_equal')}, indent=1))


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
