#!/usr/bin/env python3
"""m5_sparc_nstimer.py -- plan 922 (M5-SPARC-104): first SPARC probe of kern/ns_timer.c, which never compiled for SPARC (the i386
divl inline asm of ns_div and ns_div_val, plan 811 diagnostic).  Three groups under '#if sparc' arms (marker plan 922 (SPARC)):
ns_div and ns_div_val as C 64-bit division (the SPARC original calls __udivdi3 and __umoddi3) and the ns_sleep priority
CALLOUT_PRI_SOFTINT1 (the SPARC original passes 1; the m68k overlay line, Darwin 0.1 kern/ns_timer.c:110).  Variants of the ns_div
body: a01 (Darwin 0.1 machdep/ppc/longlong.h llp_div_l: copy, quotient, remainder), a02 (remainder first), a03 (quotient in a
temporary).  The SPARC compile line is made from the x86 G1X line with m3_sparc_wide.sparc_line (checked to reproduce the 221
m3p815-cc lines and the plan 811 diagnostic line).  07 unchanged; SPARC only.
Plan 923 (D233): adopt-cmd writes the m3p923-cc line; adopt-compare judges the one compile of the SPARC overlay from m3p923-stage
(the a01 text with a notice block) and classifies __bss by the plan 825 method against the 29 earlier candidates.
  python3 10_tools/reconstruction/m5_sparc_nstimer.py stage | cmd | collect-fail-ok COLLECT_OUTPUT | compare RECORD.json
  python3 10_tools/reconstruction/m5_sparc_nstimer.py adopt-cmd | adopt-compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections, re, struct

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m3_sparc_wide as W
from m5_sparc_vmkern import strip_arms, obj_symbols
from m5_sparc_kfork import collect_fail_ok, manifest_entry
from m5_sparc_kalloc import up8, section_names

BASE = '08_build/runs/tools/m3p921-stage'
SRC = 'src/kern/ns_timer.c'
MAIN = '07_kernel/' + SRC
MAIN_SHA = 'b91a413306aa9c82a07cf2bb23a43d27a900d62f0195db398756a3b27e337303'
MAIN_LINES = 245
X86_OBJ = '08_build/runs/s6ln-g1a/out/L2_338__ns_timer.o'
X86_ERR = '08_build/runs/s6ln-g1a/out/_log/547.err'
D1_CMD = '08_build/runs/m3p811-d1/run.cmd'
CMD815 = '08_build/runs/tools/m3p815-cc.cmd'
FP_BASE = '08_build/artifacts/m3p921/tools-post.txt'
FP922 = ('08_build/artifacts/m5p922/tools-pre.txt', '08_build/artifacts/m5p922/tools-post.txt')
VIDS = ('a01', 'a02', 'a03')
CHOICE = ('a01', 'a03', 'a02')
STAGE = '08_build/runs/tools/m5p922-%s-stage'
RID = 'm5p922-sparc-%s'
OUT = 'P922%s__L2_338__ns_timer.o'
TAG = 'plan 922 (SPARC)'
DTAG = 'plan 922 (Darwin)'
IF_DIV = '#if\tsparc\t/* %s: the SPARC original divides with __udivdi3 and __umoddi3 */' % TAG
IF_VAL = '#if\tsparc\t/* %s: the SPARC original divides with __udivdi3 */' % TAG
IF_PRI = '#if\tsparc\t/* %s: CALLOUT_PRI_SOFTINT1 (the SPARC original passes 1) */' % TAG
ELSE, ENDIF = '#else\t/* %s */' % TAG, '#endif\t/* %s */' % TAG
DIV = (31, 51)                     # 07 ns_div
VAL = (136, 154)                   # 07 ns_div_val
PRI = 93                           # 07 ns_sleep ns_timeout line
ANCHOR = {31: 'static inline void', 32: 'ns_div(ll, divisor, remain)', 36: '{', 51: '}',
          136: 'static inline unsigned int', 137: 'ns_div_val(ll, divisor)', 140: '{', 154: '}',
          93: '\tns_timeout((func)wakeup, &delay, delay, 0);'}
PRI_LINE = '\tns_timeout((func)wakeup, &delay, delay, CALLOUT_PRI_SOFTINT1);\t/* %s: Darwin 0.1 kern/ns_timer.c:110 */' % DTAG
DIV_BODY = {
    'a01': ['\tunsigned long long\tcopy = *ll;\t/* %s: Darwin 0.1 machdep/ppc/longlong.h:46 */' % DTAG,
            '',
            '\t*ll = copy / divisor;\t/* %s: longlong.h:48 */' % DTAG,
            '\t*remain = (unsigned int) (copy % divisor);\t/* ' + DTAG + ': longlong.h:49 */'],
    'a02': ['\t*remain = *ll % divisor;',
            '\t*ll /= divisor;'],
    'a03': ['\tns_time_t\tquo = *ll / divisor;',
            '',
            '\t*remain = *ll % divisor;',
            '\t*ll = quo;'],
}
VAL_BODY = {'a01': ['\treturn (unsigned int) (ll / divisor);\t/* %s: Darwin 0.1 machdep/ppc/longlong.h:57 */' % DTAG],
            'a02': ['\treturn (unsigned int) (ll / divisor);'],
            'a03': ['\treturn (unsigned int) (ll / divisor);']}
TEXT0, TEXT_LEN = 0xf006e0e4, 1584
ORIG_FUNCS = [('_ns_hardclock_init', 64), ('_ns_timeout', 48), ('_ns_abstimeout', 32), ('_ns_untimeout', 24), ('_ns_sleep', 72),
              ('_ns_time_to_timeval', 104), ('_timeval_to_ns_time', 200), ('_ns_time_to_tsval', 88), ('_ticks_to_ns_time', 44),
              ('_sched_usec_elapsed', 100), ('_get_calendar_time_value', 120), ('_set_calendar_time_value', 364), ('_microtime', 184),
              ('_microboot', 28), ('_us_timeout', 44), ('_us_abstimeout', 44), ('_us_untimeout', 24)]
assert sum(s for _, s in ORIG_FUNCS) == TEXT_LEN and len(ORIG_FUNCS) == 17
TEXT_PLACES = sorted((n, sum(s for _, s in ORIG_FUNCS[:i])) for i, (n, _) in enumerate(ORIG_FUNCS))
SECTIONS = [('__TEXT', '__text', TEXT_LEN), ('__DATA', '__bss', 8), ('__DATA', '__data', 8)]   # plan 922.6: the order of the x86 control object
TEXT_RANGES = [[sum(s for _, s in ORIG_FUNCS[:i]), sum(s for _, s in ORIG_FUNCS[:i + 1])] for i in range(len(ORIG_FUNCS))]
FIRST_CMP = ('08_build/artifacts/m5p922/compare-before-922.6.json', '722b4c24d7c974027fb87d7ffeb000b08cebe74674e0d54da66d61f59fd594de')
TOOL_BEFORE_9226 = '4602522b0a8944086f7bfa0b8693494ef8ae661b295b6d202cca33ebef02e86a'
PLACES = {'__TEXT,__text': hex(TEXT0), '__DATA,__data': '0xf0110058', '__DATA,__bss': '0xf012f920'}
BSS_ONLY = ['__DATA,__bss: unverified']
BSS_FUNCS = ('_sched_usec_elapsed',)            # the one function that uses the __bss static last (plan 922.3)
LOCALS = {'_last': '__bss', '_last_time': '__data'}   # the only local names whose '.<number>' suffix is dropped (plan 922.5)
ADDED = ['.div', '__muldi3', '__udivdi3', '__umoddi3']   # the added undefined names (plan 922.3), all called by the original row


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_nstimer.py) ----
def edit(main_text, vid):
    """the three groups over the pinned 07 file. Returns (text, restore map {kept text line: source line}, active map {07 line:
    line compiled for SPARC in its place, outside the three groups})."""
    assert vid in VIDS, vid
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '' and 'sparc' not in main_text and 'plan 92' not in main_text, 'anchors'
    assert all(L[k - 1] == v for k, v in ANCHOR.items()) and L.count(ANCHOR[PRI]) == 1, 'anchors'
    div = L[DIV[0] - 1:36] + DIV_BODY[vid] + ['}']
    val = L[VAL[0] - 1:140] + VAL_BODY[vid] + ['}']
    groups = [(VAL[0], VAL[1] - VAL[0] + 1, [IF_VAL] + val + [ELSE] + L[VAL[0] - 1:VAL[1]] + [ENDIF]),
              (PRI, 1, [IF_PRI, PRI_LINE, ELSE, L[PRI - 1], ENDIF]),
              (DIV[0], DIV[1] - DIV[0] + 1, [IF_DIV] + div + [ELSE] + L[DIV[0] - 1:DIV[1]] + [ENDIF])]
    N = list(L)
    for k, n, new in groups:                      # highest first
        N = N[:k - 1] + new + N[k - 1 + n:]
    t = '\n'.join(N)
    back, src = strip_arms(t, 'sparc', TAG)
    assert back == main_text
    restore = {k + 1: src[k] for k in range(len(src))}
    inside = set(range(DIV[0], DIV[1] + 1)) | set(range(VAL[0], VAL[1] + 1)) | {PRI}
    active = {k: v for k, v in restore.items() if k not in inside}
    return t, restore, active


def expected_stderr(x86_err):
    """the x86 control log is empty; the SPARC compile is expected to be empty as well (plan 922.3)."""
    assert x86_err == b'', x86_err[:200]
    return b''


def norm_locals(syms):
    """drop the '.<number>' suffix of the two local statics only; (symbols, actual names); AssertionError on a name collision
    before or after."""
    names = [y[0] for y in syms]
    assert len(names) == len(set(names)), 'duplicate symbol names'
    out, actual = [], {}
    for n, k, ss, e, v in syms:
        m = re.match(r'^(_last|_last_time)\.(\d+)$', n)
        if m and not e and k == 'SECT':
            assert m.group(1) not in actual, ('two locals for', m.group(1))
            actual[m.group(1)] = n
            n = m.group(1)
        out.append((n, k, ss, e, v))
    nn = [y[0] for y in out]
    assert len(nn) == len(set(nn)), 'collision after dropping the suffix'
    return out, actual


def symbol_gate(x86, new, called):
    """plan 922.3/922.5: external text names = the 17 original names = the x86 ones; the non-text symbols (kind, section, binding,
    value) = the x86 ones (COMMON sizes rounded up to 8; the two local statics compared without their '.<number>' suffix) plus
    exactly ADDED as external zero-valued UNDF, each called by the original row (called: the names at the call targets there)."""
    R = dict(ok=False)
    try:
        xs_, xa = norm_locals(x86)
        ns_, na = norm_locals(new)
    except AssertionError as e:
        R['error'] = str(e)
        return R
    xs_ = [(n, k, ss, e, up8(v) if k == 'COMMON' else v) for n, k, ss, e, v in xs_]
    text = sorted(n for n, k, ss, e, v in ns_ if k == 'SECT' and ss == '__text' and e)
    xtext = sorted(n for n, k, ss, e, v in xs_ if k == 'SECT' and ss == '__text' and e)
    nontext = lambda s: {(n, k, ss, e, v) for n, k, ss, e, v in s if not (k == 'SECT' and ss == '__text')}
    xs, ns = nontext(xs_), nontext(ns_)
    want = {(n, 'UNDF', None, True, 0) for n in ADDED}
    R.update(text=text, text_ok=text == xtext == sorted(n for n, _ in ORIG_FUNCS), missing=sorted(xs - ns), extra=sorted(ns - xs),
             local_text=sorted(n for n, k, ss, e, v in ns_ if k == 'SECT' and ss == '__text' and not e),
             locals_x86=xa, locals_new=na, locals_ok=sorted(xa) == sorted(na) == sorted(LOCALS)
             and all((n, 'SECT', LOCALS[n], False, 0) in ns for n in LOCALS),
             added_called=sorted(n for n in ADDED if n in called))
    R['ok'] = (R['text_ok'] and not R['missing'] and set(R['extra']) == want and not R['local_text'] and R['locals_ok']
               and R['added_called'] == sorted(ADDED))
    return R


def judge(run_ok, compiled, stderr_ok, symbols_ok, sections, l1, placements, text_places, functions, global_ok):
    none = dict(text_data_supported=False, bss_only_unverified=False, supported=False)
    if not run_ok or not global_ok:
        return dict(status='invalid', gates_ok=False, **none)
    if not compiled:
        return dict(status='compile failed', gates_ok=False, **none)
    if not (stderr_ok and symbols_ok):
        return dict(status='invalid', gates_ok=False, **none)
    tf = [f for f in functions if f['section'] == '__TEXT,__text']
    clean = all(not f['bytes'] and not f['refs_differ'] and not f['refs_unverified'] for f in functions)
    # plan 922.6: MATCH needs every data dependency 'ok'; the __bss exception needs exactly 'unverified'
    unv_ok = all((f['verdict'] == 'MATCH' and all(v == 'ok' for v in f['data_sections'].values()))
                 or (f['verdict'] == 'MATCH_UNVERIFIED' and f['names'][0] in BSS_FUNCS
                     and f['data_sections'].get('__DATA,__bss') == 'unverified'
                     and all(v == 'ok' for s, v in f['data_sections'].items() if s != '__DATA,__bss'))
                 for f in tf)
    l1_ok = (l1['reasons'] == [] and l1['verdict'] == 'OBJECT_MATCH') or (l1['reasons'] == BSS_ONLY and l1['verdict'] == 'NOT_MATCH')   # plan 922.6
    td = (l1_ok and placements == PLACES and sections == SECTIONS and text_places == TEXT_PLACES
          and [f['names'][0] for f in tf] == [n for n, _ in ORIG_FUNCS] and [list(f['range']) for f in tf] == TEXT_RANGES   # plan 922.6: end points
          and clean and unv_ok)
    sup = td and l1['verdict'] == 'OBJECT_MATCH' and not l1['reasons'] and all(f['verdict'] == 'MATCH' for f in functions)
    bss = td and not sup and l1['verdict'] == 'NOT_MATCH' and l1['reasons'] == BSS_ONLY
    return dict(status='supported' if sup else 'text and data supported, bss unverified' if bss else 'not supported', gates_ok=True,
                text_data_supported=td, bss_only_unverified=bss, supported=sup)


def choose(rows, global_ok):
    if not global_ok:
        return []
    return [v for v in CHOICE if rows.get(v, {}).get('text_data_supported')]


def call_names(words, base, names_at):
    """the names at the targets of the SPARC call instructions (op 01) in words (big-endian 32-bit) starting at base."""
    out = set()
    for i in range(0, len(words), 4):
        w = struct.unpack('>I', words[i:i + 4])[0]
        if w >> 30 == 1:
            d = w & 0x3fffffff
            if d & 0x20000000:
                d -= 0x40000000
            out |= names_at.get((base + i + 4 * d) & 0xffffffff, set())
    return out


def sparc_command(out):
    """the SPARC compile line of ns_timer.c from the G1X line; the same function must reproduce the 221 m3p815-cc lines and, with
    the plan 811 output name, the plan 811 diagnostic line."""
    g = [l.split() for l in open(W.G1X_CMD).read().split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    by = {w[w.index('-c') + 1]: w for w in g}
    s = [l for l in open(CMD815).read().split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    assert len(s) == 221
    for l in s:
        w = l.split()
        assert any(_try(by[w[w.index('-c') + 1]], d, w[w.index('-o') + 1]) == l for d in (False, True)), l[:80]
    d1 = [l for l in open(D1_CMD).read().split('\n') if l.startswith('RUN ') and ' -c src/src/kern/ns_timer.c ' in l + ' ']
    assert len(d1) == 1 and W.sparc_line(by['src/src/kern/ns_timer.c'], False, d1[0].split()[-1]) == d1[0]
    return W.sparc_line(by['src/src/kern/ns_timer.c'], False, out)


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
        json.dump(dict(plan=922, vid=v, base=BASE, stage=st, changed={SRC: [bw[SRC], vw[SRC]]}), open(st + '.manifest.json', 'w'), indent=1)
        print('stage', st)


def cmd_cmd():
    for v in VIDS:
        line = sparc_command('stage/' + OUT % v)
        p = os.path.join('08_build/runs/tools', RID % v + '.cmd')
        assert not os.path.exists(p), p
        with open(p, 'w') as f:
            f.write('# plan 922 (%s): the ns_timer.c line made from %s with m3_sparc_wide.sparc_line (kernel options)\n%s\nEXPECT %s\n' % (v, W.G1X_CMD, line, OUT % v))
        print(p)


def original_calls(O):
    names_at = collections.defaultdict(set)
    for n, vs in O.img.sym.items():
        for a in vs:
            names_at[a].add(n)
    words = O.img.read(TEXT0, TEXT_LEN)
    assert words is not None and len(words) == TEXT_LEN
    return call_names(words, TEXT0, names_at)


def run_row(O, v, global_ok, called):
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
    chk['stage_file'] = stm['plan'] == 922 and stm['vid'] == v and stm['changed'][SRC][1] == sha(os.path.join(st, SRC))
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
    r['stderr_as_expected'] = err == expected_stderr(open(X86_ERR, 'rb').read())
    ob = macho_obj.parse(open(p, 'rb').read())
    r['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    sy = obj_symbols(ob)
    r['symbols'] = symbol_gate(obj_symbols(macho_obj.parse(open(X86_OBJ, 'rb').read())), sy, called)
    r['text_places'] = sorted((n, v_) for n, k, ss, e, v_ in sy if k == 'SECT' and ss == '__text')
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    r['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    r['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    sname = {s['index']: '%s,%s' % (s['segname'], s['sectname']) for s in ob['sections']}
    r['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']), data_sections=section_names(f['data_sections'], sname))
                      for f in c['functions']]
    r.update(judge(run_ok, True, r['stderr_as_expected'], r['symbols']['ok'], [tuple(x) for x in r['sections']], r['l1'], r['placements'],
                   r['text_places'], r['functions'], global_ok))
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
    fp = [open(x).read() for x in FP922]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read()
    S['global_ok'] = S['main_sha_ok'] and S['image_sha_ok'] and S['fingerprints_ok']
    called = original_calls(O)
    S['original_calls'] = sorted(called)
    S['rows'] = [run_row(O, v, S['global_ok'], called) for v in VIDS]
    S['statuses'] = {r['vid']: r['status'] for r in S['rows']}
    S['supported'] = choose({r['vid']: r for r in S['rows']}, S['global_ok'])
    S['selected'] = S['supported'][0] if S['supported'] else None
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=922, amendment='922.6', first_comparison=dict(path=FIRST_CMP[0], sha256=sha(FIRST_CMP[0]), expected=FIRST_CMP[1], tool_sha256=TOOL_BEFORE_9226),
                   base=dict(path=BASE, manifest_sha256=sha(BASE + '.manifest.json')), main_file=[MAIN, sha(MAIN)],
                   x86_object=[X86_OBJ, sha(X86_OBJ)], x86_stderr=[X86_ERR, sha(X86_ERR)],
                   commands={x: sha(x) for x in (W.G1X_CMD, CMD815, D1_CMD)}, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   fingerprints={x: sha(x) for x in FP922 + (FP_BASE,)}, tag=TAG, darwin_tag=DTAG,
                   references={x: sha(x) for x in ('01_resources/upstream/darwin01/kernel/machdep/ppc/longlong.h',
                                                   '01_resources/upstream/darwin01/kernel/kern/ns_timer.c')},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_nstimer.py', 'm5_sparc_kalloc.py', 'm3_sparc_wide.py', 'm0_sparc_opt.py',
                                                                  'm5_sparc_kfork.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                  'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only; never compiled for SPARC before, so there is no SPARC control: the symbol gate uses the x86 object and the '
                          'original row, the stderr expectation the empty x86 log; probe stages only, 07 unchanged; STABS not judged; byte agreement '
                          'does not fix the original spelling; __bss is judged only by references here; the probe files carry no Darwin notice '
                          '(plan 871 precedent; added on adoption)',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], statuses=S['statuses'], supported=S['supported'], original_calls=S['original_calls'],
                          rows=[{k: r.get(k) for k in ('vid', 'status_line', 'stderr_as_expected', 'l1', 'placements', 'sections', 'func_report')}
                                for r in S['rows']]), indent=1))
    for r in S['rows']:
        if 'symbols' in r:
            print(r['vid'], 'symbols', json.dumps(r['symbols']))


# ---- plan 923 (D233): the a01 text and a notice block in a SPARC overlay, one compile from m3p923-stage; __bss by the plan 825 method ----
ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p923-cc', '08_build/runs/tools/m3p923-stage', 'V923__L2_338__ns_timer.o'
ADOPT_GATES = '08_build/artifacts/m3p923/gates/gates.json'
FP923 = ('08_build/artifacts/m3p923/tools-pre.txt', '08_build/artifacts/m3p923/tools-post.txt')
FP923_BASE = FP922[1]
KEY = 'L2_338__ns_timer.o'                                # an M5 residue unit (plan 919), not one of the 221
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
OVL_SHA = 'b148d9d1e80b3740c9f8bf3504a99d37adebf926613ab94ba2f066f1fcc4a8ea'
DIFF = '06_reconstruction/evidence/sparc-ns_timer.diff'
PROBE_RUN = RID % 'a01'
PROBE_OBJ = '08_build/runs/%s/out/%s' % (RID % 'a01', OUT % 'a01')
PROBE_REC = '09_validation/reconstruction/m5-sparc-nstimer-922-20261117.json'
ADOPT_REC = '09_validation/reconstruction/m5-sparc-nstimer-adopt-20261117.json'
KALLOC_ADOPT = ('09_validation/reconstruction/m5-sparc-kalloc-adopt-20261117.json', '33bf0f45f6cc8702ae5bb779c9b3c5844b1fa2102d4f24f64f92c9c26d18ebb2')
KALLOC_KEY = 'L2_324__kalloc.o'
DARWIN = ('01_resources/upstream/darwin01/kernel/machdep/ppc/longlong.h', '01_resources/upstream/darwin01/kernel/kern/ns_timer.c')
KERNEL1 = '0c19349be454d7162f497b55a7735b443f5506694215e2f3f5f026b597a54a01'
BSS_CAND = ['0xf012f920', '0xf012f928']
RESIDUE = ('kern_xxx', 'mach_process', 'kalloc', 'ns_timer', 'vm_unix')


def bss_candidates923(others921, kalloc_summary, cbi915, kalloc_record_others):
    """plan 923: the 29 earlier __bss candidates (lo, hi, object): the 28 of m5_sparc_kalloc.bss_candidates921 (= the plan 921
    record's bss_others) and kalloc from that record; asserted complete: 29, no duplicate key, the keys = the CBI set of the 221
    after plan 915 plus kalloc, no ns_timer."""
    assert len(others921) == 28 and kalloc_summary['classification'] == 'CODE+BSS_INFERRED'
    assert sorted(others921) == sorted((int(lo, 16), int(hi, 16), k) for lo, hi, k in kalloc_record_others)
    others = list(others921) + [tuple(int(x, 16) for x in kalloc_summary['bss']['candidate']) + (KALLOC_KEY,)]
    keys = [x[2] for x in others]
    assert (len(others) == 29 and len(set(keys)) == 29 and set(keys) == set(cbi915) | {KALLOC_KEY} and len(cbi915) == 28
            and not any('ns_timer' in k for k in keys)), (len(others), len(set(keys)))
    return others


def residue_923(kalloc_classification, kalloc_l1, classification, l1_verdict):
    """plan 923: the M5 residue ledger (plan 919, five units outside the 221): kalloc as the plan 921 record classifies it (its L1
    verdict NOT_MATCH), ns_timer CODE+BSS_INFERRED when this record classifies it so (its L1 verdict NOT_MATCH); the other three not
    compiled."""
    r = collections.OrderedDict((u, 'not compiled') for u in RESIDUE)
    for u, c, l in (('kalloc', kalloc_classification, kalloc_l1), ('ns_timer', classification, l1_verdict)):
        if c == 'CODE+BSS_INFERRED':
            assert l == 'NOT_MATCH', (u, l)
            r[u] = 'CODE+BSS_INFERRED'
        else:
            r[u] = 'compiled, not classified'
    return dict(units=r, counts=dict(collections.Counter(r.values())), total=len(r))


def provenance_row923(main_row, main_sha, ovl_sha):
    """plan 923.2: the expected seven fields of the overlay row, made from the 07 main row (changes: None)."""
    assert len(main_row) == 7 and main_row[0] == MAIN and main_row[1] == 'authored'
    return [OVL_FILE, 'authored+darwin01',
            'D024, through ' + MAIN + ' (SHA-256 ' + main_sha + '); kernel-1.tar.gz sha256 ' + KERNEL1 + '; D061, D233',
            '07 main file (authored, D024); darwin01/kernel/machdep/ppc/longlong.h:46,48,49,57 (llp_div_l, ll_div_l); '
            'darwin01/kernel/kern/ns_timer.c:110 (one line)',
            'authored lines (D024); lines marked plan 923 (Darwin): Apple APSL 1.0 and the NeXT notices of the two Darwin files '
            '(longlong.h:28, ns_timer.c:25,27-29) (notice block in the file, as the SPARC kern_clock.c overlay of plan 872; '
            "07_kernel/LICENSES/APSL-1.0.txt); license judgement is the user's",
            None, PROBE_REC + '; ' + ADOPT_REC]


def provenance_ok923(rows, main_row, main_sha, ovl_sha):
    """exactly one overlay row of seven fields = provenance_row923 in every field but changes; the changes field begins with the plan 923
    (D233) date, names the three groups and the notice block, holds the diff and ends with the overlay SHA."""
    if len(rows) != 1 or len(rows[0]) != 7:
        return False
    e = provenance_row923(main_row, main_sha, ovl_sha)
    r = rows[0]
    return (all(r[i] == e[i] for i in (0, 1, 2, 3, 4, 6)) and r[5].startswith('2026-11-17 plan 923 (D233): ')
            and all(w in r[5] for w in ('llp_div_l', 'll_div_l', 'CALLOUT_PRI_SOFTINT1', 'notice block', 'longlong.h:1-23', 'longlong.h:28', 'ns_timer.c:25,27-29'))
            and ('diff ' + DIFF + '; file SHA-256 ' + ovl_sha) in r[5] and r[5].endswith(ovl_sha))


def cmd_adopt_cmd():
    line = sparc_command('stage/' + ADOPT_OUT)
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 923 (D233): the ns_timer.c line made from %s with m3_sparc_wide.sparc_line (kernel options)\n%s\nEXPECT %s\n' % (W.G1X_CMD, line, ADOPT_OUT))
    print(p)


def cmd_adopt_compare(out):
    import macho_obj
    import zerofill_sparc as Z
    import m5_sparc_minimon as MM
    import m5_sparc_nfsvn as N
    import m5_sparc_vfsbio as VB
    import m5_sparc_mclock as MC
    import m5_sparc_kproc as KP
    import m5_sparc_vnpager as VN
    import m5_sparc_vfs as VF
    import m5_sparc_tty2 as T2
    import m5_sparc_kalloc as KA
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    rdir = os.path.join('08_build/runs', ADOPT_RUN)
    pdir = os.path.join('08_build/runs', PROBE_RUN)
    S = collections.OrderedDict()
    S['main_sha_ok'] = sha(MAIN) == MAIN_SHA
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    fp = [open(x).read() for x in FP923]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP923_BASE).read()
    S['global_ok'] = S['main_sha_ok'] and S['image_sha_ok'] and S['fingerprints_ok']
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
    S['stderr_as_expected'] = err == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() == expected_stderr(open(X86_ERR, 'rb').read())
    S['file_identical_to_plan922_a01_probe'] = sha(p) == sha(PROBE_OBJ)          # recorded, not required (the notice block moves STABS lines)
    S['canon_sig_equal_to_plan922_a01_probe'] = P.canon(p) == P.canon(PROBE_OBJ) and P.obj_sig(p) == P.obj_sig(PROBE_OBJ)
    ob = macho_obj.parse(open(p, 'rb').read())
    S['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    sy = obj_symbols(ob)
    called = original_calls(O)
    S['original_calls'] = sorted(called)
    S['symbols'] = symbol_gate(obj_symbols(macho_obj.parse(open(X86_OBJ, 'rb').read())), sy, called)
    S['text_places'] = sorted((n, v_) for n, k, ss, e, v_ in sy if k == 'SECT' and ss == '__text')
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    S['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    sname = {s['index']: '%s,%s' % (s['segname'], s['sectname']) for s in ob['sections']}
    S['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']), data_sections=section_names(f['data_sections'], sname))
                      for f in c['functions']]
    S['l1_bss_only'] = (S['l1']['verdict'] == 'NOT_MATCH' and S['l1']['reasons'] == BSS_ONLY
                        and all(not f['bytes'] and not f['refs_differ'] for f in S['functions']))
    S['judge'] = judge(S['run_ok'], True, S['stderr_as_expected'], S['symbols']['ok'], [tuple(x) for x in S['sections']], S['l1'], S['placements'],
                       S['text_places'], S['functions'], S['global_ok'])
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
    g921 = json.load(open('08_build/artifacts/m3p921/gates/gates.json'))['gates']
    pvl = open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n')
    prov = [l.split('\t') for l in pvl if l.startswith(OVL_FILE + '\t')]
    mrow = [l.split('\t') for l in pvl if l.startswith(MAIN + '\t')]
    S['provenance_ok'] = len(mrow) == 1 and provenance_ok923(prov, mrow[0], sha(MAIN), sha(OVL_FILE))
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    # the plan 921 record, pinned
    S['kalloc_record_sha_ok'] = sha(KALLOC_ADOPT[0]) == KALLOC_ADOPT[1]
    assert S['kalloc_record_sha_ok'], 'the plan 921 record changed'
    krec921 = json.load(open(KALLOC_ADOPT[0]))
    ks = krec921['summary']
    S['kalloc_record_ok'] = (ks['expected'] is True and ks['classification'] == 'CODE+BSS_INFERRED' and ks['l1']['verdict'] == 'NOT_MATCH'
                             and ks['l1']['reasons'] == BSS_ONLY and ks['residue']['counts'] == {'not compiled': 4, 'CODE+BSS_INFERRED': 1}
                             and ks['tally221'] == dict(before=ks['tally221']['after'], after=dict(OBJECT_MATCH=189, CODE_BSS_INFERRED=28,
                                                        L1_RESOLVED_MATCH=2, remaining=2, total=221), changed={}))
    # bss: the plan 825 analysis of this object, then the overlap with the 29 earlier candidates (the plan 921 chain + kalloc)
    zr = Z.analyse(O, KEY, p)
    zf = json.load(open(MM.ZEROFILL))
    mrec = json.load(open(MC.MINIMON_ADOPT))['summary']
    nrec = json.load(open(VB.NFSVN_REC))['summary']
    crec = json.load(open(VN.MCLOCK_ADOPT))['summary']
    krec = json.load(open(VN.KPROC_ADOPT))['summary']
    vrec = json.load(open(VF.VNPAGER_ADOPT))['summary']
    frec = json.load(open(T2.VFS_ADOPT))['summary']
    trec = json.load(open(KA.TTY_ADOPT))
    assert crec['classification'] == krec['classification'] == vrec['classification'] == frec['classification'] == trec['summary']['classification'] == 'CODE+BSS_INFERRED'
    cbi893 = VN.cbi_893(KP.cbi_884(MC.cbi_882(VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, nrec, N.KEY), crec, MC.KEY), krec, KP.KEY), vrec, VN.KEY)
    cbi901 = VF.cbi_901(cbi893, frec, VF.KEY)
    cbi915 = T2.cbi_915(cbi901, trec['summary'], T2.KEY)
    o915 = T2.bss_candidates915(VF.bss_candidates901(zf['objects'], mrec, MM.KEY, nrec, N.KEY, crec, MC.KEY, krec, KP.KEY, vrec, VN.KEY, cbi893, VF.KEY),
                                frec, VF.KEY, cbi901, T2.KEY)
    o921 = KA.bss_candidates921(o915, trec['summary'], T2.KEY, cbi915, trec['bss_others'])
    others = bss_candidates923(o921, ks, cbi915, krec921['bss_others'])
    over = MM.overlaps(zr['candidate'], others) if 'candidate' in zr else None
    bc = VF.bss_classify901(S['l1_bss_only'], zr['checks'], zr['problems'], over, zr['negative_check']['detected'], zr['records'])
    S['bss'] = dict(candidate=[hex(x) for x in zr.get('candidate', [])], references=zr['references'], kinds=zr['kinds'], checks=dict(bc['checks']),
                    overlapping=over, neighbours=[[hex(lo), hex(hi), n] for lo, hi, n in sorted(others)
                                                  if 'candidate' in zr and (hi == zr['candidate'][0] or lo == zr['candidate'][1])],
                    negative_check=zr['negative_check'], checks_ok=bc['checks_ok'], split_single=bc['split_single'], conclusion=bc['conclusion'])
    S['classification'] = bc['classification']
    # the 221 tally (unchanged by this plan; the same chain as plan 921) and the M5 residue ledger
    ch = T2.changes_915(frec['object_match']['changed'], json.load(open(T2.MLOADER_ADOPT))['summary']['object_match']['changed'],
                        json.load(open(T2.KMSG_ADOPT))['summary']['object_match']['changed'], json.load(open(T2.KEXIT_ADOPT))['summary']['object_match']['changed'],
                        json.load(open(T2.DLABEL_ADOPT))['summary']['object_match']['changed'], json.load(open(T2.VTRIP_ADOPT))['summary']['object_match']['changed'])
    assert trec['summary']['object_match']['changed'] == {}
    v = N.apply_changes(MM.verdicts_now(), ch + [trec['summary']['object_match']['changed']])
    assert len(v) == 221 and not any('kalloc' in k or 'ns_timer' in k for k in v)
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    t221 = MM.tally(v, cbi915, res)
    S['tally221'] = dict(before=t221, after=t221, changed={})
    S['tally221_as_plan921'] = S['tally221'] == ks['tally221']
    S['residue'] = residue_923(ks['classification'], ks['l1']['verdict'], S['classification'], S['l1']['verdict'])
    S['expected'] = (S['global_ok'] and S['run_ok'] and S['stderr_as_expected'] and S['canon_sig_equal_to_plan922_a01_probe']
                     and S['l1_bss_only'] and S['placements'] == PLACES and S['text_places'] == TEXT_PLACES
                     and [tuple(x) for x in S['sections']] == SECTIONS
                     and S['symbols']['ok'] and S['judge']['status'] == 'text and data supported, bss unverified'
                     and [f['names'][0] for f in S['functions'] if f['section'] == '__TEXT,__text'] == [n for n, _ in ORIG_FUNCS]
                     and S['stage_plan'] == 923 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE and S['stage_replaced_count'] == 1
                     and S['overlay_sha_ok'] and S['gates_plan'] == 923
                     and sorted(S['gates']) == sorted(list(g921) + ['sparc921']) and len(S['gates']) == 56 and all(S['gates'].values())
                     and S['provenance_ok'] and S['modifications_rows'] == 1 and len(ch) == 23 and S['kalloc_record_ok']
                     and S['bss']['conclusion'] == 'reference-inferred' and not S['bss']['split_single'] and S['bss']['negative_check']['detected']
                     and S['bss']['candidate'] == BSS_CAND and S['bss']['overlapping'] == [] and S['bss']['checks_ok']
                     and S['classification'] == 'CODE+BSS_INFERRED'
                     and t221 == dict(OBJECT_MATCH=189, CODE_BSS_INFERRED=28, L1_RESOLVED_MATCH=2, remaining=2, total=221) and S['tally221_as_plan921']
                     and S['residue']['counts'] == {'not compiled': 3, 'CODE+BSS_INFERRED': 2})
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=923, decision='D233', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)}, diff={DIFF: sha(DIFF)},
                   objects=dict(adopted=[p, sha(p)], plan922_probe=[PROBE_OBJ, sha(PROBE_OBJ)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   fingerprints={x: sha(x) for x in FP923 + (FP923_BASE,)}, references={x: sha(x) for x in DARWIN},
                   gates=G, bss_records=zr['records'], bss_others=[[hex(lo), hex(hi), n] for lo, hi, n in sorted(others)],
                   inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, VB.NFSVN_REC, MC.MINIMON_ADOPT, VN.MCLOCK_ADOPT, VN.KPROC_ADOPT,
                                                VF.VNPAGER_ADOPT, T2.VFS_ADOPT, T2.MLOADER_ADOPT, T2.KMSG_ADOPT, T2.KEXIT_ADOPT, T2.DLABEL_ADOPT, T2.VTRIP_ADOPT,
                                                KA.TTY_ADOPT, KALLOC_ADOPT[0], PROBE_REC, X86_OBJ, X86_ERR, W.G1X_CMD, CMD815, D1_CMD)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_nstimer.py', 'm5_sparc_kalloc.py', 'stage_sparc.py', 'm3_sparc_wide.py', 'm5_sparc_tty2.py',
                                                                  'm5_sparc_vfs.py', 'm5_sparc_vnpager.py', 'm5_sparc_minimon.py', 'zerofill_sparc.py',
                                                                  'm5_sparc_probe.py', 'm5_sparc_probe2.py', 'l1_sparc.py', 'l1_compare.py', 'macho_obj.py')},
                   limits='SPARC only; ns_timer is an M5 residue unit (plan 919), so the 221 tally is unchanged and the five-unit ledger is kept; '
                          '__bss by references (plan 825 method: reference-inferred, the negative check detects a moved reference); 07 main tree unchanged; '
                          'x86 and m68k not compiled (the gates show their stages unchanged); not linked: the new undefined .div, __muldi3, __udivdi3 and '
                          '__umoddi3 are SPARC link obligations (the original calls them); the compile is evidence for this object only, not for a link or '
                          'a run; not proof of the original spelling',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: S[k] for k in ('global_ok', 'run_ok', 'stderr_as_expected', 'canon_sig_equal_to_plan922_a01_probe', 'l1', 'placements',
                                        'judge', 'classification', 'tally221', 'residue', 'expected')}, indent=1))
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
