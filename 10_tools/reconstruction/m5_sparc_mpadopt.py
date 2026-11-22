#!/usr/bin/env python3
"""m5_sparc_mpadopt.py -- plan 930 (D236): the plan 929 q01 form of bsd/kern/mach_process.c as the SPARC overlay
07_kernel/v183.34/sparc/src/bsd/kern/mach_process.c (stage_sparc.py --plan 930).  Run m3p930-cc recompiles from m3p930-stage the 225
objects of the plan 928 run m3p928-cc (output prefix V928__ -> V930__ only) and then mach_process (the plan 929 q01 -M and compile lines,
output prefix P929q01__ -> V930__ only).  The 225 objects must be file-identical to m3p928-cc and the shared commands 0-447 must have its
status and logs; mach_process must be supported by the plan 929 judgement and file-identical to the q01 object.
SPARC only, compile only; the plan 926, 928 and 929 tools are used, not changed.
  python3 10_tools/reconstruction/m5_sparc_mpadopt.py cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections, difflib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vmunix as V
import m5_sparc_ptrace as T
import m5_sparc_vuadopt as VA
import m5_sparc_vmimpact as VI
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p930-cc', '08_build/runs/tools/m3p930-stage'
PREFIX = 'V930__'
BASE_RUN, BASE_PREFIX = 'm3p928-cc', 'V928__'
BASE_CMD = '08_build/runs/tools/m3p928-cc.cmd'
BASE_N = (448, 225)                                          # RUN and EXPECT lines of m3p928-cc
STAGE_928 = '08_build/runs/tools/m3p928-stage'
STAGE_928_SHA = 'e5c6bbb898b8f8f70dd4c34e01048eefa6746fd1e5bbfbcf1b958dbe205e29a3'
STAGE_809 = '08_build/runs/tools/m3p809-stage'
STAGE_809_SHA = '59becee0e91acec5563ca4ddb682f30b220e38db2b52fb3a193c1e906814cdaa'
GATES = '08_build/artifacts/m3p930/gates/gates.json'
GATES928 = '08_build/artifacts/m3p928/gates/gates.json'
FP930 = ('08_build/artifacts/m3p930/tools-pre.txt', '08_build/artifacts/m3p930/tools-post.txt')
FP929_POST = ('08_build/artifacts/m5p929/tools-post.txt', '999e65712e5d2fc67aa63da8e766b14f14df8637ee404e6e42ae4bf46995d8e7')
OVL_FILE = '07_kernel/v183.34/sparc/' + T.SRC
OVL_SHA = '124683f29200fd2fd14a27576b84acef0294b30a129e30822fd525ea1a3fe908'
DIFF = '06_reconstruction/evidence/sparc-mach_process.diff'
PROBE_REC = ('09_validation/reconstruction/m5-sparc-ptrace-929-20261120.json', '2720e543effc6ab1f2ca1ced302876e83a5674ce256f05e6d0bca9b718758546')
VU_ADOPT = ('09_validation/reconstruction/m5-sparc-vmunix-adopt-20261120.json', '0a7db6d95b1707d5591601cac00548bb3ec91ca913a45b7fc86ccc9bfbc37867')
Q01_RUN = '08_build/runs/m5p929-sparc-q01'
Q01_OBJ = (Q01_RUN + '/out/' + T.OUT % 'q01', None)          # SHA pinned below from the plan 929 record
Q01_CMD = '08_build/runs/tools/m5p929-sparc-q01.cmd'
KEY = 'L2_140__mach_process.o'                               # an M5 residue unit (plan 919), not one of the 221
RESIDUE_KEYS = ('L2_138__kern_xxx.o', 'L2_324__kalloc.o', 'L2_338__ns_timer.o', 'L2_160__vm_unix.o')   # the residue units among the 225
TOOLS_REF = '08_build/runs/m3p832-cc/tools.actual'
REC = '09_validation/reconstruction/m5-sparc-ptrace-adopt-20261121.json'
README = '07_kernel/v183.34/README.md'
PROV_ROW = [OVL_FILE, 'nextmach',
            'https://github.com/johnsonjh/NeXTMach.git f6bdb9c3268f0eadc545d41bcc0564453b17001e, through ' + T.MAIN + ' (SHA-256 ' + T.MAIN_SHA
            + '); D013, D024, D236',
            'mk-108.1/bsd/mach_process.c',
            "notices in the file (D013; license judgement is the user's); authored lines (D024); the SPARC arms (plan 930) are authored from the "
            'original bytes (D024), no reference text',
            '2026-11-21 plan 930 (D236): SPARC overlay = 07 main file with 6 lines added (all marked plan 930 (SPARC)): two empty #if sparc arms '
            'whose #else side holds 07 lines 169-170 (the PC write) and 188-189 (the PSL_T write) -- the SPARC original _ptrace '
            '(0xf0013acc-0xf0013d2c) never loads uap->addr and has no PT_STEP test or saved-register write, and the SPARC SDK psl.h has no PSL_T; '
            'no reference text has this form (authored from the bytes, D024); plan 929 q01: L1 OBJECT_MATCH with no reasons, _ptrace 608 B at '
            '0xf0013acc equal to the original (q02, also without the locr0 assignment, 612 B, not supported); x86 uses the 07 main file and m68k '
            'its plan 444 overlay; mach_process is an M5 residue unit, not one of the 221; not proof of the original source spelling (arm form, '
            'comments); diff ' + DIFF + '; file SHA-256 ' + OVL_SHA,
            '09_validation/reconstruction/m5-sparc-ptrace-929-20261120.json; ' + REC]
MOD_ROW = ('| 2026-11-21 | `v183.34/sparc/src/bsd/kern/mach_process.c` | 07 main `src/bsd/kern/mach_process.c` (nextmach '
           '`f6bdb9c3268f0eadc545d41bcc0564453b17001e` `mk-108.1/bsd/mach_process.c`) | plan 930 (D236): new SPARC overlay, 6 lines (all marked '
           'plan 930 (SPARC)), notices kept: the PC write (lines 169-170) and the `PSL_T` write (lines 188-189) on the `#else` side of empty '
           '`#if sparc` arms, as the SPARC original `_ptrace` never loads `uap->addr` and has no PT_STEP test (0xf0013acc-0xf0013d2c); authored '
           'from the bytes (D024), no reference text (plan 929 q01) | `' + DIFF + '` |')
README_SENT = (' `sparc/src/bsd/kern/mach_process.c` 는 07 본 파일(NeXTMach 바탕, 고지 그대로)의 PT_STEP/PT_CONTINUE 갈래에서 PC 쓰기(169–170 행)와 '
               '`PSL_T` 쓰기(188–189 행)를 빈 `#if sparc` 팔의 `#else` 쪽에 둔 것입니다(SPARC 원본 `_ptrace` 는 `uap->addr` 를 읽지 않고 PT_STEP '
               '재검사가 없음, 0xf0013acc–0xf0013d2c; SPARC SDK `psl.h` 에 `PSL_T` 없음; 참조 글 없이 원본 바이트에서 작성, D024; 표지 '
               '`plan 930 (SPARC)` 6 줄, D236; 계획 929 `q01`). x86 은 07 본 파일, m68k 는 계획 444 의 m68k 덮어쓰기를 씁니다. 차이 `' + DIFF
               + '`, `--plan 930` 부터 스테이징됩니다.')
DEC_CHOICE = 'q01, SPARC 덮어쓰기 (Recommended)'
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'tally221_ok', 'provenance_ok', 'modifications_ok', 'readme_ok',
               'decision_ok', 'diff_ok')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m5_sparc_mpadopt.py) ----
def rename(lines, old, n_out, n_exp):
    """lines with the output prefix old -> PREFIX only: every RUN -o and EXPECT name renamed, nothing else (word by word)."""
    out, n_o, n_e = VI.rename_cmd(lines, PREFIX, old)
    assert (n_o, n_e) == (n_out, n_exp), (n_o, n_e)
    for a, b in zip(lines, out):
        wa, wb = a.split(), b.split()
        assert len(wa) == len(wb) and [i for i, (x, y) in enumerate(zip(wa, wb)) if x != y] == \
            ([wa.index('-o') + 1] if wa[0] == 'RUN' and '-o' in wa else [1] if wa[0] == 'EXPECT' else []), a[:80]
    return out


def adopt_lines(base_text, q_runs, q_exps):
    """the m3p930-cc RUN and EXPECT lines: the m3p928-cc lines (V928__ -> V930__) then the q01 -M and compile lines
    (P929q01__ -> V930__); EXPECT in the same order, mach_process last."""
    L = base_text.split('\n')
    assert all(l.startswith(('RUN ', 'EXPECT ', '# ')) or l == '' for l in L) and L[0].startswith('# ') and sum(1 for l in L if l.startswith('#')) == 1
    br, be = [l for l in L if l.startswith('RUN ')], [l for l in L if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N and all(e.split()[1].startswith(BASE_PREFIX) for e in be)
    assert len(q_runs) == 2 and ' -M ' in q_runs[0] and ' -c ' in q_runs[1] and q_exps == ['EXPECT ' + T.OUT % 'q01']
    runs = rename(br, BASE_PREFIX, sum(1 for l in br if '-o' in l.split()), 0) + rename(q_runs, 'P929q01__', 1, 0)
    exps = rename(be, BASE_PREFIX, 0, len(be)) + rename(q_exps, 'P929q01__', 0, 1)
    assert len(runs) == 450 and len(exps) == 226 and exps[-1] == 'EXPECT ' + PREFIX + KEY and len(set(exps)) == 226
    assert runs[448] == q_runs[0] and sum(1 for l in runs if ' -c ' in l) == 226 and sum(1 for l in runs if ' -M ' in l) == 224
    assert sum(l.count(BASE_PREFIX) for l in runs + exps) == 0 and sum(l.count('P929q01__') for l in runs + exps) == 0
    return runs, exps


def status_ok(status, n):
    """n status lines, indices %02d 0..n-1 in order, every exit 0."""
    return VA.status_ok(status, n)


def residue(mp_class):
    units = collections.OrderedDict([('kern_xxx', 'OBJECT_MATCH'), ('mach_process', mp_class), ('kalloc', 'CODE+BSS_INFERRED'),
                                     ('ns_timer', 'CODE+BSS_INFERRED'), ('vm_unix', 'OBJECT_MATCH')])
    return dict(units=units, counts=dict(collections.Counter(units.values())), total=5)


def gates_ok(g930, g928):
    """the gate names = the plan 928 names + sparc928, every one ok."""
    return set(g930) == set(g928) | {'sparc928'} and 'sparc928' not in g928 and all(v['ok'] for v in g930.values())


def readme_ok(lines):
    """61 split lines (60 newlines); the plan 930 sentence once, in line 46 (time-independent: later sentences may follow); the overlay path once."""
    return len(lines) == 61 and lines[45].count(README_SENT) == 1 and sum(l.count('sparc/src/bsd/kern/mach_process.c') for l in lines) == 1


def decision_ok(lines):
    """exactly one D236 row: user-confirmed, naming the overlay and the chosen option."""
    dec = [l for l in lines if l.startswith('| D236 |')]
    return len(dec) == 1 and dec[0].startswith('| D236 | 사용자 확정 |') and OVL_FILE in dec[0] and DEC_CHOICE in dec[0]


def accept(S, R):
    """every gate true, mach_process supported and file-identical to the plan 929 q01 object (equal judgement alone is not enough)."""
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS) and R.get('supported') is True and R.get('q01_sha_ok') is True and R.get('q01_file_equal') is True)


# ---- file parts ----
def q01_sha():
    """the q01 object SHA as the plan 929 record states it (the record pinned by PROBE_REC)."""
    assert sha(PROBE_REC[0]) == PROBE_REC[1]
    o = json.load(open(PROBE_REC[0]))['summary']['q01']['object']
    assert o[0] == Q01_OBJ[0]
    return o[1]


def q01_lines():
    """the plan 929 q01 lines (T.commands) = its frozen command file."""
    r, e = T.commands('q01')
    frozen = open(Q01_CMD).read().split('\n')
    assert [l for l in frozen if l.startswith('RUN ')] == r and [l for l in frozen if l.startswith('EXPECT ')] == e
    return r, e


def lines_now():
    r, e = q01_lines()
    return adopt_lines(open(BASE_CMD).read(), r, e)


def cmd_cmd():
    runs, exps = lines_now()
    p = os.path.join('08_build/runs/tools', RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 930 (D236): the plan 928 m3p928-cc lines (225 objects; output prefix renamed only) and the plan 929 q01 mach_process -M and '
                'compile lines (output prefix renamed only), from m3p930-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_compare(out):
    import macho_obj
    import stage_sparc as SS
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    main = open(T.MAIN, 'rb').read()
    S['main_sha_ok'] = shab(main) == T.MAIN_SHA and main.count(b'\n') == T.MAIN_LINES
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    ovl = open(OVL_FILE, 'rb').read()
    S['overlay_ok'] = (shab(ovl) == OVL_SHA and ovl == SS.mp_build(main.decode('latin1'), 930).encode('latin1') and SS.mp_restore(ovl, main) == main
                       and SS.mp_number_back(ovl) == open(os.path.join(T.STAGE % 'q01', T.SRC), 'rb').read())
    fp = [open(x).read() for x in FP930]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP929_POST[0]).read() and sha(FP929_POST[0]) == FP929_POST[1]
    qsha = q01_sha()
    S['records_ok'] = all(sha(p) == h for p, h in (PROBE_REC, VU_ADOPT)) and sha(Q01_OBJ[0]) == qsha
    S['global_ok'] = all(S[k] for k in ('main_sha_ok', 'image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok'))
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_928 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(plan=m['plan'], base=m['base'], base_manifest_sha256=m['base_manifest_sha256'], overlays=m['overlays'], test_stage=m['test_stage'],
                      test_stage_manifest_sha256=m['test_stage_manifest_sha256'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      replaced_count=m['replaced'].count(T.SRC), precheck=[x['check'] for x in m['precheck']],
                      precheck_ok=len(m['precheck']) == 3 and all(x['ok'] for x in m['precheck']), entry=f.get(T.SRC),
                      differ_from_928=sorted(k for k in f if k in b and f[k][2] != b[k][2]), same_paths=set(f) == set(b),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 930 and m['base'] == STAGE_809 and m['base_manifest_sha256'] == STAGE_809_SHA == sha(STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_928
                     and m['test_stage_manifest_sha256'] == STAGE_928_SHA == sha(STAGE_928 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (62, 9) and S['stage']['replaced_count'] == 1 and S['stage']['precheck_ok']
                     and f[T.SRC] == [T.SRC, OVL_FILE, OVL_SHA] and S['stage']['same_paths'] and S['stage']['differ_from_928'] == [T.SRC]
                     and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    S['gates_plan'] = g['plan']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = g['plan'] == 930 and gates_ok(g['gates'], json.load(open(GATES928))['gates'])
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
    chk['output_manifest'] = pub and VA.output_manifest_ok(rdir, names)
    S['run_checks'] = chk
    S['run_ok'] = all(chk.values())
    # the 225 objects and the shared commands against m3p928-cc
    bdir = os.path.join('08_build/runs', BASE_RUN)
    bnames = [l.split()[1] for l in open(BASE_CMD).read().split('\n') if l.startswith('EXPECT ')]
    keys = [n[len(PREFIX):] for n in names[:-1]]
    S['cohort_keys_ok'] = keys == [n[len(BASE_PREFIX):] for n in bnames] and len(keys) == 225 and KEY not in keys and names[-1] == PREFIX + KEY
    rows = [dict(key=k, base_equal=sha(os.path.join(rdir, 'out', PREFIX + k)) == sha(os.path.join(bdir, 'out', bn))) for k, bn in zip(keys, bnames)]
    n = BASE_N[0]
    bst = [l.split() for l in open(os.path.join(bdir, 'out', '_log', 'status')).read().splitlines()]
    S['cohort'] = dict(objects=len(rows), file_identical=sum(r['base_equal'] for r in rows), not_identical=sorted(r['key'] for r in rows if not r['base_equal']),
                       logs_differ=[k for k in range(n) if VA.log(os.path.join(bdir, 'out', '_log'), k) != VA.log(logd, k)],
                       shared_status_equal=len(bst) == n and status[:n] == bst)
    S['cohort_ok'] = (S['cohort_keys_ok'] and S['run_ok'] and S['cohort']['objects'] == 225 and not S['cohort']['not_identical']
                      and not S['cohort']['logs_differ'] and S['cohort']['shared_status_equal'])
    # mach_process
    R = collections.OrderedDict(index=[448, 449])
    p = os.path.join(rdir, 'out', PREFIX + KEY)
    R['object'] = [p, sha(p)]
    q_logd = os.path.join(Q01_RUN, 'out', '_log')
    R['dep_out_equal_q01'] = VA.log(logd, 448)[1] == VA.log(q_logd, 0)[1] and VA.log(logd, 448)[0] == b'' == VA.log(q_logd, 0)[0]
    R['dep_lists_source'] = 'src/' + T.SRC in VA.log(logd, 448)[1].decode('latin1').replace('\\', ' ').split()
    R['stderr_equal_q01'] = VA.log(logd, 449)[0] == VA.log(q_logd, 1)[0] and VA.log(logd, 449)[1] == VA.log(q_logd, 1)[1]
    R['stderr'] = VA.log(logd, 449)[0].decode('latin1')
    ob = macho_obj.parse(open(p, 'rb').read())
    R['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    R['section_kind'] = T.section_kind(R['sections'])
    X = obj_symbols(macho_obj.parse(open(T.X86_OBJ[0], 'rb').read()))
    M = obj_symbols(macho_obj.parse(open(T.M68K_OBJ[0], 'rb').read()))
    R['symbols'] = T.symbol_gate(X, M, obj_symbols(ob))
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    R['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    R['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    sname = {s['index']: '%s,%s' % (s['segname'], s['sectname']) for s in ob['sections']}
    R['functions'] = [dict(names=x['names'], section=x['section'], range=x['object_range'], verdict=x['verdict'], bytes=x['byte_differences'],
                           refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified']), data_sections=V.section_names(x['data_sections'], sname))
                      for x in c['functions']]
    run_ok = S['run_ok'] and R['dep_out_equal_q01'] and R['dep_lists_source'] and R['stderr_equal_q01']
    R.update(T.judge(run_ok, True, R['symbols']['ok'], R['section_kind'], R['l1'], R['placements'], R['functions'], S['global_ok']))
    R['q01_sha_ok'] = sha(Q01_OBJ[0]) == qsha
    R['q01_file_equal'] = R['object'][1] == qsha
    S['mach_process'] = R
    S['classification'] = 'OBJECT_MATCH' if R['supported'] and R['q01_file_equal'] else 'not accepted'
    # the 221 tally (its objects are file-identical to m3p928-cc, whose record carries it) and the residue ledger
    v8 = json.load(open(VU_ADOPT[0]))['summary']
    t221 = v8['tally221']['after']
    S['tally221'] = dict(before=t221, after=t221, changed={}, basis='the 225 objects of this run = the m3p928-cc objects (file-identical), whose record carries the tally')
    S['tally221_ok'] = (t221 == dict(OBJECT_MATCH=189, CODE_BSS_INFERRED=28, L1_RESOLVED_MATCH=2, remaining=2, total=221) and v8['expected'] is True
                        and S['cohort_ok'] and len([k for k in keys if k not in RESIDUE_KEYS]) == 221 and all(k in keys for k in RESIDUE_KEYS))
    S['residue'] = residue(S['classification'])
    # documents (time-independent: own rows only; later appends keep these true)
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    S['provenance_ok'] = [r for r in prov if r[0] == OVL_FILE] == [PROV_ROW]
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    S['modifications_rows'] = sum(1 for l in md if '`v183.34/sparc/src/bsd/kern/mach_process.c`' in l)
    S['modifications_ok'] = S['modifications_rows'] == 1 and MOD_ROW in md
    S['readme_ok'] = readme_ok(open(README, encoding='utf-8').read().split('\n'))
    dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
    S['decision_ok'] = decision_ok(dl)
    dec = [l for l in dl if l.startswith('| D236 |')]
    dd = open(DIFF, encoding='latin1').read()
    S['diff_lines'] = [sum(1 for x in dd.split('\n') if x.startswith('+') and not x.startswith('+++')), sum(1 for x in dd.split('\n') if x.startswith('-') and not x.startswith('---'))]
    S['diff_ok'] = (dd == ''.join(difflib.unified_diff(main.decode('latin1').splitlines(True), ovl.decode('latin1').splitlines(True), T.MAIN, OVL_FILE))
                    and S['diff_lines'] == [6, 0])
    S['expected'] = accept(S, R)
    here = os.path.dirname(os.path.abspath(__file__))
    files = [STAGE + '.manifest.json', STAGE_928 + '.manifest.json', STAGE_809 + '.manifest.json', GATES, GATES928, BASE_CMD,
             os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest'),
             os.path.join(bdir, 'output.manifest'), Q01_CMD, os.path.join(Q01_RUN, 'output.manifest'),
             OVL_FILE, DIFF, T.MAIN, os.path.join(T.STAGE % 'q01', T.SRC), T.X86_OBJ[0], T.M68K_OBJ[0], PROBE_REC[0], VU_ADOPT[0], Q01_OBJ[0],
             FP929_POST[0]] + list(FP930)
    json.dump(dict(plan=930, decision='D236', run=RUN, stage=STAGE, overlay={OVL_FILE: OVL_SHA}, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   base_run=BASE_RUN, inputs={x: sha(x) for x in files},
                   documents=dict(provenance_row=shab('\t'.join(PROV_ROW).encode('utf-8')), modifications_row=shab(MOD_ROW.encode('utf-8')),
                                  readme_sentence=shab(README_SENT.encode('utf-8')), decision_row=shab(dec[0].encode('utf-8')) if dec else None),
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m5_sparc_mpadopt.py', 'stage_sparc.py', 'm5_sparc_ptrace.py', 'm5_sparc_vuadopt.py',
                                                                     'm5_sparc_procdup.py', 'm5_sparc_vmunix.py', 'm5_sparc_vmimpact.py', 'm3_sparc_wide.py',
                                                                     'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py',
                                                                     'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); the 225 objects are the m3p928-cc cohort (221 + kalloc + ns_timer + kern_xxx + '
                          'vm_unix); the 221 tally is carried from the plan 928 record because its objects are file-identical; mach_process is an M5 '
                          'residue unit (plan 919), not one of the 221; the arms are authored from the original bytes (D024); byte agreement does not '
                          'fix the original spelling; the document checks read only the rows of this plan (other rows may be appended later)',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: S[k] for k in ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'cohort', 'classification', 'tally221_ok', 'residue',
                                        'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok', 'diff_ok', 'expected')}, indent=1))
    print(json.dumps({k: R[k] for k in ('status', 'supported', 'dep_out_equal_q01', 'stderr_equal_q01', 'l1', 'placements', 'sections', 'q01_file_equal')}, indent=1))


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
