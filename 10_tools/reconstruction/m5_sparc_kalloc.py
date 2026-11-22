#!/usr/bin/env python3
"""m5_sparc_kalloc.py -- plan 920 (M5-SPARC-103): first SPARC probe of kern/kalloc.c, which never compiled for SPARC (caddr_t is
undeclared: the SDK mach/sparc/vm_param.h includes nothing).  a01 (#import <sys/types.h> before the includes, NeXTMach mk-108.1
kern/kalloc.c:31), a02 ((vm_offset_t) casts in realloc and free), a03 ((char *) casts), all under #if sparc arms.  The SPARC compile
line is made from the x86 G1X line with m3_sparc_wide.sparc_line (checked to reproduce the 221 m3p815-cc lines and the plan 811
diagnostic line).  07 unchanged; SPARC only.
  python3 10_tools/reconstruction/m5_sparc_kalloc.py stage | cmd | collect-fail-ok COLLECT_OUTPUT | compare RECORD.json
Plan 921 (D232): adopt-cmd | adopt-compare RECORD.json (the a01 text in the SPARC overlay, run m3p921-cc).
"""
import sys, os, json, shutil, hashlib, collections, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m3_sparc_wide as W
from m5_sparc_vmkern import strip_arms, obj_symbols
from m5_sparc_kfork import collect_fail_ok, manifest_entry

BASE = '08_build/runs/tools/m3p915-stage'
SRC = 'src/kern/kalloc.c'
MAIN = '07_kernel/' + SRC
MAIN_SHA = '086899b824f6e0ab642686800334a0fee60203ce4780cde121bc904ccc940f60'
MAIN_LINES = 334
X86_OBJ = '08_build/runs/s6ln-g1a/out/L2_324__kalloc.o'
X86_ERR = '08_build/runs/s6ln-g1a/out/_log/519.err'
D1_CMD = '08_build/runs/m3p811-d1/run.cmd'
CMD815 = '08_build/runs/tools/m3p815-cc.cmd'
FP_BASE = '08_build/artifacts/m5p918/tools-post.txt'
FP920 = ('08_build/artifacts/m5p920/tools-pre.txt', '08_build/artifacts/m5p920/tools-post.txt')
VIDS = ('a01', 'a02', 'a03')
CHOICE = ('a01', 'a03', 'a02')
STAGE = '08_build/runs/tools/m5p920-%s-stage'
RID = 'm5p920-sparc-%s'
OUT = 'P920%s__L2_324__kalloc.o'
TAG = 'plan 920 (SPARC)'
IF_INC = '#if\tsparc\t/* %s: the SPARC original has caddr_t from <sys/types.h> (NeXTMach mk-108.1 kern/kalloc.c:31) */' % TAG
IF_CAST = '#if\tsparc\t/* %s: caddr_t is not declared on SPARC; cast form */' % TAG
ELSE, ENDIF = '#else\t/* %s */' % TAG, '#endif\t/* %s */' % TAG
INC_ANCHOR = '#include <mach/machine/vm_types.h>'
KF = {317: '\tkfree((caddr_t)sizep, *sizep);', 331: '    kfree ((caddr_t)sizep, *sizep);'}
CAST = {'a02': '(vm_offset_t)', 'a03': '(char *)'}
WARN = (317, 331)
TEXT0, TEXT_LEN = 0xf0067f30, 1024
ORIG_FUNCS = [('_kalloc_init', 156), ('_kalloc_noblock', 164), ('_kalloc', 160), ('_kget', 144), ('_kfree', 144), ('_malloc', 52), ('_calloc', 32),
              ('_realloc', 124), ('_free', 36), ('_malloc_good_size', 12)]
assert sum(s for _, s in ORIG_FUNCS) == TEXT_LEN
TEXT_PLACES = sorted((n, sum(s for _, s in ORIG_FUNCS[:i])) for i, (n, _) in enumerate(ORIG_FUNCS))
BSS_ONLY = ['__DATA,__bss: unverified']
MILLI = ('.div', '.rem', '.udiv', '.umul', '.urem')     # plan 920.6: SPARC integer multiply/divide helpers (the only SPARC-only dot names over the 221)
FIRST_CMP = ('08_build/artifacts/m5p920/compare-before-920.6.json', '674cdc200b60c7e7ab63d425f4a4142aa818a8b9d4b903d5f4a0b962867754a8')
TOOL_BEFORE_9206 = '44363dfc8b544804432bb178f41a7f2e067954de31a6fc9b0f4d59ddf4d7e35c'


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_kalloc.py) ----
def edit(main_text, vid):
    """the arms over the pinned 07 file. Returns (text, restore map {07 line: line of its #else copy or itself}, active map
    {07 line: line compiled for SPARC in its place})."""
    assert vid in VIDS, vid
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '' and 'sparc' not in main_text and 'plan 92' not in main_text, 'anchors'
    assert L[60] == INC_ANCHOR and L.count(INC_ANCHOR) == 1 and all(L[k - 1] == v and L.count(v) == 1 for k, v in KF.items()), 'anchors'
    if vid == 'a01':
        groups = [(61, 0, [IF_INC, '#import <sys/types.h>', ENDIF])]
    else:
        groups = [(k, 1, [IF_CAST, v.replace('(caddr_t)', CAST[vid]), ELSE, v, ENDIF]) for k, v in KF.items()]
    N = list(L)
    for k, n, new in sorted(groups, reverse=True):
        N = N[:k - 1] + new + N[k - 1 + n:]
    t = '\n'.join(N)
    back, src = strip_arms(t, 'sparc', TAG)
    assert back == main_text
    restore = {k + 1: src[k] for k in range(len(src))}
    active = dict(restore)
    if vid != 'a01':
        for k in KF:
            active[k] = restore[k] - 2                 # the arm line two lines above its #else copy
            assert N[active[k] - 1] == KF[k].replace('(caddr_t)', CAST[vid])
    return t, restore, active


def expected_stderr(x86_err, active, vid):
    """the x86 control text with each warning moved to the line compiled in its place; a02 (vm_offset_t casts) has no warning."""
    s = x86_err.decode('latin1')
    assert re.findall(r'kalloc\.c:(\d+):', s) == ['317', '331'] and s.count('warning:') == 2 and 'error' not in s, s
    if vid == 'a02':
        return b''
    for k in WARN:
        s = s.replace('kalloc.c:%d:' % k, 'kalloc.c:%d:' % active[k])
    return s.encode('latin1')


def up8(n):
    return (n + 7) // 8 * 8


def symbol_gate(x86, new):
    """external text names = the ten original names = the x86 ones; every x86 non-text symbol present with the same kind, section,
    binding and value (section offset; plan 920.6: a COMMON size = the x86 size rounded up to 8, as 1467 of 1469 COMMON pairs over the
    221 objects); extra symbols only COMMON (architecture headers) or the five SPARC helper names undefined; no duplicate."""
    x86 = [(n, k, ss, e, up8(v) if k == 'COMMON' else v) for n, k, ss, e, v in x86]
    names = [n for n, *_ in new]
    text = sorted(n for n, k, ss, e, v in new if k == 'SECT' and ss == '__text' and e)
    xtext = sorted(n for n, k, ss, e, v in x86 if k == 'SECT' and ss == '__text' and e)
    nontext = lambda s: {(n, k, ss, e, v) for n, k, ss, e, v in s if not (k == 'SECT' and ss == '__text')}
    xs, ns = nontext(x86), nontext(new)
    extra = sorted(ns - xs)
    R = dict(text=text, text_ok=text == xtext == sorted(n for n, _ in ORIG_FUNCS), missing=sorted(xs - ns), extra=extra,
             local_text=sorted(n for n, k, ss, e, v in new if k == 'SECT' and ss == '__text' and not e), unique=len(names) == len(set(names)))
    R['ok'] = (R['text_ok'] and not R['missing'] and all(k == 'COMMON' or (k == 'UNDF' and n in MILLI and e and v == 0) for n, k, ss, e, v in extra)
               and not R['local_text'] and R['unique'])
    return R


def judge(run_ok, compiled, stderr_ok, symbols_ok, sections_text, l1, placements, text_places, functions, global_ok):
    none = dict(text_data_supported=False, bss_only_unverified=False, supported=False)
    if not run_ok or not global_ok:
        return dict(status='invalid', gates_ok=False, **none)
    if not compiled:
        return dict(status='compile failed', gates_ok=False, **none)
    if not (stderr_ok and symbols_ok):
        return dict(status='invalid', gates_ok=False, **none)
    tf = [f for f in functions if f['section'] == '__TEXT,__text']
    clean = all(not f['bytes'] and not f['refs_differ'] and not f['refs_unverified'] for f in functions)
    unv_ok = all(f['verdict'] == 'MATCH' or (f['verdict'] == 'MATCH_UNVERIFIED' and f['data_sections'].get('__DATA,__bss') not in (None, 'ok')
                                               and all(v == 'ok' for s, v in f['data_sections'].items() if s != '__DATA,__bss'))
                 for f in tf)
    td = (l1['reasons'] in ([], BSS_ONLY) and placements.get('__TEXT,__text') == hex(TEXT0) and sections_text == TEXT_LEN and text_places == TEXT_PLACES
          and [f['names'][0] for f in tf] == [n for n, _ in ORIG_FUNCS] and [f['range'][1] - f['range'][0] for f in tf] == [s for _, s in ORIG_FUNCS]
          and clean and unv_ok)
    sup = td and l1['verdict'] == 'OBJECT_MATCH' and not l1['reasons'] and all(f['verdict'] == 'MATCH' for f in functions)
    bss = td and not sup and l1['verdict'] == 'NOT_MATCH' and l1['reasons'] == BSS_ONLY
    return dict(status='supported' if sup else 'text and data supported, bss unverified' if bss else 'not supported', gates_ok=True,
                text_data_supported=td, bss_only_unverified=bss, supported=sup)


def section_names(dep, sname):
    """plan 920.6: L1 keys a function's data dependencies by object section number (l1_sparc.py:228/311); the judge reads names."""
    assert all(k in sname for k in dep), (dep, sname)
    return {sname[k]: v for k, v in sorted(dep.items())}


def choose(rows, global_ok):
    if not global_ok:
        return []
    return [v for v in CHOICE if rows.get(v, {}).get('text_data_supported')]


def sparc_command(out):
    """the SPARC compile line of kalloc.c from the G1X line; the same function must reproduce the 221 m3p815-cc lines and, with the
    plan 811 output name, the plan 811 diagnostic line."""
    g = [l.split() for l in open(W.G1X_CMD).read().split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    by = {w[w.index('-c') + 1]: w for w in g}
    s = [l for l in open(CMD815).read().split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    assert len(s) == 221
    for l in s:
        w = l.split()
        assert any(_try(by[w[w.index('-c') + 1]], d, w[w.index('-o') + 1]) == l for d in (False, True)), l[:80]
    d1 = [l for l in open(D1_CMD).read().split('\n') if l.startswith('RUN ') and ' -c src/src/kern/kalloc.c ' in l + ' ']
    assert len(d1) == 1 and W.sparc_line(by['src/src/kern/kalloc.c'], False, d1[0].split()[-1]) == d1[0]
    return W.sparc_line(by['src/src/kern/kalloc.c'], False, out)


def _try(w, d, out):
    try:
        return W.sparc_line(w, d, out)
    except AssertionError:
        return None


# ---- file parts ----
def cmd_stage():
    assert sha(MAIN) == MAIN_SHA
    bw = P.walk(BASE)
    assert bw[SRC] == MAIN_SHA
    for v in VIDS:
        assert not os.path.exists(STAGE % v), STAGE % v
    for v in VIDS:
        st = STAGE % v
        shutil.copytree(BASE, st, symlinks=False)
        p = os.path.join(st, SRC)
        n = edit(open(p, encoding='latin1').read(), v)[0]
        with open(p, 'w', encoding='latin1', newline='') as f:
            f.write(n)
        vw = P.walk(st)
        assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
        json.dump(dict(plan=920, vid=v, base=BASE, stage=st, changed={SRC: [bw[SRC], vw[SRC]]}), open(st + '.manifest.json', 'w'), indent=1)
        print('stage', st)


def cmd_cmd():
    for v in VIDS:
        line = sparc_command('stage/' + OUT % v)
        p = os.path.join('08_build/runs/tools', RID % v + '.cmd')
        assert not os.path.exists(p), p
        with open(p, 'w') as f:
            f.write('# plan 920 (%s): the kalloc.c line made from %s with m3_sparc_wide.sparc_line (kernel options)\n%s\nEXPECT %s\n' % (v, W.G1X_CMD, line, OUT % v))
        print(p)


def run_row(O, v, global_ok):
    import macho_obj
    rdir = os.path.join('08_build/runs', RID % v)
    st = STAGE % v
    r = collections.OrderedDict(vid=v, run=RID % v)
    stm = json.load(open(st + '.manifest.json'))
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = os.path.exists(os.path.join(rdir, 'DONE')) and open(os.path.join(rdir, 'DONE')).read().split()[:1] == [RID % v]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open('08_build/runs/m3p832-cc/tools.actual').read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == st
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    chk['stage_file'] = stm['plan'] == 920 and stm['vid'] == v and stm['changed'][SRC][1] == sha(os.path.join(st, SRC))
    chk['run_line'] = [l for l in open(os.path.join(rdir, 'run.cmd')).read().split('\n') if l.startswith('RUN ')] == [sparc_command('stage/' + OUT % v)]
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    logd = os.path.join(rdir, 'out' if pub else 'stage', '_log')
    status = open(os.path.join(logd, 'status')).read().split()
    r['status_line'] = status
    err = open(os.path.join(logd, '00.err'), 'rb').read()
    r['stderr'] = err.decode('latin1')
    compiled = pub and status == ['00', '0']
    if not compiled:
        chk['compile_failure_shape'] = (not pub and len(status) == 2 and status[0] == '00' and status[1] != '0')
    r['stage'] = dict(path=st, manifest_sha256=sha(st + '.manifest.json'), file_sha256=sha(os.path.join(st, SRC)))
    if not compiled:
        r['run_checks'] = chk
        r.update(judge(all(chk.values()), False, False, False, None, None, None, None, None, global_ok))
        return r
    p = os.path.join(rdir, 'out', OUT % v)
    r['object'] = [p, sha(p)]
    man = {}
    for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
        if l.strip():
            h, sz, rel = l.split(' ')
            assert rel not in man, ('duplicate manifest entries', rel)
            man[rel] = (h, int(sz))
    outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
    chk['output_manifest'] = (manifest_entry(rdir, 'stage/' + OUT % v) == (sha(p), os.path.getsize(p))
                              and sorted(x[len('stage/'):] for x in man) == [x for x in outset if x != 'run.json']
                              and all((sha(os.path.join(rdir, 'out', x[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', x[len('stage/'):]))) == man[x] for x in man))
    r['run_checks'] = chk
    run_ok = all(chk.values())
    active = edit(open(MAIN, encoding='latin1').read(), v)[2]
    r['warn_lines'] = [active[k] for k in WARN]
    r['stderr_as_expected'] = err == expected_stderr(open(X86_ERR, 'rb').read(), active, v)
    ob = macho_obj.parse(open(p, 'rb').read())
    r['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    sy = obj_symbols(ob)
    r['symbols'] = symbol_gate(obj_symbols(macho_obj.parse(open(X86_OBJ, 'rb').read())), sy)
    r['text_places'] = sorted((n, v_) for n, k, ss, e, v_ in sy if k == 'SECT' and ss == '__text')
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    r['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    r['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    sname = {s['index']: '%s,%s' % (s['segname'], s['sectname']) for s in ob['sections']}
    r['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']), data_sections=section_names(f['data_sections'], sname))
                      for f in c['functions']]
    tsz = [s[2] for s in r['sections'] if s[1] == '__text']
    r.update(judge(run_ok, True, r['stderr_as_expected'], r['symbols']['ok'], tsz[0] if tsz else None, r['l1'], r['placements'], r['text_places'], r['functions'], global_ok))
    if not r['text_data_supported']:
        fr = P.func_report(O, p, None)
        r['func_report'] = {n: dict(size=x['size'], extent=x['extent'], verdict=x['verdict'], status=x['status'], bytes=x['byte_differences'],
                                    refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for n, x in sorted(fr.items())}
    return r


def cmd_compare(out):
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['main_sha_ok'] = sha(MAIN) == MAIN_SHA
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    fp = [open(x).read() for x in FP920]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read()
    S['global_ok'] = S['main_sha_ok'] and S['image_sha_ok'] and S['fingerprints_ok']
    S['rows'] = [run_row(O, v, S['global_ok']) for v in VIDS]
    S['statuses'] = {r['vid']: r['status'] for r in S['rows']}
    S['supported'] = choose({r['vid']: r for r in S['rows']}, S['global_ok'])
    S['selected'] = S['supported'][0] if S['supported'] else None
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=920, amendment='920.6', first_comparison=dict(path=FIRST_CMP[0], sha256=sha(FIRST_CMP[0]), expected=FIRST_CMP[1], tool_sha256=TOOL_BEFORE_9206),
                   base=BASE, main_file=[MAIN, sha(MAIN)], x86_object=[X86_OBJ, sha(X86_OBJ)], x86_stderr=[X86_ERR, sha(X86_ERR)],
                   commands={x: sha(x) for x in (W.G1X_CMD, CMD815, D1_CMD)}, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   fingerprints={x: sha(x) for x in FP920 + (FP_BASE,)}, tag=TAG,
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_kalloc.py', 'm3_sparc_wide.py', 'm0_sparc_opt.py', 'm5_sparc_kfork.py', 'm5_sparc_vmkern.py',
                                                                  'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only; never compiled for SPARC before, so there is no SPARC control: the symbol gate uses the x86 object and the '
                          'original row, the stderr expectation the x86 log; probe stages only, 07 unchanged; STABS not judged; byte agreement does not '
                          'fix the original spelling; __bss is judged only by references here',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], statuses=S['statuses'], supported=S['supported'],
                          rows=[{k: r.get(k) for k in ('vid', 'status_line', 'warn_lines', 'stderr_as_expected', 'l1', 'placements', 'sections', 'func_report')}
                                for r in S['rows']]), indent=1))



# ---- plan 921 (D232): the a01 text in a SPARC overlay, one compile from m3p921-stage; __bss by the plan 825 method (D188) ----
ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p921-cc', '08_build/runs/tools/m3p921-stage', 'V921__L2_324__kalloc.o'
ADOPT_GATES = '08_build/artifacts/m3p921/gates/gates.json'
KEY = 'L2_324__kalloc.o'                                  # an M5 residue unit (plan 919), not one of the 221
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
OVL_SHA = 'fcafd6b59954b24ae407a5098ad89c2389195e5ad0b19aee285c7e109d4bce38'
DIFF = '06_reconstruction/evidence/sparc-kalloc.diff'
PROBE_RUN = RID % 'a01'
PROBE_OBJ = '08_build/runs/%s/out/%s' % (RID % 'a01', OUT % 'a01')
PROBE_REC = '09_validation/reconstruction/m5-sparc-kalloc-920-20261117.json'
ADOPT_REC = '09_validation/reconstruction/m5-sparc-kalloc-adopt-20261117.json'
TTY_ADOPT = '09_validation/reconstruction/m5-sparc-tty-adopt-20261116.json'
NEXTMACH = 'https://github.com/johnsonjh/NeXTMach.git f6bdb9c3268f0eadc545d41bcc0564453b17001e'
ADOPT_PLACES = {'__TEXT,__text': hex(TEXT0), '__DATA,__data': '0xf010faa8', '__DATA,__bss': '0xf012f570'}
BSS_CAND = ['0xf012f570', '0xf012f670']
RESIDUE = ('kern_xxx', 'mach_process', 'kalloc', 'ns_timer', 'vm_unix')


def bss_candidates921(others915, tty_summary, tty_key, cbi915, record_others):
    """the 28 earlier __bss candidates (lo, hi, object): the 27 of m5_sparc_tty2.bss_candidates915 (= the plan 915 record's
    bss_others) and tty from its record; asserted complete: 28, no duplicate key, the keys = the CBI set after plan 915."""
    assert len(others915) == 27 and tty_summary['classification'] == 'CODE+BSS_INFERRED'
    assert sorted(others915) == sorted((int(lo, 16), int(hi, 16), k) for lo, hi, k in record_others)
    others = list(others915) + [tuple(int(x, 16) for x in tty_summary['bss']['candidate']) + (tty_key,)]
    keys = [x[2] for x in others]
    assert len(others) == 28 and len(set(keys)) == 28 and set(keys) == set(cbi915) and not any('kalloc' in k for k in keys), (len(others), len(set(keys)))
    return others


def residue_921(classification, l1_verdict):
    """plan 921: the M5 residue ledger (plan 919, five units outside the 221): kalloc CODE+BSS_INFERRED when this record classifies it so
    (and its L1 verdict stays NOT_MATCH); the other four not compiled."""
    r = collections.OrderedDict((u, 'not compiled') for u in RESIDUE)
    if classification == 'CODE+BSS_INFERRED':
        assert l1_verdict == 'NOT_MATCH'
        r['kalloc'] = 'CODE+BSS_INFERRED'
    else:
        r['kalloc'] = 'compiled, not classified'
    return dict(units=r, counts=dict(collections.Counter(r.values())), total=len(r))


def provenance_row921(main_row, main_sha, ovl_sha):
    """plan 921.2: the expected seven fields of the overlay row, made from the 07 main row."""
    assert len(main_row) == 7 and main_row[0] == MAIN and main_row[1] == 'darwin01'
    return [OVL_FILE, 'darwin01',
            main_row[2] + ', through ' + MAIN + ' (SHA-256 ' + main_sha + '); inherited malloc family from NeXTMach ' + NEXTMACH
            + ' mk-108.1/kern/kalloc.c:332-376 (D013); the SPARC arm line #import <sys/types.h> from mk-108.1/kern/kalloc.c:31 (D013); D016, D089, D232',
            main_row[3] + '; mk-108.1/kern/kalloc.c:31 (#import <sys/types.h>)',
            main_row[4] + '; the SPARC arm (plan 921) adds only that NeXTMach line',
            None, PROBE_REC + '; ' + ADOPT_REC]


def provenance_ok921(rows, main_row, main_sha, ovl_sha):
    """exactly one overlay row of seven fields = provenance_row921 in every field but changes; the changes field begins with the plan 921
    (D232) date and holds the diff and ends with the overlay SHA."""
    if len(rows) != 1 or len(rows[0]) != 7:
        return False
    e = provenance_row921(main_row, main_sha, ovl_sha)
    r = rows[0]
    return (all(r[i] == e[i] for i in (0, 1, 2, 3, 4, 6)) and r[5].startswith('2026-11-17 plan 921 (D232): ')
            and ('diff ' + DIFF + '; file SHA-256 ' + ovl_sha) in r[5] and r[5].endswith(ovl_sha))


def cmd_adopt_cmd():
    line = sparc_command('stage/' + ADOPT_OUT)
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 921 (D232): the kalloc.c line made from %s with m3_sparc_wide.sparc_line (kernel options)\n%s\nEXPECT %s\n' % (W.G1X_CMD, line, ADOPT_OUT))
    print(p)


def cmd_adopt_compare(out):
    import macho_obj
    import zerofill_sparc as Z
    import m5_sparc_probe2 as Q
    import m5_sparc_minimon as MM
    import m5_sparc_nfsvn as N
    import m5_sparc_vfsbio as VB
    import m5_sparc_mclock as MC
    import m5_sparc_kproc as KP
    import m5_sparc_vnpager as VN
    import m5_sparc_vfs as VF
    import m5_sparc_tty2 as T2
    assert not os.path.exists(out), out
    O = P.OrigImg('sparc')
    rdir = os.path.join('08_build/runs', ADOPT_RUN)
    pdir = os.path.join('08_build/runs', PROBE_RUN)
    S = collections.OrderedDict()
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = os.path.exists(os.path.join(rdir, 'DONE')) and open(os.path.join(rdir, 'DONE')).read().split()[:1] == [ADOPT_RUN]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['tools'] = (open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
                    == open(os.path.join(pdir, 'tools.actual')).read() == open('08_build/runs/m3p832-cc/tools.actual').read())
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == ADOPT_STAGE
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    chk['status'] = os.path.isdir(os.path.join(rdir, 'out')) and open(os.path.join(rdir, 'out', '_log', 'status')).read().split() == ['00', '0']
    chk['run_line'] = [l for l in open(os.path.join(rdir, 'run.cmd')).read().split('\n') if l.startswith('RUN ')] == [sparc_command('stage/' + ADOPT_OUT)]
    p = os.path.join(rdir, 'out', ADOPT_OUT)
    man = {}
    for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
        if l.strip():
            h, sz, rel = l.split(' ')
            assert rel not in man, ('duplicate manifest entries', rel)
            man[rel] = (h, int(sz))
    outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
    chk['output_manifest'] = (man.get('stage/' + ADOPT_OUT) == (sha(p), os.path.getsize(p))
                              and sorted(r[len('stage/'):] for r in man) == [x for x in outset if x != 'run.json']
                              and all((sha(os.path.join(rdir, 'out', r[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', r[len('stage/'):]))) == man[r] for r in man))
    S['run_checks'] = chk
    S['run_ok'] = all(chk.values())
    err = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read()
    S['stderr_as_expected'] = (err == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read()
                               == expected_stderr(open(X86_ERR, 'rb').read(), edit(open(MAIN, encoding='latin1').read(), 'a01')[2], 'a01'))
    S['file_identical_to_plan920_a01_probe'] = sha(p) == sha(PROBE_OBJ)          # recorded, not required
    S['canon_sig_equal_to_plan920_a01_probe'] = P.canon(p) == P.canon(PROBE_OBJ) and P.obj_sig(p) == P.obj_sig(PROBE_OBJ)
    S['l1'] = Q.l1(O, p)
    S['l1_bss_only'] = S['l1']['reasons'] == BSS_ONLY and all(f[1] != 'DIFF' for f in S['l1']['not_match_functions'])
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    ob = macho_obj.parse(open(p, 'rb').read())
    sname = {s['index']: '%s,%s' % (s['segname'], s['sectname']) for s in ob['sections']}
    S['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']), data_sections=section_names(f['data_sections'], sname))
                      for f in c['functions']]
    sy = obj_symbols(ob)
    S['text_places'] = sorted((n, v_) for n, k, ss, e, v_ in sy if k == 'SECT' and ss == '__text')
    S['symbols'] = symbol_gate(obj_symbols(macho_obj.parse(open(X86_OBJ, 'rb').read())), sy)
    S['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    tsz = [s[2] for s in S['sections'] if s[1] == '__text']
    S['judge'] = judge(S['run_ok'], True, S['stderr_as_expected'], S['symbols']['ok'], tsz[0] if tsz else None, dict(verdict=S['l1']['verdict'], reasons=S['l1']['reasons']),
                       S['placements'], S['text_places'], S['functions'], True)
    sm = json.load(open(ADOPT_STAGE + '.manifest.json'))
    S['stage_plan'] = sm['plan']
    S['stage_precheck'] = [x['check'] for x in sm['precheck'] if x['ok']]
    S['stage_precheck_ok'] = len(sm['precheck']) == 3 and all(x['ok'] for x in sm['precheck'])
    S['stage_origin'] = {e_[0]: e_[1] for e_ in sm['files']}[SRC]
    S['stage_replaced_count'] = sm['replaced'].count(SRC)
    S['overlay_sha_ok'] = sha(OVL_FILE) == OVL_SHA
    G = json.load(open(ADOPT_GATES))
    S['gates_plan'] = G['plan']
    S['gates'] = {k: v['ok'] for k, v in G['gates'].items()}
    g915 = json.load(open('08_build/artifacts/m3p915/gates/gates.json'))['gates']
    pvl = open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n')
    prov = [l.split('\t') for l in pvl if l.startswith(OVL_FILE + '\t')]
    mrow = [l.split('\t') for l in pvl if l.startswith(MAIN + '\t')]
    S['provenance_ok'] = len(mrow) == 1 and provenance_ok921(prov, mrow[0], sha(MAIN), sha(OVL_FILE))
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    # bss: the plan 825 analysis of this object, then the overlap with the 28 earlier candidates (the plan 915 chain + tty)
    zr = Z.analyse(O, KEY, p)
    zf = json.load(open(MM.ZEROFILL))
    mrec = json.load(open(MC.MINIMON_ADOPT))['summary']
    nrec = json.load(open(VB.NFSVN_REC))['summary']
    crec = json.load(open(VN.MCLOCK_ADOPT))['summary']
    krec = json.load(open(VN.KPROC_ADOPT))['summary']
    vrec = json.load(open(VF.VNPAGER_ADOPT))['summary']
    frec = json.load(open(T2.VFS_ADOPT))['summary']
    trec = json.load(open(TTY_ADOPT))
    assert crec['classification'] == krec['classification'] == vrec['classification'] == frec['classification'] == trec['summary']['classification'] == 'CODE+BSS_INFERRED'
    cbi893 = VN.cbi_893(KP.cbi_884(MC.cbi_882(VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, nrec, N.KEY), crec, MC.KEY), krec, KP.KEY), vrec, VN.KEY)
    cbi901 = VF.cbi_901(cbi893, frec, VF.KEY)
    cbi915 = T2.cbi_915(cbi901, trec['summary'], T2.KEY)
    o915 = T2.bss_candidates915(VF.bss_candidates901(zf['objects'], mrec, MM.KEY, nrec, N.KEY, crec, MC.KEY, krec, KP.KEY, vrec, VN.KEY, cbi893, VF.KEY),
                                frec, VF.KEY, cbi901, T2.KEY)
    others = bss_candidates921(o915, trec['summary'], T2.KEY, cbi915, trec['bss_others'])
    over = MM.overlaps(zr['candidate'], others) if 'candidate' in zr else None
    bc = VF.bss_classify901(S['l1_bss_only'], zr['checks'], zr['problems'], over, zr['negative_check']['detected'], zr['records'])
    S['bss'] = dict(candidate=[hex(x) for x in zr.get('candidate', [])], references=zr['references'], kinds=zr['kinds'], checks=dict(bc['checks']),
                    overlapping=over, neighbours=[[hex(lo), hex(hi), n] for lo, hi, n in sorted(others)
                                                  if 'candidate' in zr and (hi == zr['candidate'][0] or lo == zr['candidate'][1])],
                    negative_check=zr['negative_check'], checks_ok=bc['checks_ok'], split_single=bc['split_single'], conclusion=bc['conclusion'])
    S['classification'] = bc['classification']
    # the 221 tally (unchanged by this plan) and the M5 residue ledger
    ch = T2.changes_915(frec['object_match']['changed'], json.load(open(T2.MLOADER_ADOPT))['summary']['object_match']['changed'],
                        json.load(open(T2.KMSG_ADOPT))['summary']['object_match']['changed'], json.load(open(T2.KEXIT_ADOPT))['summary']['object_match']['changed'],
                        json.load(open(T2.DLABEL_ADOPT))['summary']['object_match']['changed'], json.load(open(T2.VTRIP_ADOPT))['summary']['object_match']['changed'])
    assert trec['summary']['object_match']['changed'] == {}
    v = N.apply_changes(MM.verdicts_now(), ch + [trec['summary']['object_match']['changed']])
    assert len(v) == 221 and not any('kalloc' in k for k in v)
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    t221 = MM.tally(v, cbi915, res)
    S['tally221'] = dict(before=t221, after=t221, changed={})
    S['residue'] = residue_921(S['classification'], S['l1']['verdict'])
    S['expected'] = (S['run_ok'] and S['stderr_as_expected'] and S['canon_sig_equal_to_plan920_a01_probe']
                     and S['l1']['verdict'] == 'NOT_MATCH' and S['l1_bss_only'] and S['placements'] == ADOPT_PLACES and S['text_places'] == TEXT_PLACES
                     and S['symbols']['ok'] and S['symbols']['extra'] == [('.umul', 'UNDF', None, True, 0)]
                     and S['judge']['status'] == 'text and data supported, bss unverified'
                     and [f['names'][0] for f in S['functions']] == [n for n, _ in ORIG_FUNCS]
                     and S['stage_plan'] == 921 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE and S['stage_replaced_count'] == 1
                     and S['overlay_sha_ok'] and S['gates_plan'] == 921
                     and sorted(S['gates']) == sorted(list(g915) + ['sparc915']) and len(S['gates']) == 55 and all(S['gates'].values())
                     and S['provenance_ok'] and S['modifications_rows'] == 1 and len(ch) == 23
                     and S['bss']['conclusion'] == 'reference-inferred-single' and S['bss']['split_single'] and not S['bss']['negative_check']['detected']
                     and S['bss']['candidate'] == BSS_CAND and S['bss']['overlapping'] == [] and S['bss']['checks_ok']
                     and S['classification'] == 'CODE+BSS_INFERRED'
                     and t221 == dict(OBJECT_MATCH=189, CODE_BSS_INFERRED=28, L1_RESOLVED_MATCH=2, remaining=2, total=221)
                     and S['residue']['counts'] == {'not compiled': 4, 'CODE+BSS_INFERRED': 1})
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=921, decision='D232', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)}, diff={DIFF: sha(DIFF)},
                   objects=dict(adopted=[p, sha(p)], plan920_probe=[PROBE_OBJ, sha(PROBE_OBJ)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, bss_records=zr['records'], bss_others=[[hex(lo), hex(hi), n] for lo, hi, n in sorted(others)],
                   inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, VB.NFSVN_REC, MC.MINIMON_ADOPT, VN.MCLOCK_ADOPT, VN.KPROC_ADOPT,
                                                VF.VNPAGER_ADOPT, T2.VFS_ADOPT, T2.MLOADER_ADOPT, T2.KMSG_ADOPT, T2.KEXIT_ADOPT, T2.DLABEL_ADOPT, T2.VTRIP_ADOPT,
                                                TTY_ADOPT, PROBE_REC, X86_OBJ, X86_ERR, W.G1X_CMD, CMD815, D1_CMD)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_kalloc.py', 'stage_sparc.py', 'm3_sparc_wide.py', 'm5_sparc_tty2.py', 'm5_sparc_vfs.py',
                                                                  'm5_sparc_vnpager.py', 'm5_sparc_minimon.py', 'zerofill_sparc.py', 'm5_sparc_probe.py',
                                                                  'm5_sparc_probe2.py', 'l1_sparc.py', 'l1_compare.py', 'macho_obj.py')},
                   limits='SPARC only; kalloc is an M5 residue unit (plan 919), so the 221 tally is unchanged and a separate five-unit ledger is kept; '
                          '__bss by references (D188: one split HI22/LO10 reference, the negative check cannot detect); 07 main tree unchanged; '
                          'x86 and m68k not compiled (the gates show their stages unchanged); not proof of the original spelling',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: S[k] for k in ('run_ok', 'stderr_as_expected', 'canon_sig_equal_to_plan920_a01_probe', 'l1', 'placements', 'classification',
                                        'tally221', 'residue', 'expected')}, indent=1))
    print(json.dumps(S['bss'], indent=1))

if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'collect-fail-ok':
        sys.exit(0 if collect_fail_ok(open(a[1]).read()) else 1)
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    elif a == ['adopt-cmd']:
        cmd_adopt_cmd()
    elif len(a) == 2 and a[0] == 'adopt-compare':
        cmd_adopt_compare(a[1])
    else:
        sys.exit(__doc__)
