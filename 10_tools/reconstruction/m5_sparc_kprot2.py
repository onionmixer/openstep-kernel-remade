#!/usr/bin/env python3
"""m5_sparc_kprot2.py -- plan 902 (M5-SPARC-85): third SPARC probe of bsd/kern/kern_prot.c _setuid/_setgid on top of the plan 877
r01 form (suser() true first): k01 (request id declared last), k02 (request id without register), k03 (svuid = ruid = uid).
One stage and one run each (plan 821.8).  The probe leaves 07 unchanged; SPARC only.
  python3 10_tools/reconstruction/m5_sparc_kprot2.py stage | cmd | collect-fail-ok COLLECT_OUTPUT | compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
from m5_sparc_vmkern import strip_arms, obj_symbols
from m5_sparc_kfork import collect_fail_ok, manifest_entry

BASE = '08_build/runs/tools/m3p901-stage'
SRC = 'src/bsd/kern/kern_prot.c'
MAIN = '07_kernel/' + SRC
MAIN_SHA = '2218dd463e398ecb6298b77270324d50274de19f1df11cfb690a9a6bcdfb4472'
MAIN_LINES = 613
OUT0 = 'V815__L2_153__kern_prot.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_153__kern_prot.o'
CTRL_SHA_FULL = '9e76c64e6f6de89c1577820c775c566cb6eb123c98a6c5ccaa24305dfd451c94'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p832-cc/out/_log/310.err'
FP901 = '08_build/artifacts/m3p901/tools-post-m3p901-cc.txt'
FP902 = ('08_build/artifacts/m5p902/tools-pre.txt', '08_build/artifacts/m5p902/tools-post.txt')
VIDS = ('k01', 'k02', 'k03')
STAGE = '08_build/runs/tools/m5p902-%s-stage'
RID = 'm5p902-sparc-%s'
OUT = 'P902%s__L2_153__kern_prot.o'
TAG = 'plan 902 (SPARC)'
DECL_OLD = {267: '\tregister uid_t uid, svuid, ruid;', 300: '\tregister gid_t gid, rgid, svgid;'}
STMT_OLD = {278: ['\tif (!suser()) {', '\t\tif (uid != ruid && uid != svuid) {', '\t\t\tu.u_error = EPERM;', '\t\t\treturn;', '\t\t}', '\t} else',
                  '\t\truid = svuid = uid;'],
            311: ['\tif (!suser()) {', '\t\tif (gid != rgid && gid != svgid) {', '\t\t\tu.u_error = EPERM;', '\t\t\treturn;', '\t\t}', '\t} else',
                  '\t\trgid = svgid = gid;']}
R01 = {278: ['\tif (suser())', '\t\truid = svuid = uid;', '\telse if (uid != ruid && uid != svuid) {', '\t\tu.u_error = EPERM;', '\t\treturn;', '\t}'],
       311: ['\tif (suser())', '\t\trgid = svgid = gid;', '\telse if (gid != rgid && gid != svgid) {', '\t\tu.u_error = EPERM;', '\t\treturn;', '\t}']}
DECL = {'k01': {267: ['\tregister uid_t ruid, svuid, uid;'], 300: ['\tregister gid_t rgid, svgid, gid;']},
        'k02': {267: ['\tuid_t uid;', '\tregister uid_t svuid, ruid;'], 300: ['\tgid_t gid;', '\tregister gid_t rgid, svgid;']},
        'k03': {}}
CHAIN = {278: '\t\tsvuid = ruid = uid;', 311: '\t\tsvgid = rgid = gid;'}
IF = '#if\tsparc\t/* %s: the SPARC original tests suser() true first; register allocation probe (D024) */' % TAG
ELSE, ENDIF = '#else\t/* %s */' % TAG, '#endif\t/* %s */' % TAG
NEW_LINES = {'k01': 639, 'k02': 641, 'k03': 631}
MARKS = {'k01': [267, 269, 271, 282, 289, 297, 313, 315, 317, 328, 335, 343], 'k02': [267, 270, 272, 283, 290, 298, 314, 317, 319, 330, 337, 345],
         'k03': [278, 285, 293, 320, 327, 335]}
WARN_LINE, WARN_NEW = 511, {'k01': 537, 'k02': 539, 'k03': 529}
TEXT0, TEXT_LEN, DATA_LEN = 0xf000ed4c, 3944, 4
ORIG_FUNCS = [('_proc_from_thread', 40), ('_utask_from_thread', 36), ('_uthread_from_thread', 28), ('_setprivexec', 116), ('_getpid', 52),
              ('_getpgrp', 96), ('_getuid', 60), ('_getgid', 60), ('_getposix', 48), ('_setposix', 136), ('_getgroups', 344), ('_setpgrp', 176),
              ('_setreuid', 316), ('__setuid', 284), ('__setgid', 272), ('_setregid', 352), ('_setgroups', 308), ('_leavegroup', 140),
              ('_entergroup', 124), ('_groupmember', 116), ('_suser', 112), ('_crget', 60), ('_crfree', 88), ('_crcopy', 52), ('_crdup', 44),
              ('_setsid', 120), ('_setpgid', 364)]
assert sum(s for _, s in ORIG_FUNCS) == TEXT_LEN
TEXT_PLACES = [(n, sum(s for _, s in ORIG_FUNCS[:i])) for i, (n, _) in enumerate(ORIG_FUNCS)]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_kprot2.py) ----
def edit(main_text, vid):
    """the r01 arms over 07 lines 278-284 and 311-317 (k03: the chain written svuid = ruid = uid) and, for k01/k02, an arm over
    the declarations 267 and 300. Returns (text, {07 line: new line})."""
    assert vid in VIDS, vid
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '', 'lines'
    assert 'sparc' not in main_text and 'm68k' not in main_text and 'plan 90' not in main_text and 'plan 87' not in main_text, 'already edited or arch word'
    assert L[261] == '_setuid()' and L[294] == '_setgid()' and all(L[k - 1] == v for k, v in DECL_OLD.items()), 'anchors'
    assert all(L[k - 1:k + 6] == v for k, v in STMT_OLD.items()) and sum(l == '\tif (!suser()) {' for l in L) == 2, 'anchors'
    groups = [(k, 1, a) for k, a in DECL[vid].items()]
    for k in (278, 311):
        a = list(R01[k])
        if vid == 'k03':
            a[1] = CHAIN[k]
        groups.append((k, 7, a))
    N = list(L)
    for k, n, a in sorted(groups, reverse=True):
        N = N[:k - 1] + [IF] + a + [ELSE] + N[k - 1:k - 1 + n] + [ENDIF] + N[k - 1 + n:]
    t = '\n'.join(N)
    assert len(N) == NEW_LINES[vid] + 1 and [i + 1 for i, l in enumerate(N) if TAG in l] == MARKS[vid]
    back, src = strip_arms(t, 'sparc', TAG)
    assert back == main_text
    return t, {k + 1: src[k] for k in range(len(src))}


def unedit(text):
    t, _ = strip_arms(text, 'sparc', TAG)
    assert TAG not in t and 'sparc' not in t
    return t


def expected_stderr(ctrl_err, vid):
    s = ctrl_err.decode('latin1')
    assert re.findall(r'kern_prot\.c:(\d+):', s) == [str(WARN_LINE)] and s.count('warning:') == 1 and 'error' not in s, s
    return s.replace('kern_prot.c:%d:' % WARN_LINE, 'kern_prot.c:%d:' % WARN_NEW[vid]).encode('latin1')


def symbol_gate(ctrl, new):
    """validity only (no text places): external text names and binding as in the control (27); external data exactly _cractive
    at __data 0 in both; no non-external symbol; COMMON names, binding and sizes and undefined names and binding as in the control;
    no other kind or section; no duplicate names."""
    def pick(s):
        return dict(text_ext=sorted(n for n, k, ss, e, v in s if k == 'SECT' and ss == '__text' and e),
                    local=sorted((n, k, ss, v) for n, k, ss, e, v in s if not e),
                    data_ext=sorted((n, ss, v) for n, k, ss, e, v in s if k == 'SECT' and ss != '__text' and e),
                    common=sorted((n, e, v) for n, k, ss, e, v in s if k == 'COMMON'),
                    undefined=sorted((n, e) for n, k, ss, e, v in s if k == 'UNDF'),
                    other=sorted({(k, ss) for n, k, ss, e, v in s if k not in ('SECT', 'COMMON', 'UNDF') or (k == 'SECT' and ss not in ('__text', '__data'))}))
    R, C = pick(new), pick(ctrl)
    names = [n for n, *_ in new]
    R['ok'] = (R['text_ext'] == C['text_ext'] == sorted(n for n, _ in ORIG_FUNCS) and R['data_ext'] == C['data_ext'] == [('_cractive', '__data', 0)]
               and R['local'] == C['local'] == [] and R['common'] == C['common'] and R['undefined'] == C['undefined']
               and not R['other'] and not C['other'] and len(names) == len(set(names)))
    return R


def judge(run_ok, compiled, stderr_ok, symbols_ok, sections, l1, placements, function_sizes, functions, text_places, global_ok):
    """plan 902.3: 'invalid' (a validity gate false), 'compile failed', else 'supported' or 'not supported'."""
    if not run_ok or not global_ok:
        return dict(status='invalid', gates_ok=False, supported=False)
    if not compiled:
        return dict(status='compile failed', gates_ok=False, supported=False)
    if not (stderr_ok and symbols_ok):
        return dict(status='invalid', gates_ok=False, supported=False)
    sup = (l1['verdict'] == 'OBJECT_MATCH' and not l1['reasons'] and placements.get('__TEXT,__text') == hex(TEXT0) and placements.get('__DATA,__data') is not None
           and sections == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN]]
           and function_sizes == [list(x) for x in ORIG_FUNCS] and text_places == sorted(TEXT_PLACES)
           and len(functions) == len(ORIG_FUNCS) and [f['names'][0] for f in functions] == [n for n, _ in ORIG_FUNCS]
           and all(f['verdict'] == 'MATCH' and not f['bytes'] and not f['refs_differ'] and not f['refs_unverified'] for f in functions))
    return dict(status='supported' if sup else 'not supported', gates_ok=True, supported=sup)


def choose(statuses, global_ok):
    if not global_ok:
        return None
    return next((v for v in VIDS if statuses.get(v) == 'supported'), None)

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
        n, _ = edit(open(p, encoding='latin1').read(), v)
        with open(p, 'w', encoding='latin1', newline='') as f:
            f.write(n)
        vw = P.walk(st)
        assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
        json.dump(dict(plan=902, vid=v, base=BASE, stage=st, changed={SRC: [bw[SRC], vw[SRC]]}), open(st + '.manifest.json', 'w'), indent=1)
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
            f.write('# plan 902 (%s): the kern_prot.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (v, P.CMDS['sparc'], ' '.join(u), OUT % v))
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
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(CTRL_TOOLS).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == st
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    chk['stage_file'] = stm['plan'] == 902 and stm['vid'] == v and stm['changed'][SRC][1] == sha(os.path.join(st, SRC))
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
    cmdp = os.path.join('08_build/runs/tools', RID % v + '.cmd')
    r['command'] = [cmdp, sha(cmdp)]
    if not compiled:
        r['run_checks'] = chk
        r.update(judge(all(chk.values()), False, False, False, None, None, None, None, None, None, global_ok))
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
    r['stderr_as_expected'] = err == expected_stderr(open(CTRL_ERR, 'rb').read(), v)
    ob, cb = macho_obj.parse(open(p, 'rb').read()), macho_obj.parse(open(CTRL, 'rb').read())
    r['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    sy = obj_symbols(ob)
    r['symbols'] = symbol_gate(obj_symbols(cb), sy)
    r['text_places'] = sorted((n, v_) for n, k, ss, e, v_ in sy if e and k == 'SECT' and ss == '__text')
    _, _, fs = P.functions(p)
    r['function_sizes'] = [[n[0], h - l] for n, l, h in fs]
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    r['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    r['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    r['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']), data_sections=f['data_sections']) for f in c['functions']]
    r.update(judge(run_ok, True, r['stderr_as_expected'], r['symbols']['ok'], r['sections'], r['l1'], r['placements'], r['function_sizes'],
                   r['functions'], r['text_places'], global_ok))
    return r


def cmd_compare(out):
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['control_sha_ok'] = sha(CTRL) == CTRL_SHA_FULL
    S['main_sha_ok'] = sha(MAIN) == MAIN_SHA
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    fp = [open(x).read() for x in FP902]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP901).read()
    S['global_ok'] = S['control_sha_ok'] and S['main_sha_ok'] and S['image_sha_ok'] and S['fingerprints_ok']
    S['rows'] = [run_row(O, v, S['global_ok']) for v in VIDS]
    S['statuses'] = {r['vid']: r['status'] for r in S['rows']}
    S['chosen'] = choose(S['statuses'], S['global_ok'])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=902, base=BASE, main_file=[MAIN, sha(MAIN)], control=[CTRL, sha(CTRL)],
                   control_stderr=[CTRL_ERR, sha(CTRL_ERR)], image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   fingerprints={x: sha(x) for x in FP902 + (FP901,)}, tag=TAG, arms={v: edit(open(MAIN, encoding='latin1').read(), v)[0].split('\n')[260:350] for v in VIDS},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_kprot2.py', 'm5_sparc_kfork.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                  'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only (m68k and x86 compile the 07 main file); probe stages only, 07 unchanged; the control is not recompiled '
                          '(same base file, same tools); STABS not judged; the #if sparc arms are inferred from the '
                          'bytes; the variants probe register allocation; byte agreement is not proof of the original source (declarations, the chain order)',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], fingerprints_ok=S['fingerprints_ok'], statuses=S['statuses'], chosen=S['chosen'],
                          rows=[{k: r.get(k) for k in ('vid', 'status_line', 'stderr_as_expected', 'l1', 'placements')} for r in S['rows']]), indent=1))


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
    else:
        sys.exit(__doc__)
