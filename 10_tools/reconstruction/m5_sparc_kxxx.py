#!/usr/bin/env python3
"""m5_sparc_kxxx.py -- plan 924 (M5-SPARC-106): first SPARC probe of bsd/kern/kern_xxx.c, which never compiled for SPARC
(RB_COMMAND is undeclared: the SDK bsd/sparc/reboot.h is empty publicly).  k01 (header form: the SDK copy + a KERNEL_PRIVATE
block with RB_COMMAND 0x00100000, the plan 132 form of the x86 bsd/i386/reboot.h) and k02 (source form: an #if sparc arm in
kern_xxx.c after #import <sys/reboot.h>).  The k01 header is also measured for impact: the 221 plan 815 compile lines plus the
kalloc (plan 921) and ns_timer (plan 923) lines are compiled from m3p923-stage (control c00) and from the k01 stage, pairwise.
07 unchanged; SPARC only; probe stages only.
  python3 10_tools/reconstruction/m5_sparc_kxxx.py stage | cmd | collect-fail-ok ID COLLECT_OUTPUT | compare RECORD.json
Plan 925 (D234): adopt-cmd | adopt-compare RECORD.json (the k01 header as the SPARC overlay bsd/sparc/reboot.h; run m3p925-cc recompiles the
223 cohort objects and kern_xxx from m3p925-stage; compared with the plan 924 c00 objects and the latest adopted objects).
"""
import sys, os, json, shutil, hashlib, collections, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m3_sparc_wide as W
import m5_sparc_vmimpact as VI
from m5_sparc_vmkern import strip_arms, obj_symbols

BASE = '08_build/runs/tools/m3p923-stage'
SRC = 'src/bsd/kern/kern_xxx.c'
MAIN = '07_kernel/' + SRC
MAIN_SHA = '023f40702a2d89939a05a25c79b2f8b26a09c640f902288c369a67d24230d7db'
MAIN_LINES = 461
HDR = 'src/bsd/sparc/reboot.h'
SDK_HDR = '08_build/artifacts/m0p792/sdk-sparc/bsd/sparc/reboot.h'
SDK_SHA = '8bb7e436e790f835a653862a6a2c77d1ee0a6e5f6abd28d565268685bb90db71'
X86_OBJ = '08_build/runs/s6ln-g1a/out/L2_138__kern_xxx.o'
X86_ERR = '08_build/runs/s6ln-g1a/out/_log/275.err'
D1_CMD = '08_build/runs/m3p811-d1/run.cmd'
CMD815 = '08_build/runs/tools/m3p815-cc.cmd'
CMD921 = '08_build/runs/tools/m3p921-cc.cmd'
CMD923 = '08_build/runs/tools/m3p923-cc.cmd'
COHORT = ((CMD815, 'V815__', 442, 221), (CMD921, 'V921__', 1, 1), (CMD923, 'V923__', 1, 1))
FP_BASE = '08_build/artifacts/m3p923/tools-post.txt'
FP924 = ('08_build/artifacts/m5p924/tools-pre.txt', '08_build/artifacts/m5p924/tools-post.txt')
TOOLS_REF = '08_build/runs/m3p832-cc/tools.actual'
IDS = ('c00', 'k01', 'k02')
VIDS = ('k01', 'k02')
CHOICE = ('k01', 'k02')
STAGE = '08_build/runs/tools/m5p924-%s-stage'
RID = 'm5p924-sparc-%s'
OUT = 'P924%s__L2_138__kern_xxx.o'
TAG = 'plan 924 (SPARC)'
BLOCK = ['#ifdef\tKERNEL_PRIVATE',
         '',
         '/*',
         ' * Authored for the reconstruction (%s; the plan 132 form of bsd/i386/reboot.h): the OPENSTEP 4.2' % TAG,
         ' * SDK copy above is the public form of this header.  Only flags whose value is proven by the original kernel',
         ' * bytes are restored here.',
         ' */',
         '#define RB_COMMAND\t0x00100000\t/* new boot command specified (name: SDK m68k reboot.h:23; SPARC original 0xf0013a78) */',
         '',
         '#endif\t/* KERNEL_PRIVATE */']
ARM = ['#if\tsparc\t/* %s: RB_COMMAND is not in the SPARC SDK header; value from the SPARC original 0xf0013a78 */' % TAG,
       '#define RB_COMMAND\t0x00100000\t/* name: SDK m68k reboot.h:23 */',
       '#endif\t/* %s */' % TAG]
ANCHOR83 = '#import <sys/reboot.h>'
TEXT0, TEXT_LEN = 0xf0013884, 584
ORIG_FUNCS = [('_gethostid', 32), ('_sethostid', 48), ('_gethostname', 76), ('_sethostname', 116), ('_getdomainname', 76),
              ('_setdomainname', 116), ('_reboot', 120)]
assert sum(s for _, s in ORIG_FUNCS) == TEXT_LEN
TEXT_PLACES = sorted((n, sum(s for _, s in ORIG_FUNCS[:i])) for i, (n, _) in enumerate(ORIG_FUNCS))
X86_UNDF = ['_active_u', '_boot', '_copyin', '_copyinstr', '_copyout', '_domainname', '_domainnamelen', '_hostid', '_hostname',
            '_hostnamelen', '_suser']
MILLI = ('.div', '.rem', '.udiv', '.umul', '.urem')     # plan 920.6: the only SPARC-only dot names over the 221
DEP_FILE = 'src/src/bsd/sparc/reboot.h'
FAIL_RE = (re.compile(r'command (\d+) exit [1-9][0-9]*$'), re.compile(r'EXPECT stage/(\S+) missing, empty or not Mach-O$'))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def shab(b):
    return hashlib.sha256(b).hexdigest()


# ---- pure parts (tested by test_m5_sparc_kxxx.py) ----
def header_text(sdk_text):
    """k01: the SDK copy lines 1-21, the KERNEL_PRIVATE block, the SDK lines 22-23 (the plan 132 form of bsd/i386/reboot.h)."""
    assert shab(sdk_text.encode('latin1')) == SDK_SHA, 'pinned SDK copy'
    S = sdk_text.split('\n')
    assert len(S) == 24 and S[-1] == '' and S[18] == ' * Empty file (publicly)' and S[22] == '#endif\t_BSD_SPARC_REBOOT_H_', 'anchors'
    assert S[20] == ' ' and S[21] == '' and 'RB_COMMAND\t0x' not in sdk_text and 'KERNEL_PRIVATE' not in sdk_text, 'anchors'
    t = '\n'.join(S[:21] + BLOCK + S[21:])
    assert header_back(t) == sdk_text
    return t


def header_back(text):
    """the header without the block (lines 22-31); the block must be there exactly."""
    L = text.split('\n')
    assert L[21:21 + len(BLOCK)] == BLOCK and text.count('KERNEL_PRIVATE') == 2 and text.count(TAG) == 1, 'block'
    return '\n'.join(L[:21] + L[21 + len(BLOCK):])


def edit_k02(main_text):
    """k02: the arm after line 83 (#import <sys/reboot.h>); strip_arms gives the 07 file back."""
    assert shab(main_text.encode('latin1')) == MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '' and L[82] == ANCHOR83 and L.count(ANCHOR83) == 1, 'anchors'
    assert 'sparc' not in main_text and 'plan 92' not in main_text and 'RB_COMMAND' in L[175], 'anchors'
    t = '\n'.join(L[:83] + ARM + L[83:])
    back, src = strip_arms(t, 'sparc', TAG)
    assert back == main_text and t.count(TAG) == 2
    return t


def cohort(texts):
    """(RUN lines, EXPECT lines) of the cohort, each renamed by a function later: texts = {cmd path: text}.  Returns the list of
    (cmd path, old prefix, RUN lines, EXPECT lines) with the counts checked."""
    out = []
    for p, old, nr, ne in COHORT:
        L = texts[p].split('\n')
        r = [l for l in L if l.startswith('RUN ')]
        e = [l for l in L if l.startswith('EXPECT ')]
        assert len(r) == nr and len(e) == ne and all(l.startswith(('RUN ', 'EXPECT ', '#')) or l == '' for l in L), p
        assert all(x.split()[1].startswith(old) for x in e), p
        assert sum(1 for x in r if ' -c ' in x) == ne and all(x.split()[-1] == 'stage/' + y.split()[1] for x, y in zip([x for x in r if ' -c ' in x], e)), p
        out.append((p, old, r, e))
    return out


def renamed(groups, prefix):
    """the cohort RUN and EXPECT lines with every output prefix replaced by prefix (m5_sparc_vmimpact.rename_cmd); other tokens
    unchanged (checked)."""
    runs, exps = [], []
    for p, old, r, e in groups:
        rr, n_o, n_e = VI.rename_cmd(r, prefix, old)
        ee, n_o2, n_e2 = VI.rename_cmd(e, prefix, old)
        assert n_o == len(e) and n_e == 0 and n_o2 == 0 and n_e2 == len(e)
        for a, b in zip(r, rr):
            wa, wb = a.split(), b.split()
            assert len(wa) == len(wb) and [x for i, x in enumerate(wa) if not (i > 0 and wa[i - 1] == '-o')] == \
                [x for i, x in enumerate(wb) if not (i > 0 and wb[i - 1] == '-o')], a[:80]
        runs += rr
        exps += ee
    return runs, exps


def kxxx_lines(g1x_line, vid):
    """the kern_xxx -M and compile lines (sparc_line of the G1X line, kernel options)."""
    c = W.sparc_line(g1x_line.split(), False, 'stage/' + OUT % vid)
    return [W.dep_line(c), c]


def command_lines(groups, g1x_line, rid_name):
    """RUN and EXPECT lines of one run."""
    if rid_name == 'c00':
        runs, exps = renamed(groups, 'P924c00__')
    elif rid_name == 'k01':
        runs, exps = renamed(groups, 'P924k01__')
        runs, exps = runs + kxxx_lines(g1x_line, 'k01'), exps + ['EXPECT ' + OUT % 'k01']
    else:
        assert rid_name == 'k02'
        runs, exps = kxxx_lines(g1x_line, 'k02'), ['EXPECT ' + OUT % 'k02']
    return runs, exps


def status_ok(status, n):
    """status lines [[index, rc], ...]: n lines, indices %02d 0..n-1 in order."""
    return len(status) == n and all(len(s) == 2 and s[0] == '%02d' % i for i, s in enumerate(status))


def impact(c_status, k_status, n_shared, c_logs, k_logs, pairs):
    """the k01 header impact over the shared commands (prefix of both runs) and the object pairs.
    c_logs/k_logs: {index: (err bytes, out bytes)}; pairs: [(name, file_equal, canon_equal, sig_equal)]."""
    R = collections.OrderedDict()
    R['shared_commands'] = n_shared
    R['shared_status_ok'] = (len(c_status) >= n_shared and len(k_status) >= n_shared and c_status[:n_shared] == k_status[:n_shared]
                             and all(s[1] == '0' for s in c_status[:n_shared]))
    R['logs_differ'] = sorted(i for i in range(n_shared) if c_logs.get(i) is None or k_logs.get(i) is None or c_logs[i] != k_logs[i])
    R['objects'] = len(pairs)
    R['file_identical'] = sum(1 for p in pairs if p[1])
    R['not_file_identical'] = sorted(p[0] for p in pairs if not p[1])
    R['executable_differs'] = sorted(p[0] for p in pairs if not (p[2] and p[3]))
    names = [p[0] for p in pairs]
    R['valid'] = R['shared_status_ok'] and len(names) == len(set(names))
    R['no_executable_impact'] = R['valid'] and not R['logs_differ'] and not R['executable_differs']
    R['file_identical_all'] = R['no_executable_impact'] and not R['not_file_identical']
    return R


def symbol_gate(x86, new):
    """external text = the seven original names = the x86 ones, at the original offsets; the eleven x86 undefined names external
    with value 0; extra only external undefined helpers (MILLI); nothing else (no COMMON, ABS, data, local text, local undefined);
    no duplicate."""
    xt = sorted(n for n, k, ss, e, v in x86 if k == 'SECT' and ss == '__text' and e)
    xu = sorted(n for n, k, ss, e, v in x86 if k == 'UNDF' and e and v == 0)
    names = [n for n, *_ in new]
    text = sorted((n, v) for n, k, ss, e, v in new if k == 'SECT' and ss == '__text' and e)
    undf = sorted(n for n, k, ss, e, v in new if k == 'UNDF' and e and v == 0)
    other = sorted((n, k, ss, e, v) for n, k, ss, e, v in new if not ((k == 'SECT' and ss == '__text' and e) or (k == 'UNDF' and e and v == 0)))
    R = dict(text=text, undefined=undf, other=other, extra_undefined=sorted(set(undf) - set(xu)), missing_undefined=sorted(set(xu) - set(undf)),
             unique=len(names) == len(set(names)))
    R['ok'] = (xt == sorted(n for n, _ in ORIG_FUNCS) and xu == X86_UNDF and text == TEXT_PLACES and not R['missing_undefined']
               and all(n in MILLI for n in R['extra_undefined']) and not other and R['unique'])
    return R


def judge(run_ok, compiled, dep_ok, stderr_ok, symbols_ok, sections, l1, placements, functions, global_ok):
    none = dict(supported=False)
    if not run_ok or not global_ok:
        return dict(status='invalid', gates_ok=False, **none)
    if not compiled:
        return dict(status='compile failed', gates_ok=False, **none)
    if not (dep_ok and stderr_ok and symbols_ok and sections == [['__TEXT', '__text', TEXT_LEN]]):
        return dict(status='invalid', gates_ok=False, **none)
    tf = [f for f in functions if f['section'] == '__TEXT,__text']
    sup = (l1['verdict'] == 'OBJECT_MATCH' and l1['reasons'] == [] and placements == {'__TEXT,__text': hex(TEXT0)}
           and len(functions) == len(tf) == len(ORIG_FUNCS)
           and [f['names'] for f in tf] == [[n] for n, _ in ORIG_FUNCS]
           and [list(f['range']) for f in tf] == [[sum(s for _, s in ORIG_FUNCS[:i]), sum(s for _, s in ORIG_FUNCS[:i + 1])] for i in range(len(ORIG_FUNCS))]
           and all(f['verdict'] == 'MATCH' and not f['bytes'] and not f['refs_differ'] and not f['refs_unverified'] for f in tf))
    return dict(status='supported' if sup else 'not supported', gates_ok=True, supported=sup)


def choose(rows, impact_ok, global_ok):
    """supported and eligible ones in CHOICE order; k01 is eligible only with no executable impact of its header."""
    if not global_ok:
        return []
    return [v for v in CHOICE if rows.get(v, {}).get('supported') and (v != 'k01' or impact_ok)]


def collect_fail_ok(text, index, out):
    """True when the kr_run collect output reports the failure of the command index alone (its exit and its missing EXPECT)."""
    L = [l.strip() for l in text.split('\n') if l.strip()]
    if not L or L[0] != 'COLLECT FAILED' or len(L) != 3:
        return False
    a, b = FAIL_RE[0].match(L[1]), FAIL_RE[1].match(L[2])
    return bool(a and b and a.group(1) == '%02d' % index and b.group(1) == out)


def kxxx_index(vid):
    """status index of the kern_xxx compile line (the -M line is the one before)."""
    return {'k01': sum(c[2] for c in COHORT) + 1, 'k02': 1}[vid]


# ---- file parts ----
def g1x_line():
    g = [l for l in open(W.G1X_CMD).read().split('\n') if l.startswith('RUN ') and ' -c src/src/bsd/kern/kern_xxx.c ' in l]
    assert len(g) == 1
    return g[0]


def checked_groups():
    """the cohort, after checking that sparc_line reproduces the 221 plan 815 compile lines and the plan 811 kern_xxx line."""
    g = [l.split() for l in open(W.G1X_CMD).read().split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    by = {w[w.index('-c') + 1]: w for w in g}
    s = [l for l in open(CMD815).read().split('\n') if l.startswith('RUN ') and ' -c ' in l and ' -M ' not in l]
    assert len(s) == 221
    for l in s:
        w = l.split()
        assert any(_try(by[w[w.index('-c') + 1]], d, w[w.index('-o') + 1]) == l for d in (False, True)), l[:80]
    d1 = [l for l in open(D1_CMD).read().split('\n') if l.startswith('RUN ') and ' -c src/src/bsd/kern/kern_xxx.c ' in l]
    assert len(d1) == 1 and W.sparc_line(g1x_line().split(), False, d1[0].split()[-1]) == d1[0]
    return cohort({p: open(p).read() for p, *_ in COHORT})


def _try(w, d, out):
    try:
        return W.sparc_line(w, d, out)
    except AssertionError:
        return None


def base_check():
    bm = json.load(open(BASE + '.manifest.json'))
    ent = {e[0]: e[2] for e in bm['files']}
    bw = P.walk(BASE)
    assert bw == ent, 'base stage differs from its manifest'
    assert bw[SRC] == MAIN_SHA and bw[HDR] == SDK_SHA and sha(MAIN) == MAIN_SHA and sha(SDK_HDR) == SDK_SHA
    return bw


def cmd_stage():
    bw = base_check()
    for v in VIDS:
        assert not os.path.exists(STAGE % v), STAGE % v
    for v in VIDS:
        st = STAGE % v
        shutil.copytree(BASE, st, symlinks=False)
        rel = HDR if v == 'k01' else SRC
        p = os.path.join(st, rel)
        n = header_text(open(p, encoding='latin1').read()) if v == 'k01' else edit_k02(open(p, encoding='latin1').read())
        os.chmod(p, 0o644)
        with open(p, 'w', encoding='latin1', newline='') as f:
            f.write(n)
        vw = P.walk(st)
        assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [rel]
        json.dump(dict(plan=924, vid=v, base=BASE, stage=st, changed={rel: [bw[rel], vw[rel]]}), open(st + '.manifest.json', 'w'), indent=1)
        print('stage', st)


def cmd_cmd():
    groups = checked_groups()
    for i in IDS:
        runs, exps = command_lines(groups, g1x_line(), i)
        p = os.path.join('08_build/runs/tools', RID % i + '.cmd')
        assert not os.path.exists(p), p
        with open(p, 'w') as f:
            f.write('# plan 924 (%s): %s\n' % (i, {'c00': 'control: the plan 815/921/923 lines from m3p923-stage, output names only renamed',
                                                   'k01': 'the same lines from the k01 header stage, then the kern_xxx -M and compile lines',
                                                   'k02': 'the kern_xxx -M and compile lines from the k02 source stage'}[i]))
            f.write('\n'.join(runs + exps) + '\n')
        print(p, len(runs), len(exps))


def stage_of(i):
    return BASE if i == 'c00' else STAGE % i


def run_checks(i, runs, exps):
    rdir = os.path.join('08_build/runs', RID % i)
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = os.path.exists(os.path.join(rdir, 'DONE')) and open(os.path.join(rdir, 'DONE')).read().split() == [RID % i, str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == stage_of(i)
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    if i != 'c00':
        stm = json.load(open(STAGE % i + '.manifest.json'))
        rel = HDR if i == 'k01' else SRC
        chk['stage_file'] = stm['plan'] == 924 and stm['vid'] == i and stm['changed'][rel][1] == sha(os.path.join(STAGE % i, rel))
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    logd = os.path.join(rdir, 'out' if pub else 'stage', '_log')
    status = [l.split() for l in open(os.path.join(logd, 'status')).read().splitlines()]
    chk['status_lines'] = status_ok(status, len(runs))
    return rdir, pub, logd, status, chk


def output_manifest_ok(rdir, names):
    man = {}
    for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
        if l.strip():
            h, sz, rel = l.split(' ')
            assert rel not in man, ('duplicate manifest entries', rel)
            man[rel] = (h, int(sz))
    outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
    return (all('stage/' + n in man for n in names) and sorted(x[len('stage/'):] for x in man) == [x for x in outset if x != 'run.json']
            and all((sha(os.path.join(rdir, 'out', x[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', x[len('stage/'):]))) == man[x] for x in man))


def logs(logd, n):
    return {k: (open(os.path.join(logd, '%02d.err' % k), 'rb').read(), open(os.path.join(logd, '%02d.out' % k), 'rb').read()) for k in range(n)}


def kxxx_row(O, v, runs, exps, global_ok):
    import macho_obj
    rdir, pub, logd, status, chk = run_checks(v, runs, exps)
    r = collections.OrderedDict(vid=v, run=RID % v)
    ix = kxxx_index(v)
    r['index'] = ix
    r['status_line'] = status[ix] if len(status) > ix else None
    L = logs(logd, len(status))
    r['dep_out'] = L[ix - 1][1].decode('latin1')
    r['dep_ok'] = status[ix - 1] == ['%02d' % (ix - 1), '0'] and L[ix - 1][0] == b'' and DEP_FILE in r['dep_out'].replace('\\', ' ').split()
    err = L[ix][0]
    r['stderr'] = err.decode('latin1')
    r['stderr_as_expected'] = err == open(X86_ERR, 'rb').read() == b''
    compiled = pub and r['status_line'] == ['%02d' % ix, '0']
    if not compiled:
        chk['compile_failure_shape'] = (not pub and r['status_line'] is not None and r['status_line'][1] != '0'
                                        and all(s[1] == '0' for k, s in enumerate(status) if k != ix))
    r['stage'] = dict(path=STAGE % v, manifest_sha256=sha(STAGE % v + '.manifest.json'),
                      file_sha256=sha(os.path.join(STAGE % v, HDR if v == 'k01' else SRC)))
    if not compiled:
        r['run_checks'] = chk
        r.update(judge(all(chk.values()), False, False, False, False, None, None, None, None, global_ok))
        return r, None
    p = os.path.join(rdir, 'out', OUT % v)
    r['object'] = [p, sha(p)]
    if v == 'k02':
        chk['output_manifest'] = output_manifest_ok(rdir, [OUT % v])
    r['run_checks'] = chk
    run_ok = all(chk.values())
    ob = macho_obj.parse(open(p, 'rb').read())
    r['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    r['symbols'] = symbol_gate(obj_symbols(macho_obj.parse(open(X86_OBJ, 'rb').read())), obj_symbols(ob))
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    r['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    r['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    r['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
    r.update(judge(run_ok, True, r['dep_ok'], r['stderr_as_expected'], r['symbols']['ok'], r['sections'], r['l1'], r['placements'], r['functions'], global_ok))
    if not r['supported']:
        fr = P.func_report(O, p, None)
        r['func_report'] = {n: dict(size=x['size'], extent=x['extent'], verdict=x['verdict'], status=x['status'], bytes=x['byte_differences'],
                                    refs_differ=x['refs_differ'], refs_unverified=len(x['refs_unverified'])) for n, x in sorted(fr.items())}
    return r, p


def impact_section(groups):
    rc, rk = command_lines(groups, g1x_line(), 'c00'), command_lines(groups, g1x_line(), 'k01')
    cdir, cpub, clogd, cst, cchk = run_checks('c00', rc[0], rc[1])
    kdir, kpub, klogd, kst, kchk = run_checks('k01', rk[0], rk[1])
    names_c = [e.split()[1] for e in rc[1]]
    names_k = [e.split()[1] for e in rk[1]][:-1]
    cchk['output_manifest'] = cpub and output_manifest_ok(cdir, names_c)
    if kpub:
        kchk['output_manifest'] = output_manifest_ok(kdir, names_k + [OUT % 'k01'])
    n = len(rc[0])
    pairs = []
    for a, b in zip(names_c, names_k):
        base = a[len('P924c00__'):]
        assert b == 'P924k01__' + base, (a, b)
        pa, pb = os.path.join(cdir, 'out' if cpub else 'stage', a), os.path.join(kdir, 'out' if kpub else 'stage', b)
        pairs.append((base, sha(pa) == sha(pb), P.canon(pa) == P.canon(pb), P.obj_sig(pa) == P.obj_sig(pb)))
    R = impact(cst, kst, n, logs(clogd, n), logs(klogd, n), pairs)
    R['c00_run_checks'] = cchk
    R['k01_run_checks'] = kchk
    R['c00_published'] = cpub
    R['valid'] = R['valid'] and all(cchk.values()) and cpub and all(kchk.values())
    R['no_executable_impact'] = R['no_executable_impact'] and R['valid']
    R['file_identical_all'] = R['file_identical_all'] and R['valid']
    return R


def cmd_compare(out):
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['main_sha_ok'] = sha(MAIN) == MAIN_SHA
    S['sdk_sha_ok'] = sha(SDK_HDR) == SDK_SHA
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    fp = [open(x).read() for x in FP924]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read()
    S['global_ok'] = S['main_sha_ok'] and S['sdk_sha_ok'] and S['image_sha_ok'] and S['fingerprints_ok']
    groups = checked_groups()
    S['impact'] = impact_section(groups)
    rows, objs = [], {}
    for v in VIDS:
        cl = command_lines(groups, g1x_line(), v)
        r, p = kxxx_row(O, v, cl[0], cl[1], S['global_ok'])
        rows.append(r)
        objs[v] = p
    S['rows'] = rows
    S['statuses'] = {r['vid']: r['status'] for r in rows}
    if objs['k01'] and objs['k02']:
        a, b = objs['k01'], objs['k02']
        S['k01_vs_k02'] = dict(file_equal=sha(a) == sha(b), canon_equal=P.canon(a) == P.canon(b), sig_equal=P.obj_sig(a) == P.obj_sig(b))
    S['supported'] = [r['vid'] for r in rows if r['supported']]
    S['eligible'] = choose({r['vid']: r for r in rows}, S['impact']['no_executable_impact'], S['global_ok'])
    S['selected'] = S['eligible'][0] if S['eligible'] else None
    here = os.path.dirname(os.path.abspath(__file__))
    files = [BASE + '.manifest.json'] + [STAGE % v + '.manifest.json' for v in VIDS] + [os.path.join(STAGE % 'k01', HDR), os.path.join(STAGE % 'k02', SRC)]
    files += [os.path.join('08_build/runs/tools', RID % i + '.cmd') for i in IDS] + [os.path.join('08_build/runs', RID % i, 'run.cmd') for i in IDS]
    files += [W.G1X_CMD, CMD815, CMD921, CMD923, D1_CMD, SDK_HDR, MAIN, X86_OBJ, X86_ERR, FP_BASE] + list(FP924)
    json.dump(dict(plan=924, base=BASE, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), tag=TAG, block=BLOCK, arm=ARM,
                   inputs={x: sha(x) for x in files},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_kxxx.py', 'm3_sparc_wide.py', 'm5_sparc_vmimpact.py', 'm5_sparc_vmkern.py',
                                                                  'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py',
                                                                  'l2_prefix_diff.py', 'm3_m68k_diag.py')},
                   limits='SPARC only; never compiled for SPARC before, so there is no SPARC control for kern_xxx: the symbol gate uses the x86 '
                          'object and the original row, the stderr expectation the x86 log (0 B); the k01 impact covers the 221 plan 815 objects and '
                          'kalloc and ns_timer (223), compile only (no link, no boot); probe stages only, 07 unchanged; STABS not judged for '
                          'support; byte agreement does not fix the original spelling or the header placement',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], impact={k: S['impact'][k] for k in ('valid', 'objects', 'file_identical', 'not_file_identical',
                                                                                          'executable_differs', 'logs_differ', 'no_executable_impact')},
                          statuses=S['statuses'], supported=S['supported'], eligible=S['eligible'], k01_vs_k02=S.get('k01_vs_k02'),
                          rows=[{k: r.get(k) for k in ('vid', 'status_line', 'dep_ok', 'stderr_as_expected', 'l1', 'placements', 'sections', 'func_report')}
                                for r in rows]), indent=1))


# ---- plan 925 (D234): the k01 header as the SPARC overlay bsd/sparc/reboot.h; 223 objects + kern_xxx recompiled from m3p925-stage ----
ADOPT_RUN, ADOPT_STAGE = 'm3p925-cc', '08_build/runs/tools/m3p925-stage'
ADOPT_PREFIX, PROBE_PREFIX = 'V925__', 'P924k01__'
ADOPT_GATES = '08_build/artifacts/m3p925/gates/gates.json'
GATES923 = '08_build/artifacts/m3p923/gates/gates.json'
FP925 = ('08_build/artifacts/m3p925/tools-pre.txt', '08_build/artifacts/m3p925/tools-post.txt')
OVL_FILE = '07_kernel/v183.34/sparc/' + HDR
OVL_SHA = '167a527dfb9d5f7ccba1693a80f8371309a05334502f10a2e658acff5d97407e'
DIFF = '06_reconstruction/evidence/sparc-reboot_h.diff'
PROBE_REC = '09_validation/reconstruction/m5-sparc-kxxx-924-20261117.json'
PROBE_REC_SHA = '74f3f195dad867b01f10a28e01847fa881421dec9b0aa70ac477e1fc2989907f'
ADOPT_REC = '09_validation/reconstruction/m5-sparc-kxxx-adopt-20261117.json'
NSTIMER_ADOPT = '09_validation/reconstruction/m5-sparc-nstimer-adopt-20261117.json'
K01_OBJ = ('08_build/runs/m5p924-sparc-k01/out/P924k01__L2_138__kern_xxx.o', 'b59966b8ffd0de5c5d2b2db1ba1f50be532a506a7297dce28e0199f4ca170d31')
KEY = 'L2_138__kern_xxx.o'                                  # an M5 residue unit (plan 919), not one of the 221
RESIDUE_KEYS = ('L2_324__kalloc.o', 'L2_338__ns_timer.o')   # compiled M5 residue units in the cohort (not of the 221)
LATEST_RUNS = ['m3p815-cc', 'm3p822-cc', 'm3p824-cc', 'm3p828-cc', 'm3p830-cc', 'm3p832-cc', 'm3p834-cc', 'm3p837-cc', 'm3p839-cc', 'm3p841-cc',
               'm3p846-cc', 'm3p848-cc', 'm3p850-cc', 'm3p853-cc', 'm3p855-cc', 'm3p857-cc', 'm3p859-cc', 'm3p861-cc', 'm3p863-cc', 'm3p865-cc',
               'm3p867-cc', 'm3p870-cc', 'm3p872-cc', 'm3p874-cc', 'm3p876-cc', 'm3p880-cc', 'm3p882-cc', 'm3p884-cc', 'm3p886-cc', 'm3p888-cc',
               'm3p893-cc', 'm3p896-cc', 'm3p899-cc', 'm3p901-cc', 'm3p904-cc', 'm3p906-cc', 'm3p908-cc', 'm3p910-cc', 'm3p912-cc', 'm3p915-cc',
               'm3p921-cc', 'm3p923-cc']                    # plan 925: the adoption runs, in plan order (frozen; plans 815-923)
assert len(LATEST_RUNS) == 42 and ADOPT_RUN not in LATEST_RUNS
SDK_PATH = '/NextDeveloper/Headers/bsd/sparc/reboot.h'
SDK_REC = '09_validation/reconstruction/s4c-nextdev-headers-20261002.json'
README = '07_kernel/v183.34/README.md'
README_SENT = (' `sparc/src/bsd/sparc/reboot.h` 는 SDK 사본(공개판은 빈 파일)에 `KERNEL_PRIVATE` 묶음으로 `RB_COMMAND 0x00100000` 을 더한 머리입니다'
               '(표지 `plan 925 (SPARC)` 하나, D234; 계획 924 `k01`, x86 `nextdev_private/bsd/i386/reboot.h` 의 계획 132 꼴; 값은 SPARC 원본 0xf0013a78). '
               'SPARC 스테이지에서 SDK 사본을 갈음하고, `kern_xxx.c` 는 07 본 파일 그대로 컴파일됩니다. 차이 `06_reconstruction/evidence/sparc-reboot_h.diff`, '
               '`--plan 925` 부터 스테이징됩니다.')
MOD_ROW = ('| 2026-11-17 | `v183.34/sparc/src/bsd/sparc/reboot.h` | SDK `/NextDeveloper/Headers/bsd/sparc/reboot.h` (OPENSTEP 4.2, empty publicly) | '
           'plan 925 (D234): new SPARC overlay header: the SDK text + an authored `KERNEL_PRIVATE` block with `RB_COMMAND 0x00100000` (the plan 132 form of '
           '`nextdev_private/bsd/i386/reboot.h`; value from the SPARC original 0xf0013a78, name from SDK m68k `reboot.h:23`; `RB_NOFP` not restored); one marker '
           'plan 925 (SPARC); replaces the SDK copy in the SPARC stage from `--plan 925`; `kern_xxx.c` unchanged | `06_reconstruction/evidence/sparc-reboot_h.diff` |')


def provenance_row925(ovl_sha):
    """the seven fields of the PROVENANCE row of the overlay header (the x86 row 250 form)."""
    return [OVL_FILE, 'nextdev-os42+authored',
            'OPENSTEP 4.2 real machine %s sha256 %s (%s); D234' % (SDK_PATH, SDK_SHA, SDK_REC), SDK_PATH,
            'license TBD (D017); no notice present in the SDK file',
            '2026-11-17 plan 925 (D234): SPARC overlay = the SDK text verbatim (lines 1-21 and 22-23) + an authored KERNEL_PRIVATE block of 10 lines '
            '(one marker plan 925 (SPARC); the plan 132 form of 07_kernel/nextdev_private/bsd/i386/reboot.h): RB_COMMAND 0x00100000 (value from the '
            'SPARC original 0xf0013a78 sethi 0x100000,%o0 / btst in _reboot; name from SDK bsd/m68k/reboot.h:23); RB_NOFP not restored (not proven '
            'for SPARC); replaces the SDK copy in the SPARC stage (OVLFROM, from plan 925); kern_xxx.c unchanged; diff ' + DIFF + '; file SHA-256 ' + ovl_sha,
            '02_plan/RECONSTRUCTION_PLAN.md 924, 925; ' + PROBE_REC + '; ' + ADOPT_REC]


def provenance_ok925(rows, ovl_sha):
    """exactly one row of seven fields for the overlay, equal to provenance_row925 field by field."""
    return len(rows) == 1 and rows[0] == provenance_row925(ovl_sha)


def latest_objects(runs, published):
    """{key: (run, object name)}: the adoption runs in order, a later run replacing an earlier object of the same key.
    published = {run: (ok, [object names])}; every run must be listed and ok, keys unique within a run."""
    out = {}
    assert list(published) == list(runs), 'run list'
    for r in runs:
        ok, names = published[r]
        assert ok, ('run not usable', r)
        keys = [n.split('__', 1)[1] for n in names]
        assert len(keys) == len(set(keys)), ('duplicate key', r)
        for n, k in zip(names, keys):
            out[k] = (r, n)
    return out


def adopt_lines(probe_runs, probe_exps):
    """the m3p925-cc RUN and EXPECT lines: the plan 924 k01 lines with the output prefix P924k01__ -> V925__ only."""
    rr, n_o, n_e = VI.rename_cmd(probe_runs, ADOPT_PREFIX, PROBE_PREFIX)
    ee, n_o2, n_e2 = VI.rename_cmd(probe_exps, ADOPT_PREFIX, PROBE_PREFIX)
    assert n_o == len(probe_exps) == n_e2 and n_e == 0 and n_o2 == 0
    for a, b in zip(probe_runs, rr):
        wa, wb = a.split(), b.split()
        assert len(wa) == len(wb) and sum(1 for x, y in zip(wa, wb) if x != y) == (1 if ' -c ' in a else 0), a[:80]
    return rr, ee


def gates_ok925(g925, g923):
    """the gate names = the plan 923 names + sparc923, every one ok."""
    return set(g925) == set(g923) | {'sparc923'} and 'sparc923' not in g923 and all(v['ok'] for v in g925.values())


def residue_925(kxxx_class):
    units = collections.OrderedDict([('kern_xxx', kxxx_class), ('mach_process', 'not compiled'), ('kalloc', 'CODE+BSS_INFERRED'),
                                     ('ns_timer', 'CODE+BSS_INFERRED'), ('vm_unix', 'not compiled')])
    return dict(units=units, counts=dict(collections.Counter(units.values())), total=5)


ACCEPT_KEYS = ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'tally221_ok', 'provenance_ok', 'modifications_ok', 'readme_ok',
               'decision_ok', 'diff_ok')


def accept925(S, K):
    """every gate of the summary true, kern_xxx supported and file-identical to the plan 924 k01 object (canon/sig equality alone is not enough)."""
    return bool(all(S.get(k) is True for k in ACCEPT_KEYS) and K.get('supported') is True and K['k01'].get('sha_ok') is True
                and K['k01'].get('file_equal') is True)


def cmd_adopt_cmd():
    groups = checked_groups()
    pr, pe = command_lines(groups, g1x_line(), 'k01')
    frozen = open(os.path.join('08_build/runs/tools', RID % 'k01' + '.cmd')).read().split('\n')
    assert [l for l in frozen if l.startswith('RUN ')] == pr and [l for l in frozen if l.startswith('EXPECT ')] == pe
    runs, exps = adopt_lines(pr, pe)
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 925 (D234): the plan 924 k01 lines (223 cohort objects + kern_xxx) with the output prefix P924k01__ -> V925__ only, from m3p925-stage\n')
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def published_runs():
    out = collections.OrderedDict()
    for r in LATEST_RUNS:
        d = os.path.join('08_build/runs', r)
        ok = (os.path.isdir(os.path.join(d, 'out')) and not os.path.exists(os.path.join(d, 'FAILED'))
              and open(os.path.join(d, 'DONE')).read().split()[:1] == [r])
        out[r] = (ok, sorted(f for f in os.listdir(os.path.join(d, 'out')) if f.endswith('.o')) if ok else [])
    return out


def cmd_adopt_compare(out):
    import macho_obj
    assert out.endswith('.json') and not os.path.exists(out), out
    import stage_sparc as SS
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['main_sha_ok'] = sha(MAIN) == MAIN_SHA
    S['sdk_sha_ok'] = sha(SDK_HDR) == SDK_SHA
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['overlay_ok'] = (sha(OVL_FILE) == OVL_SHA and open(OVL_FILE, 'rb').read() == SS.rb_build(open(SDK_HDR, encoding='latin1').read(), 925).encode('latin1')
                       and SS.rb_number_back(open(OVL_FILE, 'rb').read(), open(SDK_HDR, 'rb').read()) == open(os.path.join(STAGE % 'k01', HDR), 'rb').read())
    fp = [open(x).read() for x in FP925]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP924[1]).read()
    S['probe_record_ok'] = sha(PROBE_REC) == PROBE_REC_SHA
    S['global_ok'] = all(S[k] for k in ('main_sha_ok', 'sdk_sha_ok', 'image_sha_ok', 'overlay_ok', 'fingerprints_ok', 'probe_record_ok'))
    # stage and gates
    m = json.load(open(ADOPT_STAGE + '.manifest.json'))
    S['stage'] = dict(plan=m['plan'], files=len(m['files']), replaced=len(m['replaced']), added=len(m['added']), precheck=[x['check'] for x in m['precheck']],
                      precheck_ok=all(x['ok'] for x in m['precheck']) and len(m['precheck']) == 3, replaced_count=m['replaced'].count(HDR),
                      origin=[e[1] for e in m['files'] if e[0] == HDR], file_sha=[e[2] for e in m['files'] if e[0] == HDR], manifest_sha256=sha(ADOPT_STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 925 and S['stage']['precheck_ok'] and S['stage']['replaced_count'] == 1 and S['stage']['origin'] == [OVL_FILE]
                     and S['stage']['file_sha'] == [OVL_SHA] and sha(os.path.join(ADOPT_STAGE, HDR)) == OVL_SHA and P.walk(ADOPT_STAGE) == {e[0]: e[2] for e in m['files']})
    g = json.load(open(ADOPT_GATES))
    S['gates_plan'] = g['plan']
    S['gates'] = {k: v['ok'] for k, v in g['gates'].items()}
    S['gates_ok'] = g['plan'] == 925 and gates_ok925(g['gates'], json.load(open(GATES923))['gates'])
    # the run
    groups = checked_groups()
    pr, pe = command_lines(groups, g1x_line(), 'k01')
    runs, exps = adopt_lines(pr, pe)
    rdir = os.path.join('08_build/runs', ADOPT_RUN)
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [ADOPT_RUN, str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == ADOPT_STAGE
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')).read().split('\n')[1:-1] == runs + exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    logd = os.path.join(rdir, 'out', '_log')
    status = [l.split() for l in open(os.path.join(logd, 'status')).read().splitlines()] if pub else []
    chk['published'] = pub
    chk['status'] = status_ok(status, len(runs)) and all(s[1] == '0' for s in status)
    names = [e.split()[1] for e in exps]
    chk['output_manifest'] = pub and output_manifest_ok(rdir, names)
    S['run_checks'] = chk
    S['run_ok'] = all(chk.values())
    # the two baselines for the 223 cohort objects
    c_runs, c_exps = command_lines(groups, g1x_line(), 'c00')
    cdir = os.path.join('08_build/runs', RID % 'c00')
    cnames = [e.split()[1] for e in c_exps]
    lat = latest_objects(LATEST_RUNS, published_runs())
    keys = [n[len(ADOPT_PREFIX):] for n in names[:-1]]
    S['cohort_keys_ok'] = keys == [n[len('P924c00__'):] for n in cnames] and sorted(keys) == sorted(lat) and len(keys) == 223 and names[-1] == ADOPT_PREFIX + KEY
    rows = []
    for k, cn in zip(keys, cnames):
        p, q = os.path.join(rdir, 'out', ADOPT_PREFIX + k), os.path.join(cdir, 'out', cn)
        lr, ln = lat[k]
        lp = os.path.join('08_build/runs', lr, 'out', ln)
        rows.append(dict(key=k, object_sha256=sha(p), c00_equal=sha(p) == sha(q), latest=[lr, ln, sha(lp)], latest_equal=sha(p) == sha(lp)))
    n = len(c_runs)
    cl, al = logs(os.path.join(cdir, 'out', '_log'), n), logs(logd, n)
    cst = [l.split() for l in open(os.path.join(cdir, 'out', '_log', 'status')).read().splitlines()]
    S['cohort'] = dict(objects=len(rows), c00_file_identical=sum(r['c00_equal'] for r in rows), latest_file_identical=sum(r['latest_equal'] for r in rows),
                       not_identical=sorted(r['key'] for r in rows if not (r['c00_equal'] and r['latest_equal'])),
                       logs_differ=sorted(i for i in range(n) if cl[i] != al[i]), shared_status_equal=status[:n] == cst[:n] and len(cst) == n)
    S['cohort_ok'] = (S['cohort_keys_ok'] and S['run_ok'] and not S['cohort']['not_identical'] and not S['cohort']['logs_differ']
                      and S['cohort']['shared_status_equal'] and S['cohort']['objects'] == 223)
    S['latest_objects'] = {r['key']: r['latest'] for r in rows}
    # kern_xxx
    ix = len(runs) - 1
    p = os.path.join(rdir, 'out', ADOPT_PREFIX + KEY)
    K = collections.OrderedDict(object=[p, sha(p)], index=ix)
    LL = logs(logd, len(runs))
    K['dep_out'] = LL[ix - 1][1].decode('latin1')
    K['dep_ok'] = status[ix - 1] == ['%02d' % (ix - 1), '0'] and LL[ix - 1][0] == b'' and DEP_FILE in LL[ix - 1][1].decode('latin1').replace('\\', ' ').split()
    K['stderr_as_expected'] = LL[ix][0] == open(X86_ERR, 'rb').read() == b''
    ob = macho_obj.parse(open(p, 'rb').read())
    K['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    K['symbols'] = symbol_gate(obj_symbols(macho_obj.parse(open(X86_OBJ, 'rb').read())), obj_symbols(ob))
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    K['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    K['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    K['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
    K.update(judge(S['run_ok'], True, K['dep_ok'], K['stderr_as_expected'], K['symbols']['ok'], K['sections'], K['l1'], K['placements'], K['functions'], S['global_ok']))
    K['k01'] = dict(object=list(K01_OBJ), sha_ok=sha(K01_OBJ[0]) == K01_OBJ[1], file_equal=sha(p) == K01_OBJ[1],
                    canon_equal=P.canon(p) == P.canon(K01_OBJ[0]), sig_equal=P.obj_sig(p) == P.obj_sig(K01_OBJ[0]))
    S['kern_xxx'] = K
    S['classification'] = 'OBJECT_MATCH' if K['supported'] else 'not accepted'
    # the 221 tally (unchanged: its 221 objects are file-identical to the latest adopted objects) and the residue ledger
    ns = json.load(open(NSTIMER_ADOPT))['summary']
    t221 = ns['tally221']['after']
    S['tally221'] = dict(before=t221, after=t221, changed={}, basis='the 221 objects of this run = the latest adopted objects (file-identical)')
    S['tally221_ok'] = (t221 == dict(OBJECT_MATCH=189, CODE_BSS_INFERRED=28, L1_RESOLVED_MATCH=2, remaining=2, total=221) and S['cohort_ok']
                        and len([k for k in keys if k not in RESIDUE_KEYS]) == 221 and all(k in keys for k in RESIDUE_KEYS))
    S['residue'] = residue_925(S['classification'])
    # documents
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l]
    S['provenance_ok'] = provenance_ok925([r for r in prov if r[0] == OVL_FILE], OVL_SHA)
    md = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    S['modifications_rows'] = sum(1 for l in md if '`v183.34/sparc/src/bsd/sparc/reboot.h`' in l)
    S['modifications_ok'] = S['modifications_rows'] == 1 and MOD_ROW in md
    rm = open(README, encoding='utf-8').read().split('\n')
    S['readme_ok'] = rm[45].endswith(README_SENT) and rm[45].count('sparc/src/bsd/sparc/reboot.h') == 1 and len(rm) == 61
    dec = open('02_plan/DECISIONS.md', encoding='utf-8').read().split('\n')
    S['decision_ok'] = sum(1 for l in dec if l.startswith('| D234 | 사용자 확정 |')) == 1
    dd = open(DIFF, encoding='latin1').read()
    S['diff_ok'] = (sum(1 for x in dd.split('\n') if x.startswith('+') and not x.startswith('+++')) == 10
                    and sum(1 for x in dd.split('\n') if x.startswith('-') and not x.startswith('---')) == 0)
    S['expected'] = accept925(S, K)
    here = os.path.dirname(os.path.abspath(__file__))
    files = [ADOPT_STAGE + '.manifest.json', ADOPT_GATES, GATES923, os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd'), os.path.join(rdir, 'run.cmd'),
             os.path.join(rdir, 'output.manifest'), os.path.join('08_build/runs/tools', RID % 'k01' + '.cmd'), os.path.join('08_build/runs', RID % 'c00', 'output.manifest'),
             OVL_FILE, DIFF, SDK_HDR, MAIN, X86_OBJ, X86_ERR, PROBE_REC, NSTIMER_ADOPT, SDK_REC, '07_kernel/PROVENANCE.tsv', '07_kernel/MODIFICATIONS.md', README,
             '02_plan/DECISIONS.md', K01_OBJ[0], FP924[1]] + list(FP925) + [os.path.join('08_build/runs', r, 'output.manifest') for r in LATEST_RUNS]
    json.dump(dict(plan=925, decision='D234', run=ADOPT_RUN, stage=ADOPT_STAGE, overlay={OVL_FILE: OVL_SHA}, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   latest_runs=LATEST_RUNS, inputs={x: sha(x) for x in files},
                   tools={nm: sha(os.path.join(here, nm)) for nm in ('m5_sparc_kxxx.py', 'stage_sparc.py', 'm3_sparc_wide.py', 'm5_sparc_vmimpact.py', 'm5_sparc_vmkern.py',
                                                                     'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py',
                                                                     'l2_prefix_diff.py', 'm3_m68k_diag.py')},
                   limits='SPARC only, compile only (no link, no boot); the cohort is the 221 plan 815 objects + kalloc + ns_timer (223) and kern_xxx; the 221 '
                          'tally is carried from the plan 923 record because its objects are file-identical to the latest adopted objects; kern_xxx is an M5 '
                          'residue unit (plan 919), not one of the 221; byte agreement does not fix the original header placement or spelling',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: S[k] for k in ('global_ok', 'stage_ok', 'gates_ok', 'run_ok', 'cohort_ok', 'cohort', 'classification', 'tally221_ok', 'residue',
                                        'provenance_ok', 'modifications_ok', 'readme_ok', 'decision_ok', 'diff_ok', 'expected')}, indent=1))
    print(json.dumps({k: K[k] for k in ('status', 'supported', 'dep_ok', 'stderr_as_expected', 'l1', 'placements', 'sections', 'k01')}, indent=1))


def main():
    a = sys.argv[1:]
    if a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif len(a) == 3 and a[0] == 'collect-fail-ok':
        assert a[1] in VIDS
        sys.exit(0 if collect_fail_ok(open(a[2]).read(), kxxx_index(a[1]), OUT % a[1]) else 1)
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    elif a == ['adopt-cmd']:
        cmd_adopt_cmd()
    elif len(a) == 2 and a[0] == 'adopt-compare':
        cmd_adopt_compare(a[1])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
