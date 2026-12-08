#!/usr/bin/env python3
"""m4_sparc_ppadopt.py -- plan 1000 (D337, D338): the four new SPARC overlay files 07_kernel/v183.34/sparc/src/bsd/dev/sparc/peekpoke.c,
memlist.c, devpath.c and obio.c (= the plan 999 p03 F4 texts byte for byte) (stage_sparc.py --plan 1000).  Run m3p1000-cc recompiles from
m3p1000-stage the 270 objects of the plan 996 run m3p996-cc (output prefix V996__ -> V1000__ only) and then the eight plan 999 p03 F4 lines
(RUN 0-7 of the probe: for each unit the -M line unchanged, its source already being the adoption path, and the compile line with only its
output renamed, P999p03__<key>__<unit>.o -> V1000__S4_0NN__<unit>.o).  The 270 objects must be file-identical to m3p996-cc with equal status
and logs (commands 0-537).  The 07 files must be the plan 999 p03 texts.  Each new object (commands 538 + 2j, 539 + 2j) must have the code
view of its plan 999 p03 probe object (m4_sparc_ckd.obj_view; file and debug-entry equality recorded only), the probe's logs 2j and 2j + 1
byte for byte with empty stderr, no COMMON symbol, and the plan 999 judgement (m4_sparc_ppm original_ok(O) once; per unit gates(ob, syms,
unit, SECT names, image names, m4_sparc_fbm.reloc_targets), data_check(unit, ...) with the relocations and the L1 data section, L1 with the
pinned places, judge(unit, ..., bss_relocs)): devpath and obio 'supported' -> OBJECT_MATCH; peekpoke and memlist 'text and data supported,
bss unverified' with the __bss placed by the plan 825 method (zerofill_sparc.analyse, unchanged; overlap with the 33 earlier SPARC candidates
= the plan 994 tool's 32 + the plan 994 kdp candidate, and for memlist also the peekpoke candidate; zerofill_sparc.conclude), which must be
'reference-inferred' at the plan 1000.1 candidate -> CODE+BSS_INFERRED (plan 994 form; the L1 verdict stays NOT_MATCH).  The objects of
m3p996-cc with a non-empty __bss must be the 33 earlier candidates (bss_set_ok).  The M4 ledger adds the eleven devpath/obio names as
OBJECT_MATCH and the eight peekpoke/memlist names as CODE+BSS_INFERRED to the plan 996 totals; the five unnamed devpath statics are listed by
address.  SPARC only, compile only; earlier tools are used, not changed.  Written on m4_sparc_cdadopt.py (plan 996) with the plan 994
__bss classification; the difference is kept in scratch/p1000/ppadopt-vs-cdadopt.diff.
  python3 10_tools/reconstruction/m4_sparc_ppadopt.py cmd | compare RECORD.json
"""
import sys, os, json, hashlib, collections, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m4_sparc_sccs as SC
import m4_sparc_maadopt as MAA
import m4_sparc_c3adopt as C3A
import m4_sparc_ksadopt as KSA
import m4_sparc_ckd as CKD
import m4_sparc_ckp as CKP
import m4_sparc_fbm as FBM
import m4_sparc_rsadopt as RSA
import m4_sparc_kdpadopt as KA
import m4_sparc_cdadopt as CDA
import m4_sparc_ppm as PPM
from m5_sparc_vmkern import obj_symbols

RUN, STAGE = 'm3p1000-cc', '08_build/runs/tools/m3p1000-stage'
PREFIX = 'V1000__'
BASE_RUN, BASE_PREFIX = 'm3p996-cc', 'V996__'
BASE_CMD = ('08_build/runs/tools/m3p996-cc.cmd', 'b47b842f')
BASE_N = (538, 270)
BASE_LAST = 'V996__S4_038__dma.o'
UNITS = [('peekpoke', 'S4_039'), ('memlist', 'S4_040'), ('devpath', 'S4_041'), ('obio', 'S4_042')]
F4 = [u for u, k in UNITS]
BSS_UNITS = ('peekpoke', 'memlist')
OUTNAME = {u: PREFIX + k + '__' + u + '.o' for u, k in UNITS}
REL = {u: PPM.rel(u) for u, k in UNITS}
OVL = {u: '07_kernel/v183.34/sparc/' + REL[u] for u, k in UNITS}
OVL_SHA = {'peekpoke': '0b551304', 'memlist': 'b03bb0f1', 'devpath': '7d8c0258', 'obio': '78f283ee'}
PROBE_NN = '03'
PROBE_OBJ = {'peekpoke': '20f88049', 'memlist': '747c7ee5', 'devpath': '5a4e1198', 'obio': '5344e2c6'}
PROBE_J = {u: j for j, u in enumerate(F4)}             # the unit's place in the plan 999 probe run (the joined units are 4-6)
STATUS_WANT = {'peekpoke': PPM.OK_STATUS[1], 'memlist': PPM.OK_STATUS[1], 'devpath': 'supported', 'obio': 'supported'}
BSS_WANT = {'peekpoke': [0xf013178c, 0xf0131798], 'memlist': [0xf0131798, 0xf013179c]}
STAGE_996 = '08_build/runs/tools/m3p996-stage'
STAGE_996_SHA = '66d52a8747c85c81bd0f4563a13e169f615b70c346f2ba87a0686f26591a5caf'
GATES, GATES996 = '08_build/artifacts/m3p1000/gates/gates.json', '08_build/artifacts/m3p996/gates/gates.json'
FP1000 = ('08_build/artifacts/m3p1000/tools-pre.txt', '08_build/artifacts/m3p1000/tools-post.txt')
FP_BASE = '08_build/artifacts/m4p999/p03-tools-post.txt'
REC996 = ('09_validation/reconstruction/m4-sparc-cd-adopt-20261208.json', '4d632301')
REC999 = ('09_validation/reconstruction/m4-sparc-ppm-999-20261208.json', '87c699f8')
REC994 = ('09_validation/reconstruction/m4-sparc-kdp-adopt-20261207.json', '559d3c9a')
KDP_OBJ = 'V994__S4_036__kdp.o'
REC = '09_validation/reconstruction/m4-sparc-pp-adopt-20261208.json'
README = '07_kernel/v183.34/README.md'
README_BEFORE = 'scratch/p1000/README.md.before1000'
ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'bss_set_ok', 'units_ok', 'provenance_ok', 'modifications_ok',
               'readme_ok', 'decision_ok')
TOK59 = tuple(CDA.TOK56) + tuple(CDA.NEW3)
NEW5 = tuple('`sparc/%s`' % REL[u] for u, k in UNITS) + ('`--plan 1000`',)
LEDGER_BEFORE = (472, {'OBJECT_MATCH': 433, 'CODE_BSS_INFERRED': 39})
N_OTHERS = 33


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m4_sparc_ppadopt.py) ----
def probe_out(u):
    return PPM.out(PROBE_NN, u)


def f4_lines(runs, exps):
    """the F4 part of the plan 999 probe lines: RUN lines 0-7 (peekpoke, memlist, devpath, obio; -M then compile each) and EXPECT lines 0-3
    (m4_sparc_ppm writes the four F4 units first, the joined units peekmem, memdev and devobio after)."""
    assert list(PPM.UNITS)[:4] == F4 and PPM.FORMS['F4'] == F4 and list(PPM.UNITS)[4:] == ['peekmem', 'memdev', 'devobio']
    assert len(runs) == 14 and len(exps) == 7 and exps == ['EXPECT ' + PPM.out(PROBE_NN, u) for u in PPM.UNITS]
    for j, u in enumerate(F4):
        assert runs[2 * j].split()[-2:] == ['-M', 'src/' + REL[u]] and runs[2 * j + 1].split()[-1] == 'stage/' + probe_out(u)
    return runs[:8], exps[:4]


def adopt_lines(base_text, p_runs, p_exps):
    """the m3p1000-cc RUN and EXPECT lines: the m3p996-cc lines (V996__ -> V1000__) and then the eight plan 999 p03 F4 lines (-M unchanged,
    compile output renamed only) with their EXPECT lines."""
    Ls = base_text.split('\n')
    assert Ls[0].startswith('# ') and sum(1 for l in Ls if l.startswith('#')) == 1 and all(l.startswith(('RUN ', 'EXPECT ', '# ')) or l == '' for l in Ls)
    br, be = [l for l in Ls if l.startswith('RUN ')], [l for l in Ls if l.startswith('EXPECT ')]
    assert (len(br), len(be)) == BASE_N
    assert br[-1].endswith(' -o stage/' + BASE_LAST) and be[-1] == 'EXPECT ' + BASE_LAST
    assert len(p_runs) == 2 * len(UNITS) and p_exps == ['EXPECT ' + probe_out(u) for u, k in UNITS]
    r = MAA.rename(br, BASE_PREFIX, PREFIX, sum(1 for l in br if '-o' in l.split()), 0)
    e = MAA.rename(be, BASE_PREFIX, PREFIX, 0, len(be))
    for j, (u, k) in enumerate(UNITS):
        dep, comp = p_runs[2 * j], p_runs[2 * j + 1]
        a, b = dep.split(), comp.split()
        assert a[-2:] == ['-M', 'src/' + REL[u]] and b[b.index('-c') + 1] == 'src/' + REL[u] and b[-2:] == ['-o', 'stage/' + probe_out(u)]
        nb = list(b)
        nb[-1] = 'stage/' + OUTNAME[u]
        assert [i for i in range(len(b)) if b[i] != nb[i]] == [len(b) - 1]
        r += [dep, ' '.join(nb)]
        e.append('EXPECT ' + OUTNAME[u])
    assert len(r) == BASE_N[0] + 2 * len(UNITS) and len(e) == BASE_N[1] + len(UNITS) and len(set(e)) == len(e)
    assert sum(l.count(BASE_PREFIX) for l in r + e) == 0 and sum(l.count('P999') for l in r + e) == 0
    assert sum(l.count(x) for l in r + e for x in ('peekmem', 'memdev', 'devobio')) == 0
    return r, e


def accept(S):
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS))


def bss_classify(unit, z, overlapping, conclusion):
    """the __bss of a bss unit: the plan 825 analysis z (zerofill_sparc.analyse), the overlap names, the conclusion -> (ok, classification)
    (plan 994 form, the unit's candidate)."""
    ok = bool(unit in BSS_UNITS and not z.get('problems') and z.get('checks') and all(z['checks'].values()) and z.get('candidate') == BSS_WANT[unit]
              and overlapping == [] and (z.get('negative_check') or {}).get('detected') is True and conclusion == 'reference-inferred')
    return ok, ('CODE+BSS_INFERRED' if ok else None)


def unit_ok(un, u):
    """devpath, obio: ppm 'supported' (plan 996 form); peekpoke, memlist: ppm 'text and data supported, bss unverified' (supported False,
    text_data_supported True, bss_only_unverified True) with the __bss classification CODE+BSS_INFERRED (plan 994 form).  Both: the code view
    of the probe object, the probe logs byte for byte with empty stderr, statuses 0, the data check, no COMMON symbol."""
    common = bool(u.get('code_equal_probe') is True and u.get('logs_equal_probe') is True and u.get('stderr_empty') is True
                  and u.get('cmd_status') == ['0', '0'] and (u.get('data') or {}).get('ok') is True and u.get('commons') == []
                  and u.get('text_data_supported') is True)
    if un in BSS_UNITS:
        return bool(common and u.get('status') == STATUS_WANT[un] and u.get('supported') is False and u.get('bss_only_unverified') is True
                    and (u.get('bss') or {}).get('ok') is True and (u.get('bss') or {}).get('classification') == 'CODE+BSS_INFERRED')
    return bool(common and un in STATUS_WANT and u.get('status') == 'supported' and u.get('supported') is True and u.get('bss') is None)


def ledger(before, om_names, cbi_names, ok):
    """the M4 ledger after plan 1000: the plan 996 totals (accepted, by_grade) plus om_names as OBJECT_MATCH and cbi_names as
    CODE+BSS_INFERRED; None if not accepted."""
    acc, bg = before
    if not ok:
        return None, None
    assert not (set(om_names) & set(cbi_names))
    nb = dict(bg)
    nb['OBJECT_MATCH'] = nb['OBJECT_MATCH'] + len(om_names)
    nb['CODE_BSS_INFERRED'] = nb['CODE_BSS_INFERRED'] + len(cbi_names)
    n = len(om_names) + len(cbi_names)
    assert sum(nb.values()) == acc + n
    return acc + n, nb


def readme_sentence_ok(lines, before):
    """61 split entries; entry 46 = its plan 1000 backup entry followed by the plan 1000 sentence; the other entries unchanged; the 59 earlier
    tokens once each; the four new paths and --plan 1000 once each, in the new tail."""
    if len(lines) != 61 or len(before) != 61 or lines[:45] != before[:45] or lines[46:] != before[46:] or not lines[45].startswith(before[45]):
        return False
    tail = lines[45][len(before[45]):]
    cnt = lambda s: sum(l.count(s) for l in lines)
    return tail.startswith(' peek/poke 조각 sparc-356(') and all(cnt(t) == 1 for t in TOK59) and all(cnt(t) == 1 and t in tail for t in NEW5)


def others33(rec923, rec964, rec981, rec994):
    """the 33 earlier SPARC __bss candidates [(lo, hi, object)]: the plan 994 tool's 32 and the plan 994 kdp candidate."""
    o = KA.others32(rec923, rec964, rec981)
    c = rec994['summary']['units']['kdp']['bss']
    assert c['classification'] == 'CODE+BSS_INFERRED'
    o = o + [(int(c['candidate'][0], 16), int(c['candidate'][1], 16), KDP_OBJ)]
    assert len(o) == N_OTHERS and len({n for a, b, n in o}) == N_OTHERS
    return o


# ---- file parts ----
def probe_lines():
    runs, exps = PPM.commands(PROBE_NN)
    frozen = open(os.path.join('08_build/runs/tools', PPM.rid(PROBE_NN) + '.cmd')).read().split('\n')
    assert [l for l in frozen if l.startswith('RUN ')] == runs and [l for l in frozen if l.startswith('EXPECT ')] == exps
    return f4_lines(runs, exps)


def lines_now():
    r, e = probe_lines()
    assert sha(BASE_CMD[0]).startswith(BASE_CMD[1])
    return adopt_lines(open(BASE_CMD[0]).read(), r, e)


def cmd_cmd():
    runs, exps = lines_now()
    p = os.path.join('08_build/runs/tools', RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 1000 (D337, D338): the plan 996 m3p996-cc lines (270 objects; output prefix renamed only) and then the plan 999 p03 '
                'F4 peekpoke.c, memlist.c, devpath.c and obio.c -M and compile lines (output renamed only), from m3p1000-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def cmd_compare(out):
    import macho_obj
    import zerofill_sparc as Z
    import m5_sparc_minimon as MM
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    r99 = json.load(open(REC999[0]))
    p03 = {u: open(PPM.cand(PROBE_NN, u), 'rb').read() for u, k in UNITS}
    ovl = {u: open(OVL[u], 'rb').read() for u, k in UNITS}
    S['overlay_ok'] = all(shab(ovl[u]).startswith(OVL_SHA[u]) and shab(ovl[u]) == shab(p03[u]) == r99['summary']['units'][u]['source_sha256']
                          and ovl[u] == p03[u] and not os.path.exists('07_kernel/' + REL[u]) and not os.path.exists('07_kernel/v183.34/common/' + REL[u])
                          and not os.path.exists('07_kernel/v183.34/' + REL[u][4:]) for u, k in UNITS)
    fp = [open(x).read() for x in FP1000]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read() and sha(FP_BASE) == r99['inputs'][FP_BASE]
    S['records_ok'] = (sha(REC996[0]).startswith(REC996[1]) and sha(REC999[0]).startswith(REC999[1]) and sha(REC994[0]).startswith(REC994[1])
                       and r99['summary']['forms'] == {'F4': True, 'PM': True, 'MD1': True, 'D12': False} and r99['summary']['global_ok'] is True
                       and r99['summary']['run']['run_ok'] is True and r99['iteration'] == 'p' + PROBE_NN and r99['plan'] == 999 and r99['decision'] == ['D337']
                       and all(r99['summary']['units'][u]['status'] == STATUS_WANT[u] and r99['summary']['units'][u]['stderr_empty'] is True
                               and r99['summary']['units'][u]['supported'] is (u not in BSS_UNITS) for u, k in UNITS))
    prdir = os.path.join('08_build/runs', PPM.rid(PROBE_NN))
    S['probe_object_ok'] = all(sha(os.path.join(prdir, 'out', probe_out(u))).startswith(PROBE_OBJ[u])
                               and sha(os.path.join(prdir, 'out', probe_out(u))) == r99['summary']['units'][u]['object'][1] for u, k in UNITS)
    S['original_ok'] = PPM.original_ok(O)
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'records_ok', 'probe_object_ok', 'original_ok'))
    # stage and gates
    m = json.load(open(STAGE + '.manifest.json'))
    b = {e[0]: e for e in json.load(open(STAGE_996 + '.manifest.json'))['files']}
    f = {e[0]: e for e in m['files']}
    S['stage'] = dict(plan=m['plan'], base=m['base'], test_stage=m['test_stage'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']),
                      precheck=[x['check'] for x in m['precheck']], precheck_ok=len(m['precheck']) == 12 and all(x['ok'] for x in m['precheck']),
                      differ_from_996=sorted(k for k in f if k in b and f[k][2] != b[k][2]), new_paths=sorted(set(f) - set(b)), gone=sorted(set(b) - set(f)),
                      manifest_sha256=sha(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 1000 and m['base'] == C3A.STAGE_809 and m['base_manifest_sha256'] == C3A.STAGE_809_SHA == sha(C3A.STAGE_809 + '.manifest.json')
                     and m['overlays'] == ['07_kernel/v183.34/common', '07_kernel/v183.34/sparc'] and m['test_stage'] == STAGE_996
                     and m['test_stage_manifest_sha256'] == STAGE_996_SHA == sha(STAGE_996 + '.manifest.json')
                     and (len(m['replaced']), len(m['added'])) == (73, 44) and len(m['files']) == 926 and all(m['added'].count(REL[u]) == 1 for u, k in UNITS)
                     and S['stage']['precheck_ok'] and all(f[REL[u]] == [REL[u], OVL[u], sha(OVL[u])] for u, k in UNITS)
                     and S['stage']['differ_from_996'] == [] and S['stage']['new_paths'] == sorted(REL.values())
                     and S['stage']['gone'] == [] and P.walk(STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(GATES))
    g996 = json.load(open(GATES996))['gates']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = (g['plan'] == 1000 and set(g['gates']) == set(g996) | {'sparc996'} and 'sparc996' not in g996 and len(g['gates']) == 84
                     and all(v['ok'] for v in g['gates'].values()))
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
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(KSA.TOOLS_REF).read()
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
    # the 270 objects and commands 0-537 against m3p996-cc
    bdir = os.path.join('08_build/runs', BASE_RUN)
    bnames = [l.split()[1] for l in open(BASE_CMD[0]).read().split('\n') if l.startswith('EXPECT ')]
    nb = len(bnames)
    keys = [x[len(PREFIX):] for x in names[:nb]]
    S['cohort_keys_ok'] = keys == [x[len(BASE_PREFIX):] for x in bnames] and nb == BASE_N[1] and names[nb:] == [OUTNAME[u] for u, k in UNITS]
    rows = [dict(key=k, base_equal=sha(os.path.join(rdir, 'out', PREFIX + k)) == sha(os.path.join(bdir, 'out', bn))) for k, bn in zip(keys, bnames)]
    bst = [l.split() for l in open(os.path.join(bdir, 'out', '_log', 'status')).read().splitlines()]
    n = BASE_N[0]
    S['cohort'] = dict(objects=len(rows), file_identical=sum(r['base_equal'] for r in rows), not_identical=sorted(r['key'] for r in rows if not r['base_equal']),
                       logs_differ=[k for k in range(n) if VA.log(os.path.join(bdir, 'out', '_log'), k) != VA.log(logd, k)],
                       shared_status_equal=len(bst) == n and status[:n] == bst)
    S['cohort_ok'] = (S['cohort_keys_ok'] and S['run_ok'] and S['cohort']['objects'] == nb and not S['cohort']['not_identical']
                      and not S['cohort']['logs_differ'] and S['cohort']['shared_status_equal'])
    # the earlier __bss candidates = the objects of m3p996-cc with a non-empty __bss (normalised names)
    others = others33(json.load(open(KA.REC923[0])), json.load(open(KA.REC964[0])), json.load(open(KA.REC981[0])), json.load(open(REC994[0])))
    nonempty = []
    for bn in bnames:
        obb = macho_obj.parse(open(os.path.join(bdir, 'out', bn), 'rb').read())
        if any((s['segname'], s['sectname']) == ('__DATA', '__bss') and s['size'] for s in obb['sections']):
            nonempty.append(KSA.norm(bn))
    S['bss_set'] = dict(base_nonempty=len(nonempty), candidates=len(others), missing=sorted(set(nonempty) - {KSA.norm(x[2]) for x in others}),
                        extra=sorted({KSA.norm(x[2]) for x in others} - set(nonempty)))
    S['bss_set_ok'] = len(nonempty) == N_OTHERS and not S['bss_set']['missing'] and not S['bss_set']['extra']
    # the units
    plog = os.path.join(prdir, 'out', '_log')
    original_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    units = collections.OrderedDict()
    placed = []                                       # the new __bss candidates already classified (peekpoke before memlist)
    for j, (un, key) in enumerate(UNITS):
        k = n + 2 * j
        pj = PROBE_J[un]
        s_ = PPM.spec(un)
        u = collections.OrderedDict(index=[k, k + 1], probe_index=[2 * pj, 2 * pj + 1])
        p = os.path.join(rdir, 'out', OUTNAME[un])
        dd = open(p, 'rb').read()
        u['object'] = [p, shab(dd)]
        pd = open(os.path.join(prdir, 'out', probe_out(un)), 'rb').read()
        u['logs_equal_probe'] = VA.log(logd, k) == VA.log(plog, 2 * pj) and VA.log(logd, k + 1) == VA.log(plog, 2 * pj + 1)
        u['stderr_empty'] = VA.log(logd, k)[0] == b'' and VA.log(logd, k + 1)[0] == b''
        u['cmd_status'] = [status[k][1], status[k + 1][1]] if chk['status'] else None
        ob = macho_obj.parse(dd)
        pob = macho_obj.parse(pd)
        u['code_equal_probe'] = CKD.obj_view(ob, dd)[0] == CKD.obj_view(pob, pd)[0]
        sa, sb = CKP.stab_list(ob), CKP.stab_list(pob)
        u['stabs'] = [len(sa), len(sb)]
        u['stab_differences'] = [[list(x), list(y)] for x, y in zip(sa, sb) if x != y][:10]
        u['file_equal_probe'] = dd == pd
        u['sections'] = [[s['segname'], s['sectname'], s['size'], s.get('nreloc')] for s in ob['sections']]
        syms = obj_symbols(ob)
        u['commons'] = sorted([x[0], x[4]] for x in syms if x[1] == 'COMMON')
        tg = FBM.reloc_targets(ob, dd)
        u['targets_outside'] = [list(t) for t in tg if not t[5]][:20]
        gt = PPM.gates(ob, syms, un, original_names, image_names, tg)
        u['gates'] = gt
        places = {kk: int(v, 16) for kk, v in PPM.want_places(un).items()}
        sname = {x['index']: '%s,%s' % (x['segname'], x['sectname']) for x in ob['sections']}
        c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})
        u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
        u['placements'] = {kk: (hex(x) if x is not None else None) for kk, x in c['placements'].items()}
        u['functions'] = [dict(names=x['names'], section=x['section'], range=x['object_range'], image_range=x['image_range'], verdict=x['verdict'],
                               bytes=x['byte_differences'], refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified']),
                               data_sections={sname[kk]: v for kk, v in sorted(x['data_sections'].items())}) for x in c['functions']]
        ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
        l1d = (c.get('sections') or {}).get('__DATA,__data')
        orig = O.img.read(s_['data']['addr'], s_['data']['orig']) if s_['data'] else None
        u['data'] = PPM.data_check(un, dd[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None,
                                   ds[0]['relocs'] if len(ds) == 1 else [], orig, l1d)
        u['bss_relocs'] = RSA.bss_relocs(ob)
        dep_ok = S['run_ok'] and chk['status'] and status[k][1] == '0'
        compiled = S['run_ok'] and chk['status'] and status[k + 1][1] == '0' and os.path.isfile(p)
        u.update(PPM.judge(un, S['run_ok'], dep_ok, compiled, gt, u['l1'], u['placements'], u['functions'], S['global_ok'], u['data']['ok'],
                           u['stderr_empty'], u['bss_relocs']))
        u['bss'] = None
        if un in BSS_UNITS:
            z = Z.analyse(O, OUTNAME[un], p)
            against = others + placed
            over = MM.overlaps(z['candidate'], against) if 'candidate' in z else None
            checks_ok = bool(not z['problems'] and z.get('checks') and all(z['checks'].values()) and over == [])
            nd = bool(z.get('negative_check', {}).get('detected'))
            concl = Z.conclude(checks_ok, nd, Z.split_single(checks_ok, nd, z['records']))
            okb, cls = bss_classify(un, z, over, concl)
            u['bss'] = dict(candidate=[hex(x) for x in z.get('candidate', [])], against=[len(others), [x[2] for x in placed]],
                            references=z['references'], kinds=z['kinds'], problems=z['problems'], checks=dict(z.get('checks', {})),
                            overlapping=over, neighbours=KSA.neighbours(z.get('candidate'), against), negative_check=z.get('negative_check'),
                            scattered_addends=z.get('scattered_addends'), conclusion=concl, ok=okb, classification=cls, records=z['records'])
            if 'candidate' in z:
                placed.append((z['candidate'][0], z['candidate'][1], OUTNAME[un]))
        u['names'] = [nm for nm, a, sz in s_['funcs'] if nm not in s_['local_text']]
        u['unnamed'] = [dict(address=hex(a), size=sz, provisional_name=nm) for nm, a, sz in s_['funcs'] if nm in s_['local_text']]
        u['ok'] = unit_ok(un, u)
        units[un] = u
    S['units'] = units
    S['units_ok'] = all(units[un]['ok'] for un, k in UNITS)
    before = json.load(open(REC996[0]))['summary']['m4_ledger']
    assert (before['accepted'], before['by_grade']) == LEDGER_BEFORE
    om = [nm for un, k in UNITS if un not in BSS_UNITS for nm in units[un]['names']]
    cbi = [nm for un, k in UNITS if un in BSS_UNITS for nm in units[un]['names']]
    assert (len(om), len(cbi)) == (11, 8) and len(set(om + cbi)) == 19
    added = collections.OrderedDict((nm, ('CODE+BSS_INFERRED' if nm in cbi else 'OBJECT_MATCH') if S['units_ok'] else 'not accepted') for nm in om + cbi)
    acc, bg = ledger(LEDGER_BEFORE, om, cbi, S['units_ok'])
    unnamed = [x for un, k in UNITS for x in units[un]['unnamed']]
    assert len(unnamed) == 5
    S['m4_ledger'] = dict(added=added, before_accepted=before['accepted'], before_by_grade=before['by_grade'],
                          note=before['note'] + '; plan 1000: devpath 9 and obio 2 (OBJECT_MATCH), peekpoke 6 and memlist 2 (CODE+BSS_INFERRED) (D337, D338)',
                          unnamed=unnamed, accepted=acc, by_grade=bg)
    # documents (own rows and sentence only)
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    pr = {u: [r for r in prov if r[0] == OVL[u]] for u, k in UNITS}
    S['provenance_ok'] = all(len(pr[u]) == 1 and len(pr[u][0]) == 7 and pr[u][0][1] == 'authored' and pr[u][0][5].endswith('file SHA-256 ' + sha(OVL[u]))
                             and pr[u][0][6].split('; ') == [REC999[0], REC] for u, k in UNITS)
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    mr = {u: [l for l in md if '`v183.34/sparc/%s`' % REL[u] in l] for u, k in UNITS}
    S['modifications_ok'] = all(len(mr[u]) == 1 and mr[u][0].startswith('| 2026-12-08 | ') and 'plan 1000 (D337, D338)' in mr[u][0] for u, k in UNITS)
    S['readme_ok'] = readme_sentence_ok(open(README, encoding='utf-8').read().split('\n'), open(README_BEFORE, encoding='utf-8').read().split('\n'))
    dl = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
    S['decision_ok'] = (all(sum(1 for l in dl if l.startswith('| %s | 사용자 확정 |' % x)) == 1 for x in ('D337', 'D338'))
                        and any(l.startswith('| D337 | 사용자 확정 |') and '"peek/poke 로 바꿈 (Recommended)"' in l for l in dl)
                        and any(l.startswith('| D338 | 사용자 확정 |') and '"F4 로 07 반영 계획 (Recommended)"' in l for l in dl))
    S['accepted'] = accept(S)
    here = os.path.dirname(os.path.abspath(__file__))
    files = list(OVL.values()) + [PPM.cand(PROBE_NN, u) for u, k in UNITS] + [BASE_CMD[0], STAGE + '.manifest.json', STAGE_996 + '.manifest.json', GATES,
                                                                              GATES996, REC996[0], REC999[0], REC994[0], KA.REC923[0], KA.REC964[0],
                                                                              KA.REC981[0], os.path.join('08_build/runs/tools', PPM.rid(PROBE_NN) + '.cmd'),
                                                                              FP_BASE] + \
        [os.path.join(prdir, 'out', probe_out(u)) for u, k in UNITS] + list(FP1000) + \
        [os.path.join('08_build/runs/tools', RUN + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'input.expected'),
         os.path.join(rdir, 'output.manifest'), README_BEFORE]
    files = list(collections.OrderedDict.fromkeys(files))
    json.dump(dict(plan=1000, decisions=['D337', 'D338'], run=RUN, stage=STAGE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m4_sparc_ppadopt.py', 'm4_sparc_ppm.py', 'm4_sparc_cdadopt.py', 'm4_sparc_kdpadopt.py',
                                                                    'm4_sparc_rsadopt.py', 'zerofill_sparc.py', 'm5_sparc_minimon.py', 'stage_sparc.py',
                                                                    'm4_sparc_fbm.py', 'm4_sparc_mdc.py', 'm4_sparc_ksadopt.py', 'm4_sparc_c3adopt.py',
                                                                    'm4_sparc_maadopt.py', 'm4_sparc_ckd.py', 'm4_sparc_ckp.py', 'm4_sparc_sccs.py',
                                                                    'm5_sparc_vuadopt.py', 'm5_sparc_vmkern.py', 'm5_sparc_vmunix.py',
                                                                    'm3_sparc_wide.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py',
                                                                    'macho_obj.py')},
                   limits='SPARC only, compile only (no link, no boot); 07 main tree unchanged; the four files are written from the original bytes '
                          '(D024, D237); the file division F4 is the user choice (D338): plan 999 found F4, PM and MD1 all matching, so the original '
                          'file boundaries are not decided; the file, structure, field, static and variable names are provisional; the shared head '
                          'comment names the plan 999 probe ("scratch only"), kept byte for byte; the peekpoke and memlist __bss are reference-inferred '
                          '(CODE+BSS_INFERRED, the L1 verdict stays NOT_MATCH); _nofault, _pokefault and _top_devinfo are not defined here; the link '
                          'order is left to the link',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict({k: S[k] for k in ACCEPT_KEYS}, accepted=S['accepted'], cohort=S['cohort'], bss_set=S['bss_set'],
                          units={un: dict(cmd_status=u['cmd_status'], status=u['status'], code_equal_probe=u['code_equal_probe'],
                                          file_equal_probe=u['file_equal_probe'], stabs=u['stabs'], logs_equal_probe=u['logs_equal_probe'], l1=u['l1'],
                                          data=u['data'], commons=u['commons'],
                                          bss=(dict(candidate=u['bss']['candidate'], overlapping=u['bss']['overlapping'], conclusion=u['bss']['conclusion'],
                                                    classification=u['bss']['classification']) if u['bss'] else None), ok=u['ok'])
                                 for un, u in units.items()},
                          m4=dict(accepted=S['m4_ledger']['accepted'], by_grade=S['m4_ledger']['by_grade'])),
                     indent=1, ensure_ascii=False))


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
