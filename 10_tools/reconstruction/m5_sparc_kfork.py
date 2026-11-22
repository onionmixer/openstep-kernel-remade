#!/usr/bin/env python3
"""m5_sparc_kfork.py -- plan 894 (M5-SPARC-77): SPARC probe of bsd/kern/kern_fork.c where cloneproc, when insert_posix_proc
fails, increments mpid in place and branches to retry (the SPARC original has no branch back to newpid), under #if sparc.
Two variants, one stage and one run each (plan 821.8): f01 (the goto only), f02 (f01 and newpid: under an empty #if sparc arm).
The probe leaves 07 unchanged; SPARC only.
  python3 10_tools/reconstruction/m5_sparc_kfork.py stage            (08_build/runs/tools/m5p894-<vid>-stage)
  python3 10_tools/reconstruction/m5_sparc_kfork.py cmd              (08_build/runs/tools/m5p894-sparc-<vid>.cmd)
  python3 10_tools/reconstruction/m5_sparc_kfork.py collect-fail-ok COLLECT_OUTPUT   (exit 0 only for a compile failure alone)
  python3 10_tools/reconstruction/m5_sparc_kfork.py compare RECORD.json
Plan 895 (M5-SPARC-78): f01 (tag plan 895) and newproc calling alloc_posix_proc() before it reads u.u_procp: g01 (pp = ...;),
g02 (initialised declaration); same gates and judgement, the global gate also makes a row invalid.
  python3 10_tools/reconstruction/m5_sparc_kfork.py stage895 | cmd895 | compare895 RECORD.json
Plan 896 (D222): the g01 text is in 07_kernel/v183.34/sparc/src/bsd/kern/kern_fork.c (markers plan 896 (SPARC)); run m3p896-cc
compiles it once from m3p896-stage.
  python3 10_tools/reconstruction/m5_sparc_kfork.py adopt-cmd | adopt-compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
from m5_sparc_vmkern import strip_arms, obj_symbols

BASE = '08_build/runs/tools/m3p893-stage'
SRC = 'src/bsd/kern/kern_fork.c'
MAIN = '07_kernel/' + SRC
MAIN_SHA = 'a7ecd42c2ea19ceb93548f3b1d7cabd10ee07c163987348542df510b77905ecb'
MAIN_LINES = 524
OUT0 = 'V815__L2_145__kern_fork.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_145__kern_fork.o'
CTRL_SHA_FULL = '49ef854ffcd02399fcf8bd8016bf4a22d48d60c8465b54a059fddfcef7e3f1d4'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p832-cc/out/_log/294.err'
FP893 = '08_build/artifacts/m3p893/tools-post-m3p893-cc.txt'
FP894 = ('08_build/artifacts/m5p894/tools-pre.txt', '08_build/artifacts/m5p894/tools-post.txt')
VIDS = ('f01', 'f02')
STAGE = '08_build/runs/tools/m5p894-%s-stage'
RID = 'm5p894-sparc-%s'
OUT = 'P894%s__L2_145__kern_fork.o'
NEW_LINES = {'f01': 531, 'f02': 534}
TAG = 'plan 894 (SPARC)'
LABEL_LINE, LABEL = 233, 'newpid:'
POSIX_FROM = 268                       # 07 lines 268-272 as anchors; 270-271 go under #else
POSIX_ANCHOR = ['#if\tPOSIX_KERN', '\t/* plan 202 (authored; original 0x106a84-0x106a99) */', '\tif (!insert_posix_proc(pp, mpid))',
                '\t\tgoto newpid;', '#endif\tPOSIX_KERN']
ARCH_LINE = 516                        # the one m68k word of the 07 file (a plan 475 comment)
IF_GOTO = ('#if\tsparc\t/* plan 894 (SPARC): the SPARC original increments mpid here and branches to retry '
           '(no branch back to newpid) */')
ARM_GOTO = ['\tif (!insert_posix_proc(pp, mpid)) {', '\t\tmpid++;', '\t\tgoto retry;', '\t}']
IF_LABEL = '#if\tsparc\t/* plan 894 (SPARC): no newpid label in the SPARC original */'
ELSE, ENDIF = '#else\t/* plan 894 (SPARC) */', '#endif\t/* plan 894 (SPARC) */'
TEXT0, TEXT_LEN, DATA_LEN = 0xf000d6c0, 1900, 49
ORIG_FUNCS = [('_fork', 20), ('_vfork', 20), ('_fork1', 444), ('_newproc', 44), ('_cloneproc', 1064), ('_uzone_init', 92), ('_utask_free', 72),
              ('_uthread_free', 28), ('_uarea_init', 24), ('_uarea_zero', 24), ('_utask_zero', 28), ('_switch_unix_context', 40)]
LOCAL_RE = re.compile(r'_pidchecked\.\d+$')
DATA_ONLY = ['__DATA,__data: unverified']
COMPILE_FAIL_RE = (re.compile(r'command 00 exit [1-9][0-9]*$'), re.compile(r'EXPECT stage/\S+ missing, empty or not Mach-O$'))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_kfork.py) ----
def edit(main_text, vid):
    """f01: 07 lines 270-271 under #else of an #if sparc arm ARM_GOTO; f02: f01 and line 233 under #else of an empty #if sparc arm.
    Returns (text, {07 line: new line})."""
    assert vid in VIDS, vid
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '', 'lines'
    assert 'sparc' not in main_text and 'plan 89' not in main_text, 'already edited or arch word'
    assert [i + 1 for i, l in enumerate(L) if 'm68k' in l] == [ARCH_LINE], 'arch words'
    assert L[POSIX_FROM - 1:POSIX_FROM - 1 + len(POSIX_ANCHOR)] == POSIX_ANCHOR and L[LABEL_LINE - 1] == LABEL, 'anchors'
    assert [i + 1 for i, l in enumerate(L) if 'newpid' in l] == [LABEL_LINE, POSIX_FROM + 3], 'newpid places'
    head = L[:LABEL_LINE - 1] + ([IF_LABEL, ELSE, LABEL, ENDIF] if vid == 'f02' else [LABEL])
    N = (head + L[LABEL_LINE:POSIX_FROM + 1] + [IF_GOTO] + ARM_GOTO + [ELSE] + L[POSIX_FROM + 1:POSIX_FROM + 3] + [ENDIF]
         + L[POSIX_FROM + 3:])
    t = '\n'.join(N)
    assert len(N) == NEW_LINES[vid] + 1 and [l for l in N if 'm68k' in l] == [L[ARCH_LINE - 1]]
    assert [i for i, l in enumerate(N) if TAG in l] == [i for i, l in enumerate(N) if l.startswith('#if\tsparc') or l in (ELSE, ENDIF)]
    back, src = strip_arms(t, 'sparc', TAG)
    assert back == main_text
    return t, {k + 1: src[k] for k in range(len(src))}


def unedit(text):
    t, _ = strip_arms(text, 'sparc', TAG)
    assert TAG not in t and 'sparc' not in t
    return t


def symbol_gate(ctrl, new):
    """(non-STABS symbols, as obj_symbols gives them) external text names and binding as in the control; the non-external symbols
    exactly one _pidchecked.<n> (__data, offset 8) in both; no external data symbol; COMMON names, binding and sizes and undefined
    names and binding as in the control; no other kind or section; no duplicate names."""
    def pick(s):
        return dict(text_ext=sorted((n, e) for n, k, ss, e, v in s if k == 'SECT' and ss == '__text' and e),
                    local=sorted((n, k, ss, v) for n, k, ss, e, v in s if not e),
                    data_ext=sorted((n, v) for n, k, ss, e, v in s if k == 'SECT' and ss != '__text' and e),
                    common=sorted((n, e, v) for n, k, ss, e, v in s if k == 'COMMON'),
                    undefined=sorted((n, e) for n, k, ss, e, v in s if k == 'UNDF'),
                    other=sorted({(k, ss) for n, k, ss, e, v in s if k not in ('SECT', 'COMMON', 'UNDF') or (k == 'SECT' and ss not in ('__text', '__data'))}))
    R, C = pick(new), pick(ctrl)
    names = [n for n, *_ in new]

    def one_local(x):
        return len(x) == 1 and bool(LOCAL_RE.match(x[0][0])) and x[0][1:] == ('SECT', '__data', 8)
    R['ok'] = (R['text_ext'] == C['text_ext'] and one_local(R['local']) and one_local(C['local']) and R['data_ext'] == [] and C['data_ext'] == []
               and R['common'] == C['common'] and R['undefined'] == C['undefined'] and not R['other'] and not C['other']
               and len(names) == len(set(names)))
    return R


def manifest_entry(rdir, rel):
    """(sha, size) of the one output.manifest line for rel; None when absent; AssertionError when there are several."""
    hits = []
    with open(os.path.join(rdir, 'output.manifest')) as f:
        for l in f.read().split('\n'):
            x = l.split()
            if len(x) == 3 and x[2] == rel:
                hits.append((x[0], int(x[1])))
    assert len(hits) <= 1, ('duplicate manifest entries', rel)
    return hits[0] if hits else None


def collect_fail_ok(text):
    """True when the kr_run collect output reports a compile failure alone: 'COLLECT FAILED' and only failure lines of the
    command exit and the missing EXPECT object (both present)."""
    L = [l.strip() for l in text.split('\n') if l.strip()]
    if not L or L[0] != 'COLLECT FAILED':
        return False
    rest = L[1:]
    kinds = [next((j for j, r in enumerate(COMPILE_FAIL_RE) if r.match(l)), None) for l in rest]
    return None not in kinds and sorted(set(kinds)) == [0, 1]


def judge(run_ok, compiled, stderr_ok, symbols_ok, sections, l1, placements, function_sizes, functions, global_ok=True):
    """plan 894.2: status 'invalid' (a run or symbol gate false, or compile failed), else 'supported', 'text supported, data
    unverified' or 'not supported'.  Plan 895: a false global gate makes the row 'invalid' (plan 894 passes the default)."""
    if not run_ok or not global_ok:
        return dict(status='invalid', gates_ok=False, supported=False, text_supported_data_unverified=False)
    if not compiled:
        return dict(status='compile failed', gates_ok=False, supported=False, text_supported_data_unverified=False)
    gates = bool(stderr_ok and symbols_ok)
    if not gates:
        return dict(status='invalid', gates_ok=False, supported=False, text_supported_data_unverified=False)
    text = (sections == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN]] and placements.get('__TEXT,__text') == hex(TEXT0)
            and function_sizes == [list(x) for x in ORIG_FUNCS] and len(functions) == len(ORIG_FUNCS)
            and all(not f['bytes'] and not f['refs_differ'] for f in functions))
    sup = (text and l1['verdict'] == 'OBJECT_MATCH' and not l1['reasons'] and placements.get('__DATA,__data') is not None
           and all(f['verdict'] == 'MATCH' and not f['refs_unverified'] for f in functions))
    tdu = (text and not sup and l1['verdict'] == 'NOT_MATCH' and l1['reasons'] == DATA_ONLY and placements.get('__DATA,__data') is None)
    return dict(status='supported' if sup else 'text supported, data unverified' if tdu else 'not supported', gates_ok=True,
                supported=sup, text_supported_data_unverified=tdu)


def choose(statuses, global_ok, vids=VIDS):
    """plan 894.2: the first of vids (f01, f02) that is supported, else None; None when the global gate is false."""
    if not global_ok:
        return None
    for v in vids:
        if statuses.get(v) == 'supported':
            return v
    return None


# ---- file parts ----
def cmd_stage():
    assert sha(MAIN) == MAIN_SHA
    bw = P.walk(BASE)
    assert bw[SRC] == MAIN_SHA
    for v in VIDS:
        st = STAGE % v
        assert not os.path.exists(st), st
    for v in VIDS:
        st = STAGE % v
        shutil.copytree(BASE, st, symlinks=False)
        p = os.path.join(st, SRC)
        n, _ = edit(open(p, encoding='latin1').read(), v)
        with open(p, 'w', encoding='latin1', newline='') as f:
            f.write(n)
        vw = P.walk(st)
        assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
        json.dump(dict(plan=894, vid=v, base=BASE, stage=st, changed={SRC: [bw[SRC], vw[SRC]]}), open(st + '.manifest.json', 'w'), indent=1)
        print('stage', st)


def cmd_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    for v in VIDS:
        u = list(t)
        assert u[u.index('-o') + 1] == 'stage/' + OUT0
        u[u.index('-o') + 1] = 'stage/' + OUT % v
        p = os.path.join('08_build/runs/tools', RID % v + '.cmd')
        assert not os.path.exists(p), p
        with open(p, 'w') as f:
            f.write('# plan 894 (%s): the kern_fork.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (v, P.CMDS['sparc'], ' '.join(u), OUT % v))
        print(p)


def run_row(O, v, stage_t=STAGE, rid_t=RID, out_t=OUT, plan=894, global_ok=True):
    import macho_obj
    RID, STAGE, OUT = rid_t, stage_t, out_t                    # plan 895: the name forms of the plan (plan 894 defaults)
    rdir = os.path.join('08_build/runs', RID % v)
    st = STAGE % v
    r = collections.OrderedDict(vid=v, run=RID % v)
    stm = json.load(open(st + '.manifest.json'))
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = os.path.exists(os.path.join(rdir, 'DONE')) and open(os.path.join(rdir, 'DONE')).read().split()[:1] == [RID % v]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    ta = open(os.path.join(rdir, 'tools.actual')).read()
    chk['tools'] = ta == open(os.path.join(rdir, 'tools.expected')).read() == open(CTRL_TOOLS).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == st
    chk['stage_file'] = stm['plan'] == plan and stm['vid'] == v and stm['changed'][SRC][1] == sha(os.path.join(st, SRC))
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    logd = os.path.join(rdir, 'out' if pub else 'stage', '_log')
    status = open(os.path.join(logd, 'status')).read().split()
    r['status_line'] = status
    err = open(os.path.join(logd, '00.err'), 'rb').read()
    r['stderr'] = err.decode('latin1')
    compiled = pub and status == ['00', '0']
    if not compiled:
        chk['compile_failure_shape'] = (not pub and len(status) == 2 and status[0] == '00' and status[1] != '0')
    r['run_checks'] = chk
    run_ok = all(chk.values())
    r['stage'] = dict(path=st, manifest_sha256=sha(st + '.manifest.json'), file_sha256=sha(os.path.join(st, SRC)))
    cmdp = os.path.join('08_build/runs/tools', RID % v + '.cmd')
    r['command'] = [cmdp, sha(cmdp)]
    if not compiled:
        r.update(judge(run_ok, False, False, False, None, None, None, None, None, global_ok))
        return r
    p = os.path.join(rdir, 'out', OUT % v)
    r['object'] = [p, sha(p)]
    chk['output_manifest'] = manifest_entry(rdir, 'stage/' + OUT % v) == (sha(p), os.path.getsize(p))
    run_ok = all(chk.values())
    r['stderr_as_control'] = err == open(CTRL_ERR, 'rb').read()
    ob, cb = macho_obj.parse(open(p, 'rb').read()), macho_obj.parse(open(CTRL, 'rb').read())
    r['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    r['symbols'] = symbol_gate(obj_symbols(cb), obj_symbols(ob))
    _, _, fs = P.functions(p)
    r['function_sizes'] = [[n[0], h - l] for n, l, h in fs]
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    r['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    r['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    r['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']), data_sections=f['data_sections']) for f in c['functions']]
    r.update(judge(run_ok, True, r['stderr_as_control'], r['symbols']['ok'], r['sections'], r['l1'], r['placements'], r['function_sizes'], r['functions'],
                   global_ok))
    return r


def cmd_compare(out):
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['control_sha_ok'] = sha(CTRL) == CTRL_SHA_FULL
    S['main_sha_ok'] = sha(MAIN) == MAIN_SHA
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    fp = [open(x).read() for x in FP894]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP893).read()
    S['global_ok'] = S['control_sha_ok'] and S['main_sha_ok'] and S['image_sha_ok'] and S['fingerprints_ok']
    S['rows'] = [run_row(O, v) for v in VIDS]
    S['statuses'] = {r['vid']: r['status'] for r in S['rows']}
    S['chosen'] = choose(S['statuses'], S['global_ok'])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=894, base=BASE, main_file=[MAIN, sha(MAIN)], control=[CTRL, sha(CTRL)], control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), fingerprints={x: sha(x) for x in FP894 + (FP893,)},
                   tag=TAG, arms=dict(goto=[IF_GOTO] + ARM_GOTO, label=[IF_LABEL]),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_kfork.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py',
                                                                  'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only (m68k and x86 compile the 07 main file); probe stages only, 07 unchanged; the control is not recompiled '
                          '(same base file, same tools); STABS not judged; the #if sparc arms are inferred from the bytes; byte agreement is '
                          'not proof of the original source (braces, the newpid label)',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], fingerprints_ok=S['fingerprints_ok'], statuses=S['statuses'], chosen=S['chosen'],
                          rows=[{k: r.get(k) for k in ('vid', 'status_line', 'run_checks', 'stderr_as_control', 'sections', 'l1', 'placements', 'function_sizes')}
                                for r in S['rows']]), indent=1))


# ---- plan 895 (M5-SPARC-78): f01 and newproc calling alloc_posix_proc before it reads u.u_procp ----
VIDS895 = ('g01', 'g02')
STAGE895 = '08_build/runs/tools/m5p895-%s-stage'
RID895 = 'm5p895-sparc-%s'
OUT895 = 'P895%s__L2_145__kern_fork.o'
NEW_LINES895 = {'g01': 538, 'g02': 537}
TAG895 = 'plan 895 (SPARC)'
FP895 = ('08_build/artifacts/m5p895/tools-pre.txt', '08_build/artifacts/m5p895/tools-post.txt')
NEWPROC_FROM = 192                     # 07 lines 192-200 as anchors; 196 goes under #else
NEWPROC_ANCHOR = ['thread_t newproc(isvfork)', '\tint isvfork;', '{', '#if\tPOSIX_KERN',
                  '\treturn (cloneproc(u.u_procp, isvfork, alloc_posix_proc()));\t/* plan 202 */', '#else\tPOSIX_KERN',
                  '\treturn (cloneproc(u.u_procp, isvfork));', '#endif\tPOSIX_KERN', '}']
IF_NEWPROC = '#if\tsparc\t/* plan 895 (SPARC): the SPARC original calls alloc_posix_proc before it reads u.u_procp */'
ARM_NEWPROC = {'g01': ['\tstruct posix_proc *pp;', '', '\tpp = alloc_posix_proc();', '\treturn (cloneproc(u.u_procp, isvfork, pp));'],
               'g02': ['\tstruct posix_proc *pp = alloc_posix_proc();', '', '\treturn (cloneproc(u.u_procp, isvfork, pp));']}
IF_GOTO895 = IF_GOTO.replace(TAG, TAG895)
ELSE895, ENDIF895 = ELSE.replace(TAG, TAG895), ENDIF.replace(TAG, TAG895)


def edit895(main_text, vid):
    """g01/g02: the 07 text with line 196 under #else of an #if sparc arm ARM_NEWPROC[vid] and 07 lines 270-271 under #else of
    the f01 arm (tag plan 895). Returns (text, {07 line: new line})."""
    assert vid in VIDS895, vid
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '', 'lines'
    assert 'sparc' not in main_text and 'plan 89' not in main_text, 'already edited or arch word'
    assert [i + 1 for i, l in enumerate(L) if 'm68k' in l] == [ARCH_LINE], 'arch words'
    assert L[NEWPROC_FROM - 1:NEWPROC_FROM - 1 + len(NEWPROC_ANCHOR)] == NEWPROC_ANCHOR, 'newproc anchor'
    assert L[POSIX_FROM - 1:POSIX_FROM - 1 + len(POSIX_ANCHOR)] == POSIX_ANCHOR and L[LABEL_LINE - 1] == LABEL, 'anchors'
    assert [i + 1 for i, l in enumerate(L) if 'newpid' in l] == [LABEL_LINE, POSIX_FROM + 3], 'newpid places'
    assert [i + 1 for i, l in enumerate(L) if 'alloc_posix_proc' in l] == [92, 117, 196], 'alloc_posix_proc places'
    N = (L[:195] + [IF_NEWPROC] + ARM_NEWPROC[vid] + [ELSE895, L[195], ENDIF895] + L[196:POSIX_FROM + 1]
         + [IF_GOTO895] + ARM_GOTO + [ELSE895] + L[POSIX_FROM + 1:POSIX_FROM + 3] + [ENDIF895] + L[POSIX_FROM + 3:])
    t = '\n'.join(N)
    assert len(N) == NEW_LINES895[vid] + 1 and [l for l in N if 'm68k' in l] == [L[ARCH_LINE - 1]] and TAG not in t
    assert [i for i, l in enumerate(N) if TAG895 in l] == [i for i, l in enumerate(N) if l.startswith('#if\tsparc') or l in (ELSE895, ENDIF895)]
    back, src = strip_arms(t, 'sparc', TAG895)
    assert back == main_text
    return t, {k + 1: src[k] for k in range(len(src))}


def unedit895(text):
    t, _ = strip_arms(text, 'sparc', TAG895)
    assert TAG895 not in t and 'sparc' not in t
    return t


def cmd_stage895():
    assert sha(MAIN) == MAIN_SHA
    bw = P.walk(BASE)
    assert bw[SRC] == MAIN_SHA
    for v in VIDS895:
        assert not os.path.exists(STAGE895 % v), STAGE895 % v
    for v in VIDS895:
        st = STAGE895 % v
        shutil.copytree(BASE, st, symlinks=False)
        p = os.path.join(st, SRC)
        n, _ = edit895(open(p, encoding='latin1').read(), v)
        with open(p, 'w', encoding='latin1', newline='') as f:
            f.write(n)
        vw = P.walk(st)
        assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
        json.dump(dict(plan=895, vid=v, base=BASE, stage=st, changed={SRC: [bw[SRC], vw[SRC]]}), open(st + '.manifest.json', 'w'), indent=1)
        print('stage', st)


def cmd_cmd895():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    for v in VIDS895:
        u = list(t)
        assert u[u.index('-o') + 1] == 'stage/' + OUT0
        u[u.index('-o') + 1] = 'stage/' + OUT895 % v
        p = os.path.join('08_build/runs/tools', RID895 % v + '.cmd')
        assert not os.path.exists(p), p
        with open(p, 'w') as f:
            f.write('# plan 895 (%s): the kern_fork.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (v, P.CMDS['sparc'], ' '.join(u), OUT895 % v))
        print(p)


def cmd_compare895(out):
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['control_sha_ok'] = sha(CTRL) == CTRL_SHA_FULL
    S['main_sha_ok'] = sha(MAIN) == MAIN_SHA
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    fp = [open(x).read() for x in FP895]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP894[1]).read()
    S['global_ok'] = S['control_sha_ok'] and S['main_sha_ok'] and S['image_sha_ok'] and S['fingerprints_ok']
    S['rows'] = [run_row(O, v, STAGE895, RID895, OUT895, 895, S['global_ok']) for v in VIDS895]
    S['statuses'] = {r['vid']: r['status'] for r in S['rows']}
    S['chosen'] = choose(S['statuses'], S['global_ok'], VIDS895)
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=895, base=BASE, main_file=[MAIN, sha(MAIN)], control=[CTRL, sha(CTRL)], control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), fingerprints={x: sha(x) for x in FP895 + (FP894[1],)},
                   tag=TAG895, arms=dict(newproc={v: [IF_NEWPROC] + ARM_NEWPROC[v] for v in VIDS895}, goto=[IF_GOTO895] + ARM_GOTO),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_kfork.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py',
                                                                  'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only (m68k and x86 compile the 07 main file); probe stages only, 07 unchanged; the control is not recompiled '
                          '(same base file, same tools); STABS not judged; the #if sparc arms are inferred from the bytes; byte agreement is '
                          'not proof of the original source (the temporary pp, the assignment form, braces)',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], fingerprints_ok=S['fingerprints_ok'], statuses=S['statuses'], chosen=S['chosen'],
                          rows=[{k: r.get(k) for k in ('vid', 'status_line', 'run_checks', 'stderr_as_control', 'l1', 'placements')}
                                for r in S['rows']]), indent=1))


# ---- plan 896 (D222): the g01 text in the SPARC overlay, one compile from m3p896-stage ----
ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p896-cc', '08_build/runs/tools/m3p896-stage', 'V896__L2_145__kern_fork.o'
ADOPT_GATES = '08_build/artifacts/m3p896/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
KEY = OUT0
PROBE895_REC = '09_validation/reconstruction/m5-sparc-kfork-895-20261116.json'
PROBE894_REC = '09_validation/reconstruction/m5-sparc-kfork-20261116.json'
VNPAGER_ADOPT = '09_validation/reconstruction/m5-sparc-vnpager-adopt-20261116.json'
DATA0 = 0xf010b078                                     # plan 896: the __data place found by the plan 895 probe (record m5-sparc-kfork-895-20261116)
OVL_SHA = '450539e2192ed2d4a2c1ba99ba07c3c8a6ca7b277fb7d697680cb2320bd18088'
PROV_CITE = ('mk-108.1/bsd/kern_fork.c:145 (newproc); mk-108.1/bsd/kern_fork.c:172-173 (cloneproc mpid++ / retry:); '
             'darwin01/kernel/bsd/kern/kern_fork.c:346 (u_thread_zone)')
DARWIN_TAR = 'kernel-1.tar.gz sha256 0c19349be454d7162f497b55a7735b443f5506694215e2f3f5f026b597a54a01'


def changes_896():
    """the recorded OBJECT_MATCH changes after plan 841, in order: as changes_893 (the plan 893 adoption is a CBI, no OBJECT_MATCH
    change)."""
    import m5_sparc_vnpager as VN
    assert 'object_match' not in json.load(open(VNPAGER_ADOPT))['summary']
    return VN.changes_893()


def provenance_ok(rows, main_sha, ovl_sha):
    """plan 896.2: exactly one row of the overlay with seven fields, kind nextmach+darwin01, the 07 main file SHA, the Darwin input
    SHA, D061 and D222 in the commit field, the citations, the APSL / plan 400 (Darwin) / D024 notice, the overlay SHA."""
    return (len(rows) == 1 and len(rows[0]) == 7 and rows[0][1] == 'nextmach+darwin01' and ('SHA-256 ' + main_sha) in rows[0][2]
            and DARWIN_TAR in rows[0][2] and 'D061' in rows[0][2] and 'D222' in rows[0][2] and rows[0][3] == PROV_CITE
            and 'APSL 1.0' in rows[0][4] and 'plan 400 (Darwin)' in rows[0][4] and 'D024' in rows[0][4]
            and ('file SHA-256 ' + ovl_sha) in rows[0][5])


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 896 (D222): the kern_fork.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
    print(p)


def cmd_adopt_compare(out):
    import m5_sparc_minimon as MM
    import m5_sparc_specvn as SV
    import m5_sparc_nfsvn as N
    import m5_sparc_vfsbio as VB
    import m5_sparc_probe2 as Q
    import m5_sparc_mclock as MC
    import m5_sparc_kproc as KP
    import m5_sparc_vnpager as VN
    O = P.OrigImg('sparc')
    rdir = os.path.join('08_build/runs', ADOPT_RUN)
    pdir = os.path.join('08_build/runs', RID895 % 'g01')
    probe = os.path.join(pdir, 'out', OUT895 % 'g01')
    S = collections.OrderedDict()
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = os.path.exists(os.path.join(rdir, 'DONE')) and open(os.path.join(rdir, 'DONE')).read().split()[:1] == [ADOPT_RUN]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    ta = open(os.path.join(rdir, 'tools.actual')).read()
    chk['tools'] = ta == open(os.path.join(rdir, 'tools.expected')).read() == open(os.path.join(pdir, 'tools.actual')).read() == open(CTRL_TOOLS).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == ADOPT_STAGE
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    chk['status'] = os.path.isdir(os.path.join(rdir, 'out')) and open(os.path.join(rdir, 'out', '_log', 'status')).read().split() == ['00', '0']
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
    S['stderr_equal_to_plan895_run_and_control'] = err == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() == open(CTRL_ERR, 'rb').read()
    S['file_identical_to_plan895_g01_probe'] = sha(p) == sha(probe)
    S['l1'] = Q.l1(O, p)
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    S['functions'] = [[f['names'][0], f['verdict']] for f in c['functions']]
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
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l.startswith(OVL_FILE + '\t')]
    S['provenance_ok'] = provenance_ok(prov, sha(MAIN), sha(OVL_FILE))
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    # tally: the recorded OBJECT_MATCH changes and the CBI set after plan 893
    zf = json.load(open(MM.ZEROFILL))
    nrec = json.load(open(VB.NFSVN_REC))['summary']
    crec = json.load(open(VN.MCLOCK_ADOPT))['summary']
    krec = json.load(open(VN.KPROC_ADOPT))['summary']
    vrec = json.load(open(VNPAGER_ADOPT))['summary']
    cbi = VN.cbi_893(KP.cbi_884(MC.cbi_882(VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, nrec, N.KEY), crec, MC.KEY), krec, KP.KEY), vrec, VN.KEY)
    v = N.apply_changes(MM.verdicts_now(), changes_896())
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res and len(cbi) == 26
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi, res)
    S['object_match'] = dict(changed={KEY: S['l1']['verdict']} if S['l1']['verdict'] == 'OBJECT_MATCH' else {})
    S['tally'] = dict(before=before, after=after, verdict=S['l1']['verdict'])
    S['expected'] = (S['run_ok'] and S['stderr_equal_to_plan895_run_and_control'] and S['file_identical_to_plan895_g01_probe']
                     and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                     and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                     and len(S['functions']) == 12 and all(x[1] == 'MATCH' for x in S['functions'])
                     and S['stage_plan'] == 896 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE and S['stage_replaced_count'] == 1
                     and S['overlay_sha_ok'] and S['gates_plan'] == 896
                     and sorted(S['gates']) == sorted(SV.GATE_NAMES + ['sparc848', 'sparc850', 'sparc853', 'sparc855', 'sparc857', 'sparc859', 'sparc861', 'sparc863',
                                                                        'sparc865', 'sparc867', 'sparc870', 'sparc872', 'sparc874', 'sparc876', 'sparc880', 'sparc882',
                                                                        'sparc884', 'sparc886', 'sparc888', 'sparc893'])
                     and len(S['gates']) == 46 and all(S['gates'].values()) and S['provenance_ok'] and S['modifications_rows'] == 1
                     and before == dict(OBJECT_MATCH=182, CODE_BSS_INFERRED=26, L1_RESOLVED_MATCH=2, remaining=11, total=221)
                     and after == dict(OBJECT_MATCH=183, CODE_BSS_INFERRED=26, L1_RESOLVED_MATCH=2, remaining=10, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=896, decision='D222', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)},
                   objects=dict(adopted=[p, sha(p)], plan895_probe=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G,
                   inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM, MC.MINIMON_ADOPT, VN.MCLOCK_ADOPT,
                                                VN.KPROC_ADOPT, VN.KEXEC_ADOPT, VNPAGER_ADOPT, VB.NFSVN_REC, PROBE894_REC, PROBE895_REC,
                                                '09_validation/reconstruction/m5-sparc-vmkern-adopt-20261116.json',
                                                '09_validation/reconstruction/m5-sparc-vfsbio-adopt-20261114.json',
                                                '09_validation/reconstruction/m5-sparc-ufsvn-adopt-20261115.json',
                                                '09_validation/reconstruction/m5-sparc-ufsdir-adopt-20261115.json',
                                                '09_validation/reconstruction/m5-sparc-ufsinode-adopt-20261115.json',
                                                '09_validation/reconstruction/m5-sparc-ufsalloc-adopt-20261115.json',
                                                '09_validation/reconstruction/m5-sparc-ufsvfsops-adopt-20261115.json',
                                                '09_validation/reconstruction/m5-sparc-tcpin-adopt-20261115.json',
                                                '09_validation/reconstruction/m5-sparc-initmain-adopt-20261115.json',
                                                '09_validation/reconstruction/m5-sparc-kclock-adopt-20261115.json',
                                                '09_validation/reconstruction/m5-sparc-vfsdnlc-adopt-20261115.json',
                                                '09_validation/reconstruction/m5-sparc-vmres-adopt-20261115.json', MC.XDRMBUF_ADOPT)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_kfork.py', 'stage_sparc.py', 'm5_sparc_vnpager.py', 'm5_sparc_kexec.py', 'm5_sparc_vmkern.py',
                                                                  'm5_sparc_kproc.py', 'm5_sparc_mclock.py', 'm5_sparc_xdrmbuf.py', 'm5_sparc_vmres.py', 'm5_sparc_vfsdnlc.py',
                                                                  'm5_sparc_kclock.py', 'm5_sparc_initmain.py', 'm5_sparc_tcpin.py', 'm5_sparc_ufsvfsops.py', 'm5_sparc_ufsalloc.py',
                                                                  'm5_sparc_ufsinode.py', 'm5_sparc_ufsdir.py', 'm5_sparc_ufsvn.py', 'm5_sparc_vfsbio.py', 'm5_sparc_nfsvn.py',
                                                                  'm5_sparc_minimon.py', 'm5_sparc_specvn.py', 'm5_sparc_dsort.py', 'm5_sparc_probe.py', 'm5_sparc_probe2.py',
                                                                  'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'zerofill_sparc.py')},
                   limits='SPARC only (m68k and x86 compile the 07 main file; their stages are shown unchanged by the gates, not compiled); STABS not '
                          'judged; the two SPARC arms are written from the original bytes (D024): the temporary pp, the assignment form and the braces are '
                          'not proven; byte agreement is not proof of the original source',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: x for k, x in S.items() if k != 'gates'}, indent=1))
    assert S['expected']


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
    elif a == ['stage895']:
        cmd_stage895()
    elif a == ['cmd895']:
        cmd_cmd895()
    elif len(a) == 2 and a[0] == 'compare895':
        cmd_compare895(a[1])
    elif a == ['adopt-cmd']:
        cmd_adopt_cmd()
    elif len(a) == 2 and a[0] == 'adopt-compare':
        cmd_adopt_compare(a[1])
    else:
        sys.exit(__doc__)
