#!/usr/bin/env python3
"""m5_sparc_lockf.py -- plan 897 (M5-SPARC-80): SPARC probe of bsd/ufs/ufs_lockf.c where lf_get_svnode links the shadow vnode
it moved to the front in place (the SPARC original has the link code in both branches) under #if sparc.  Six variants, one
stage and one run each (plan 821.8): l01 (goto link -> the link code + goto out), l02 (returns), l03 (if (svpp != hp) {...}
goto out), l04-l06 (l01-l03 with the chain compare written vp == svp->lf_vnodep).  The probe leaves 07 unchanged; SPARC only.
  python3 10_tools/reconstruction/m5_sparc_lockf.py stage          (08_build/runs/tools/m5p897-<vid>-stage)
  python3 10_tools/reconstruction/m5_sparc_lockf.py cmd            (08_build/runs/tools/m5p897-sparc-<vid>.cmd)
  python3 10_tools/reconstruction/m5_sparc_lockf.py collect-fail-ok COLLECT_OUTPUT
  python3 10_tools/reconstruction/m5_sparc_lockf.py compare RECORD.json
Plan 898 (M5-SPARC-81): n01-n03 = the l04 loop and the new shadow vnode in its own variable nsvp (declared with the others, in a
block, or without register); the local function places are a support condition, not a gate.
  python3 10_tools/reconstruction/m5_sparc_lockf.py stage898 | cmd898 | compare898 RECORD.json
Plan 899 (D223): the n01 text is in 07_kernel/v183.34/sparc/src/bsd/ufs/ufs_lockf.c (markers plan 899 (SPARC)); run m3p899-cc
compiles it once from m3p899-stage.
  python3 10_tools/reconstruction/m5_sparc_lockf.py adopt-cmd | adopt-compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
from m5_sparc_vmkern import strip_arms, obj_symbols
from m5_sparc_kfork import collect_fail_ok, manifest_entry

BASE = '08_build/runs/tools/m3p896-stage'
SRC = 'src/bsd/ufs/ufs_lockf.c'
MAIN = '07_kernel/' + SRC
MAIN_SHA = '1f5346c1becf7cb753fd5a92ac102f3db0f792404bd84c84a125927dc80d9e1c'
MAIN_LINES = 659
OUT0 = 'V815__L2_309__ufs_lockf.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_309__ufs_lockf.o'
CTRL_SHA_FULL = '1570615b708af6c7e8c880157c4f27c8ca48df88b2a4de849128deede7026296'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p832-cc/out/_log/134.err'
FP896 = '08_build/artifacts/m3p896/tools-post-m3p896-cc.txt'
FP897 = ('08_build/artifacts/m5p897/tools-pre.txt', '08_build/artifacts/m5p897/tools-post.txt')
VIDS = ('l01', 'l02', 'l03', 'l04', 'l05', 'l06')
STAGE = '08_build/runs/tools/m5p897-%s-stage'
RID = 'm5p897-sparc-%s'
OUT = 'P897%s__L2_309__ufs_lockf.o'
TAG = 'plan 897 (SPARC)'
ANCHOR_FROM = 129                      # 07 lines 129-155: lf_get_svnode
ANCHOR = ['static struct lf_svnode *', 'lf_get_svnode(vp)', '\tregister struct vnode *vp;', '{', '\tregister struct lf_svnode **hp, **svpp, *svp;', '',
          '\thp = &lf_svnode_hash[LF_SVNODE_HASH((int)vp)];', '\tfor (svpp = hp; *svpp; svpp = &svp->lf_next) {', '\t\tsvp = *svpp;',
          '\t\tif (svp->lf_vnodep == vp) {', '\t\t\tif (svpp == hp)', '\t\t\t\tgoto out;', '\t\t\t*svpp = svp->lf_next;\t/* move it to the front */',
          '\t\t\tgoto link;', '\t\t}', '\t}', '\tsvp = (struct lf_svnode *)kalloc(sizeof (struct lf_svnode));', '\tsvp->lf_vnodep = vp;',
          '\tsvp->lf_lockfp = NOLOCKF;', '\tsvp->lf_refcnt = 0;', '\tvp->v_count++;', 'link:', '\tsvp->lf_next = *hp;', '\t*hp = svp;', 'out:',
          '\treturn (*hp);', '}']
SWAP = '\t\tif (vp == svp->lf_vnodep) {'
BODY = {'l01': ['\t\t\tsvp->lf_next = *hp;', '\t\t\t*hp = svp;', '\t\t\tgoto out;'],
        'l02': ['\t\t\tif (svpp == hp)', '\t\t\t\treturn (*hp);', '\t\t\t*svpp = svp->lf_next;', '\t\t\tsvp->lf_next = *hp;', '\t\t\t*hp = svp;', '\t\t\treturn (*hp);'],
        'l03': ['\t\t\tif (svpp != hp) {', '\t\t\t\t*svpp = svp->lf_next;', '\t\t\t\tsvp->lf_next = *hp;', '\t\t\t\t*hp = svp;', '\t\t\t}', '\t\t\tgoto out;']}
ARMS = {'l01': (142, 142, BODY['l01']), 'l02': (139, 142, BODY['l02']), 'l03': (139, 142, BODY['l03']),
        'l04': (138, 142, [SWAP] + ANCHOR[10:13] + BODY['l01']), 'l05': (138, 142, [SWAP] + BODY['l02']), 'l06': (138, 142, [SWAP] + BODY['l03'])}
IF_TEXT = {'l01': 'the SPARC original links the moved shadow vnode in place (no branch to link)',
           'l02': 'the SPARC original links the moved shadow vnode in place (no branch to link)',
           'l03': 'the SPARC original links the moved shadow vnode in place (no branch to link)',
           'l04': 'the SPARC original compares vp first and links the moved shadow vnode in place (no branch to link)',
           'l05': 'the SPARC original compares vp first and links the moved shadow vnode in place (no branch to link)',
           'l06': 'the SPARC original compares vp first and links the moved shadow vnode in place (no branch to link)'}
NEW_LINES = {'l01': 665, 'l02': 668, 'l03': 668, 'l04': 669, 'l05': 669, 'l06': 669}
MARKS = {'l01': [142, 146, 148], 'l02': [139, 146, 151], 'l03': [139, 146, 151], 'l04': [138, 146, 152], 'l05': [138, 146, 152], 'l06': [138, 146, 152]}
ELSE, ENDIF = '#else\t/* %s */' % TAG, '#endif\t/* %s */' % TAG
TEXT0, TEXT_LEN, DATA_LEN = 0xf004f240, 2760, 80
ORIG_FUNCS = [('_lf_lockctl', 244), ('_lf_get_svnode', 168), ('_lf_free_svnode', 132), ('_lf_setlock', 812), ('_lf_clearlock', 308), ('_lf_getlock', 108),
              ('_lf_getblock', 96), ('_lf_findoverlap', 480), ('_lf_addblock', 68), ('_lf_rmblock', 72), ('_lf_split', 172), ('_lf_wakelock', 60), ('_lf_free', 40)]
LOCAL = [('_lf_get_svnode', 244), ('_lf_free_svnode', 412), ('_lf_setlock', 544), ('_lf_clearlock', 1356), ('_lf_getlock', 1664), ('_lf_getblock', 1772),
         ('_lf_findoverlap', 1868), ('_lf_addblock', 2348), ('_lf_rmblock', 2416), ('_lf_split', 2488), ('_lf_wakelock', 2660), ('_lf_free', 2720)]
DATA_ONLY = ['__DATA,__data: unverified']


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_lockf.py) ----
def edit(main_text, vid):
    """the 07 text with 07 lines ARMS[vid][0..1] under #else of an #if sparc arm ARMS[vid][2]. Returns (text, {07 line: new line})."""
    assert vid in VIDS, vid
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '', 'lines'
    assert 'sparc' not in main_text and 'm68k' not in main_text and 'plan 89' not in main_text, 'already edited or arch word'
    assert L[ANCHOR_FROM - 1:ANCHOR_FROM - 1 + len(ANCHOR)] == ANCHOR, 'anchor'
    assert [i + 1 for i, l in enumerate(L) if re.match(r'^\w+:', l) or 'goto ' in l] == [140, 142, 150, 153], 'labels and gotos'
    a, b, arm = ARMS[vid]
    N = L[:a - 1] + ['#if\tsparc\t/* %s: %s */' % (TAG, IF_TEXT[vid])] + arm + [ELSE] + L[a - 1:b] + [ENDIF] + L[b:]
    t = '\n'.join(N)
    assert len(N) == NEW_LINES[vid] + 1 and [i + 1 for i, l in enumerate(N) if TAG in l] == MARKS[vid]
    back, src = strip_arms(t, 'sparc', TAG)
    assert back == main_text
    return t, {k + 1: src[k] for k in range(len(src))}


def unedit(text):
    t, _ = strip_arms(text, 'sparc', TAG)
    assert TAG not in t and 'sparc' not in t
    return t


def symbol_gate(ctrl, new):
    """(non-STABS symbols as obj_symbols gives them) external text exactly _lf_lockctl at 0 in both; the non-external symbols
    exactly LOCAL (text, name and offset) in the probe and the same names in the control; no external data symbol; COMMON names,
    binding and sizes and undefined names and binding as in the control; no other kind or section; no duplicate names."""
    def pick(s):
        return dict(text_ext=sorted((n, v) for n, k, ss, e, v in s if k == 'SECT' and ss == '__text' and e),
                    local=sorted((n, k, ss, v) for n, k, ss, e, v in s if not e),
                    data_ext=sorted((n, v) for n, k, ss, e, v in s if k == 'SECT' and ss != '__text' and e),
                    common=sorted((n, e, v) for n, k, ss, e, v in s if k == 'COMMON'),
                    undefined=sorted((n, e) for n, k, ss, e, v in s if k == 'UNDF'),
                    other=sorted({(k, ss) for n, k, ss, e, v in s if k not in ('SECT', 'COMMON', 'UNDF') or (k == 'SECT' and ss not in ('__text', '__data'))}))
    R, C = pick(new), pick(ctrl)
    names = [n for n, *_ in new]
    R['ok'] = (R['text_ext'] == C['text_ext'] == [('_lf_lockctl', 0)] and R['local'] == sorted((n, 'SECT', '__text', v) for n, v in LOCAL)
               and sorted(x[0] for x in C['local']) == sorted(n for n, _ in LOCAL) and R['data_ext'] == [] and C['data_ext'] == []
               and R['common'] == C['common'] and R['undefined'] == C['undefined'] and not R['other'] and not C['other'] and len(names) == len(set(names)))
    return R


def judge(run_ok, compiled, stderr_ok, symbols_ok, sections, l1, placements, function_sizes, functions, global_ok):
    """plan 897.2 (the plan 895 branches): 'invalid' (global, run or symbol gate false), 'compile failed', 'supported',
    'text supported, data unverified' or 'not supported'."""
    if not run_ok or not global_ok:
        return dict(status='invalid', gates_ok=False, supported=False, text_supported_data_unverified=False)
    if not compiled:
        return dict(status='compile failed', gates_ok=False, supported=False, text_supported_data_unverified=False)
    if not (stderr_ok and symbols_ok):
        return dict(status='invalid', gates_ok=False, supported=False, text_supported_data_unverified=False)
    text = (sections == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN]] and placements.get('__TEXT,__text') == hex(TEXT0)
            and function_sizes == [list(x) for x in ORIG_FUNCS] and len(functions) == len(ORIG_FUNCS)
            and all(not f['bytes'] and not f['refs_differ'] for f in functions))
    sup = (text and l1['verdict'] == 'OBJECT_MATCH' and not l1['reasons'] and placements.get('__DATA,__data') is not None
           and all(f['verdict'] == 'MATCH' and not f['refs_unverified'] for f in functions))
    tdu = (text and not sup and l1['verdict'] == 'NOT_MATCH' and l1['reasons'] == DATA_ONLY and placements.get('__DATA,__data') is None)
    return dict(status='supported' if sup else 'text supported, data unverified' if tdu else 'not supported', gates_ok=True,
                supported=sup, text_supported_data_unverified=tdu)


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
        json.dump(dict(plan=897, vid=v, base=BASE, stage=st, changed={SRC: [bw[SRC], vw[SRC]]}), open(st + '.manifest.json', 'w'), indent=1)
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
            f.write('# plan 897 (%s): the ufs_lockf.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (v, P.CMDS['sparc'], ' '.join(u), OUT % v))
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
    ta = open(os.path.join(rdir, 'tools.actual')).read()
    chk['tools'] = ta == open(os.path.join(rdir, 'tools.expected')).read() == open(CTRL_TOOLS).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == st
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    chk['stage_file'] = stm['plan'] == 897 and stm['vid'] == v and stm['changed'][SRC][1] == sha(os.path.join(st, SRC))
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
    r.update(judge(run_ok, True, r['stderr_as_control'], r['symbols']['ok'], r['sections'], r['l1'], r['placements'], r['function_sizes'],
                   r['functions'], global_ok))
    return r


def cmd_compare(out):
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['control_sha_ok'] = sha(CTRL) == CTRL_SHA_FULL
    S['main_sha_ok'] = sha(MAIN) == MAIN_SHA
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    fp = [open(x).read() for x in FP897]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP896).read()
    S['global_ok'] = S['control_sha_ok'] and S['main_sha_ok'] and S['image_sha_ok'] and S['fingerprints_ok']
    S['rows'] = [run_row(O, v, S['global_ok']) for v in VIDS]
    S['statuses'] = {r['vid']: r['status'] for r in S['rows']}
    S['chosen'] = choose(S['statuses'], S['global_ok'])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=897, base=BASE, main_file=[MAIN, sha(MAIN)], control=[CTRL, sha(CTRL)], control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), fingerprints={x: sha(x) for x in FP897 + (FP896,)},
                   tag=TAG, arms={v: [ARMS[v][0], ARMS[v][1], ARMS[v][2]] for v in VIDS},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_lockf.py', 'm5_sparc_kfork.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                  'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only (m68k and x86 compile the 07 main file); probe stages only, 07 unchanged; the control is not recompiled '
                          '(same base file, same tools); STABS not judged; the #if sparc arms are inferred from the bytes; byte agreement is '
                          'not proof of the original source (goto or return form, the labels, the compare order)',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], fingerprints_ok=S['fingerprints_ok'], statuses=S['statuses'], chosen=S['chosen'],
                          rows=[{k: r.get(k) for k in ('vid', 'status_line', 'stderr_as_control', 'l1', 'placements')} for r in S['rows']]), indent=1))


# ---- plan 898 (M5-SPARC-81): the l04 loop and the new shadow vnode in its own variable nsvp ----
VIDS898 = ('n01', 'n02', 'n03')
STAGE898 = '08_build/runs/tools/m5p898-%s-stage'
RID898 = 'm5p898-sparc-%s'
OUT898 = 'P898%s__L2_309__ufs_lockf.o'
TAG898 = 'plan 898 (SPARC)'
FP898 = ('08_build/artifacts/m5p898/tools-pre.txt', '08_build/artifacts/m5p898/tools-post.txt')
NEW_LINES898 = {'n01': 685, 'n02': 689, 'n03': 686}
MARKS898 = {'n01': [133, 157, 180], 'n02': [133, 161, 184], 'n03': [133, 158, 181]}
LOOP898 = ['', '\thp = &lf_svnode_hash[LF_SVNODE_HASH((int)vp)];', '\tfor (svpp = hp; *svpp; svpp = &svp->lf_next) {', '\t\tsvp = *svpp;', SWAP,
           '\t\t\tif (svpp == hp)', '\t\t\t\tgoto out;', '\t\t\t*svpp = svp->lf_next;\t/* move it to the front */'] + BODY['l01'] + ['\t\t}', '\t}']


def _new898(ind):
    return [ind + 'nsvp = (struct lf_svnode *)kalloc(sizeof (struct lf_svnode));', ind + 'nsvp->lf_vnodep = vp;', ind + 'nsvp->lf_lockfp = NOLOCKF;',
            ind + 'nsvp->lf_refcnt = 0;', ind + 'vp->v_count++;', ind + 'nsvp->lf_next = *hp;', ind + '*hp = nsvp;']


TAIL898 = ['out:', '\treturn (*hp);']
ARMS898 = {'n01': ['\tregister struct lf_svnode **hp, **svpp, *svp, *nsvp;'] + LOOP898 + _new898('\t') + TAIL898,
           'n02': [ANCHOR[4]] + LOOP898 + ['\t{', '\t\tregister struct lf_svnode *nsvp;', ''] + _new898('\t\t') + ['\t}'] + TAIL898,
           'n03': [ANCHOR[4], '\tstruct lf_svnode *nsvp;'] + LOOP898 + _new898('\t') + TAIL898}
IF898 = ('#if\tsparc\t/* %s: the SPARC original compares vp first, links the moved shadow vnode in place and takes the new one in '
         'its own variable */' % TAG898)
ELSE898, ENDIF898 = '#else\t/* %s */' % TAG898, '#endif\t/* %s */' % TAG898


def edit898(main_text, vid):
    """n01-n03: 07 lines 133-154 (the body of lf_get_svnode from the declaration to the return) under #else of an #if sparc arm
    ARMS898[vid]. Returns (text, {07 line: new line})."""
    assert vid in VIDS898, vid
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '', 'lines'
    assert 'sparc' not in main_text and 'm68k' not in main_text and 'plan 89' not in main_text, 'already edited or arch word'
    assert L[ANCHOR_FROM - 1:ANCHOR_FROM - 1 + len(ANCHOR)] == ANCHOR, 'anchor'
    assert [i + 1 for i, l in enumerate(L) if re.match(r'^\w+:', l) or 'goto ' in l] == [140, 142, 150, 153], 'labels and gotos'
    N = L[:132] + [IF898] + ARMS898[vid] + [ELSE898] + L[132:154] + [ENDIF898] + L[154:]
    t = '\n'.join(N)
    assert len(N) == NEW_LINES898[vid] + 1 and [i + 1 for i, l in enumerate(N) if TAG898 in l] == MARKS898[vid] and TAG not in t
    back, src = strip_arms(t, 'sparc', TAG898)
    assert back == main_text
    return t, {k + 1: src[k] for k in range(len(src))}


def unedit898(text):
    t, _ = strip_arms(text, 'sparc', TAG898)
    assert TAG898 not in t and 'sparc' not in t
    return t


def symbol_gate898(ctrl, new):
    """plan 898.3 (validity only, no places): external text exactly _lf_lockctl (binding) in both; the non-external symbols are the
    LOCAL names, all text, in both; no external data symbol; COMMON names, binding and sizes and undefined names and binding as in
    the control; no other kind or section; no duplicate names."""
    def pick(s):
        return dict(text_ext=sorted(n for n, k, ss, e, v in s if k == 'SECT' and ss == '__text' and e),
                    local=sorted((n, k, ss) for n, k, ss, e, v in s if not e),
                    data_ext=sorted((n, v) for n, k, ss, e, v in s if k == 'SECT' and ss != '__text' and e),
                    common=sorted((n, e, v) for n, k, ss, e, v in s if k == 'COMMON'),
                    undefined=sorted((n, e) for n, k, ss, e, v in s if k == 'UNDF'),
                    other=sorted({(k, ss) for n, k, ss, e, v in s if k not in ('SECT', 'COMMON', 'UNDF') or (k == 'SECT' and ss not in ('__text', '__data'))}))
    R, C = pick(new), pick(ctrl)
    names = [n for n, *_ in new]
    want = sorted((n, 'SECT', '__text') for n, _ in LOCAL)
    R['ok'] = (R['text_ext'] == C['text_ext'] == ['_lf_lockctl'] and R['local'] == C['local'] == want and R['data_ext'] == [] and C['data_ext'] == []
               and R['common'] == C['common'] and R['undefined'] == C['undefined'] and not R['other'] and not C['other'] and len(names) == len(set(names)))
    return R


def judge898(run_ok, compiled, stderr_ok, symbols_ok, sections, l1, placements, function_sizes, functions, local_places, global_ok):
    """plan 898.3: the validity gates make 'invalid'; the local function places are a support condition (common to 'supported'
    and 'text supported, data unverified')."""
    if not run_ok or not global_ok:
        return dict(status='invalid', gates_ok=False, supported=False, text_supported_data_unverified=False)
    if not compiled:
        return dict(status='compile failed', gates_ok=False, supported=False, text_supported_data_unverified=False)
    if not (stderr_ok and symbols_ok):
        return dict(status='invalid', gates_ok=False, supported=False, text_supported_data_unverified=False)
    text = (sections == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN]] and placements.get('__TEXT,__text') == hex(TEXT0)
            and function_sizes == [list(x) for x in ORIG_FUNCS] and len(functions) == len(ORIG_FUNCS) and local_places == sorted(LOCAL)
            and all(not f['bytes'] and not f['refs_differ'] for f in functions))
    sup = (text and l1['verdict'] == 'OBJECT_MATCH' and not l1['reasons'] and placements.get('__DATA,__data') is not None
           and all(f['verdict'] == 'MATCH' and not f['refs_unverified'] for f in functions))
    tdu = (text and not sup and l1['verdict'] == 'NOT_MATCH' and l1['reasons'] == DATA_ONLY and placements.get('__DATA,__data') is None)
    return dict(status='supported' if sup else 'text supported, data unverified' if tdu else 'not supported', gates_ok=True,
                supported=sup, text_supported_data_unverified=tdu)


def choose898(statuses, global_ok):
    if not global_ok:
        return None
    return next((v for v in VIDS898 if statuses.get(v) == 'supported'), None)


def cmd_stage898():
    assert sha(MAIN) == MAIN_SHA
    bw = P.walk(BASE)
    assert bw[SRC] == MAIN_SHA
    for v in VIDS898:
        assert not os.path.exists(STAGE898 % v), STAGE898 % v
    for v in VIDS898:
        st = STAGE898 % v
        shutil.copytree(BASE, st, symlinks=False)
        p = os.path.join(st, SRC)
        n, _ = edit898(open(p, encoding='latin1').read(), v)
        with open(p, 'w', encoding='latin1', newline='') as f:
            f.write(n)
        vw = P.walk(st)
        assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
        json.dump(dict(plan=898, vid=v, base=BASE, stage=st, changed={SRC: [bw[SRC], vw[SRC]]}), open(st + '.manifest.json', 'w'), indent=1)
        print('stage', st)


def cmd_cmd898():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    for v in VIDS898:
        u = list(t)
        assert u[u.index('-o') + 1] == 'stage/' + OUT0
        u[u.index('-o') + 1] = 'stage/' + OUT898 % v
        p = os.path.join('08_build/runs/tools', RID898 % v + '.cmd')
        assert not os.path.exists(p), p
        with open(p, 'w') as f:
            f.write('# plan 898 (%s): the ufs_lockf.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (v, P.CMDS['sparc'], ' '.join(u), OUT898 % v))
        print(p)


def run_row898(O, v, global_ok):
    import macho_obj
    rdir = os.path.join('08_build/runs', RID898 % v)
    st = STAGE898 % v
    r = collections.OrderedDict(vid=v, run=RID898 % v)
    stm = json.load(open(st + '.manifest.json'))
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = os.path.exists(os.path.join(rdir, 'DONE')) and open(os.path.join(rdir, 'DONE')).read().split()[:1] == [RID898 % v]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    ta = open(os.path.join(rdir, 'tools.actual')).read()
    chk['tools'] = ta == open(os.path.join(rdir, 'tools.expected')).read() == open(CTRL_TOOLS).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == st
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    chk['stage_file'] = stm['plan'] == 898 and stm['vid'] == v and stm['changed'][SRC][1] == sha(os.path.join(st, SRC))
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
    cmdp = os.path.join('08_build/runs/tools', RID898 % v + '.cmd')
    r['command'] = [cmdp, sha(cmdp)]
    if not compiled:
        r['run_checks'] = chk
        r.update(judge898(all(chk.values()), False, False, False, None, None, None, None, None, None, global_ok))
        return r
    p = os.path.join(rdir, 'out', OUT898 % v)
    r['object'] = [p, sha(p)]
    man = {}
    for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
        if l.strip():
            h, sz, rel = l.split(' ')
            assert rel not in man, ('duplicate manifest entries', rel)
            man[rel] = (h, int(sz))
    outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
    chk['output_manifest'] = (manifest_entry(rdir, 'stage/' + OUT898 % v) == (sha(p), os.path.getsize(p))
                              and sorted(x[len('stage/'):] for x in man) == [x for x in outset if x != 'run.json']
                              and all((sha(os.path.join(rdir, 'out', x[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', x[len('stage/'):]))) == man[x] for x in man))
    r['run_checks'] = chk
    run_ok = all(chk.values())
    r['stderr_as_control'] = err == open(CTRL_ERR, 'rb').read()
    ob, cb = macho_obj.parse(open(p, 'rb').read()), macho_obj.parse(open(CTRL, 'rb').read())
    r['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    sy = obj_symbols(ob)
    r['symbols'] = symbol_gate898(obj_symbols(cb), sy)
    r['local_places'] = sorted((n, v_) for n, k, ss, e, v_ in sy if not e and k == 'SECT' and ss == '__text')
    _, _, fs = P.functions(p)
    r['function_sizes'] = [[n[0], h - l] for n, l, h in fs]
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    r['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    r['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    r['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']), data_sections=f['data_sections']) for f in c['functions']]
    r.update(judge898(run_ok, True, r['stderr_as_control'], r['symbols']['ok'], r['sections'], r['l1'], r['placements'], r['function_sizes'],
                      r['functions'], r['local_places'], global_ok))
    return r


def cmd_compare898(out):
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['control_sha_ok'] = sha(CTRL) == CTRL_SHA_FULL
    S['main_sha_ok'] = sha(MAIN) == MAIN_SHA
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    fp = [open(x).read() for x in FP898]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP897[1]).read()
    S['global_ok'] = S['control_sha_ok'] and S['main_sha_ok'] and S['image_sha_ok'] and S['fingerprints_ok']
    S['rows'] = [run_row898(O, v, S['global_ok']) for v in VIDS898]
    S['statuses'] = {r['vid']: r['status'] for r in S['rows']}
    S['chosen'] = choose898(S['statuses'], S['global_ok'])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=898, base=BASE, main_file=[MAIN, sha(MAIN)], control=[CTRL, sha(CTRL)], control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), fingerprints={x: sha(x) for x in FP898 + (FP897[1],)},
                   tag=TAG898, arms={v: [IF898] + ARMS898[v] for v in VIDS898},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_lockf.py', 'm5_sparc_kfork.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                  'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only (m68k and x86 compile the 07 main file); probe stages only, 07 unchanged; the control is not recompiled '
                          '(same base file, same tools); STABS not judged; the #if sparc arm is inferred from the bytes; byte agreement is '
                          'not proof of the original source (the variable name nsvp and its declaration, goto out, the compare order)',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], fingerprints_ok=S['fingerprints_ok'], statuses=S['statuses'], chosen=S['chosen'],
                          rows=[{k: r.get(k) for k in ('vid', 'status_line', 'stderr_as_control', 'l1', 'placements')} for r in S['rows']]), indent=1))


# ---- plan 899 (D223): the n01 text in the SPARC overlay, one compile from m3p899-stage ----
ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p899-cc', '08_build/runs/tools/m3p899-stage', 'V899__L2_309__ufs_lockf.o'
ADOPT_GATES = '08_build/artifacts/m3p899/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
KEY = OUT0
KFORK_ADOPT = '09_validation/reconstruction/m5-sparc-kfork-adopt-20261116.json'
PROBE897_REC = '09_validation/reconstruction/m5-sparc-lockf-20261116.json'
PROBE898_REC = '09_validation/reconstruction/m5-sparc-lockf-898-20261116.json'
DATA0 = 0xf010ecd8                                     # plan 899: the __data place found by the plan 898 probe (record m5-sparc-lockf-898-20261116)
OVL_SHA = '6422087930cef25ffd210f89426b5b513c9625016c03792c9311168c207906c1'
NET2_SHA = 'ufs_lockf.c 7.7 (Berkeley) 7/2/91 sha256 7800ec42ced0ea246434dad108dbdc6cc6a2476b2c08f841bb64b594912b2369'
PROV_CITE = 'net2/sys/ufs/ufs_lockf.c; lf_lockctl, lf_get_svnode, lf_free_svnode, lf_rmblock, lf_free: none (written from the original bytes, D024)'
PROV_NOTICE = ('Berkeley notice kept (4.3BSD-Net/2 ufs_lockf.c 7.7, D052); lf_lockctl, lf_get_svnode, lf_free_svnode, lf_rmblock and lf_free authored '
               'from the original bytes (D024); the SPARC arm of lf_get_svnode (plan 899) is authored from the original bytes (D024)')


def changes_899():
    """the recorded OBJECT_MATCH changes after plan 841, in order: changes_896 and the plan 896 change (kern_fork). The plan 896
    record wrote changed as {key: 'OBJECT_MATCH'} (plan 899.5 error 1); it is normalised here to {key: ['NOT_MATCH', 'OBJECT_MATCH']}."""
    import m5_sparc_kfork as KF
    ch = json.load(open(KFORK_ADOPT))['summary']['object_match']['changed']
    assert list(ch.values()) == ['OBJECT_MATCH'] and list(ch) == [KF.KEY], ch
    return KF.changes_896() + [{k: ['NOT_MATCH', x] for k, x in ch.items()}]


def provenance_ok899(rows, main_sha, ovl_sha):
    """plan 899.2: exactly one row of the overlay with seven fields, kind net2+authored, the Net/2 input SHA, the 07 main file SHA,
    D052, D024 and D223 in the commit field, the citation of the 07 main row (five functions), the notice field of the 07 main row
    with the SPARC arm sentence, the overlay SHA."""
    return (len(rows) == 1 and len(rows[0]) == 7 and rows[0][1] == 'net2+authored' and NET2_SHA in rows[0][2] and ('SHA-256 ' + main_sha) in rows[0][2]
            and all(d in rows[0][2] for d in ('D052', 'D024', 'D223')) and rows[0][3] == PROV_CITE and rows[0][4] == PROV_NOTICE
            and ('file SHA-256 ' + ovl_sha) in rows[0][5])


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 899 (D223): the ufs_lockf.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
    print(p)


def cmd_adopt_compare(out):
    import macho_obj
    import m5_sparc_minimon as MM
    import m5_sparc_specvn as SV
    import m5_sparc_nfsvn as N
    import m5_sparc_vfsbio as VB
    import m5_sparc_probe2 as Q
    import m5_sparc_mclock as MC
    import m5_sparc_kproc as KP
    import m5_sparc_vnpager as VN
    import m5_sparc_kfork as KF
    O = P.OrigImg('sparc')
    rdir = os.path.join('08_build/runs', ADOPT_RUN)
    pdir = os.path.join('08_build/runs', RID898 % 'n01')
    probe = os.path.join(pdir, 'out', OUT898 % 'n01')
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
    S['stderr_equal_to_plan898_run_and_control'] = err == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() == open(CTRL_ERR, 'rb').read()
    S['file_identical_to_plan898_n01_probe'] = sha(p) == sha(probe)
    S['l1'] = Q.l1(O, p)
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    S['functions'] = [[f['names'][0], f['verdict']] for f in c['functions']]
    sy = obj_symbols(macho_obj.parse(open(p, 'rb').read()))
    S['local_places'] = sorted((n, v_) for n, k, ss, e, v_ in sy if not e and k == 'SECT' and ss == '__text')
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
    S['provenance_ok'] = provenance_ok899(prov, sha(MAIN), sha(OVL_FILE))
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    zf = json.load(open(MM.ZEROFILL))
    nrec = json.load(open(VB.NFSVN_REC))['summary']
    crec = json.load(open(VN.MCLOCK_ADOPT))['summary']
    krec = json.load(open(VN.KPROC_ADOPT))['summary']
    vrec = json.load(open(KF.VNPAGER_ADOPT))['summary']
    cbi = VN.cbi_893(KP.cbi_884(MC.cbi_882(VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, nrec, N.KEY), crec, MC.KEY), krec, KP.KEY), vrec, VN.KEY)
    v = N.apply_changes(MM.verdicts_now(), changes_899())
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res and len(cbi) == 26
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi, res)
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['l1']['verdict']]})
    S['expected'] = (S['run_ok'] and S['stderr_equal_to_plan898_run_and_control'] and S['file_identical_to_plan898_n01_probe']
                     and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                     and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                     and len(S['functions']) == 13 and all(x[1] == 'MATCH' for x in S['functions']) and S['local_places'] == sorted(LOCAL)
                     and S['stage_plan'] == 899 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE and S['stage_replaced_count'] == 1
                     and S['overlay_sha_ok'] and S['gates_plan'] == 899
                     and sorted(S['gates']) == sorted(SV.GATE_NAMES + ['sparc848', 'sparc850', 'sparc853', 'sparc855', 'sparc857', 'sparc859', 'sparc861', 'sparc863',
                                                                        'sparc865', 'sparc867', 'sparc870', 'sparc872', 'sparc874', 'sparc876', 'sparc880', 'sparc882',
                                                                        'sparc884', 'sparc886', 'sparc888', 'sparc893', 'sparc896'])
                     and len(S['gates']) == 47 and all(S['gates'].values()) and S['provenance_ok'] and S['modifications_rows'] == 1
                     and before == dict(OBJECT_MATCH=183, CODE_BSS_INFERRED=26, L1_RESOLVED_MATCH=2, remaining=10, total=221)
                     and after == dict(OBJECT_MATCH=184, CODE_BSS_INFERRED=26, L1_RESOLVED_MATCH=2, remaining=9, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=899, decision='D223', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)},
                   objects=dict(adopted=[p, sha(p)], plan898_probe=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G,
                   inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM, MC.MINIMON_ADOPT, VN.MCLOCK_ADOPT,
                                                VN.KPROC_ADOPT, VN.KEXEC_ADOPT, KF.VNPAGER_ADOPT, KFORK_ADOPT, VB.NFSVN_REC, PROBE897_REC, PROBE898_REC,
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
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_lockf.py', 'stage_sparc.py', 'm5_sparc_kfork.py', 'm5_sparc_vnpager.py', 'm5_sparc_kexec.py',
                                                                  'm5_sparc_vmkern.py', 'm5_sparc_kproc.py', 'm5_sparc_mclock.py', 'm5_sparc_xdrmbuf.py', 'm5_sparc_vmres.py',
                                                                  'm5_sparc_vfsdnlc.py', 'm5_sparc_kclock.py', 'm5_sparc_initmain.py', 'm5_sparc_tcpin.py', 'm5_sparc_ufsvfsops.py',
                                                                  'm5_sparc_ufsalloc.py', 'm5_sparc_ufsinode.py', 'm5_sparc_ufsdir.py', 'm5_sparc_ufsvn.py', 'm5_sparc_vfsbio.py',
                                                                  'm5_sparc_nfsvn.py', 'm5_sparc_minimon.py', 'm5_sparc_specvn.py', 'm5_sparc_dsort.py', 'm5_sparc_probe.py',
                                                                  'm5_sparc_probe2.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'zerofill_sparc.py')},
                   limits='SPARC only (m68k and x86 compile the 07 main file; their stages are shown unchanged by the gates, not compiled); STABS not '
                          'judged; the SPARC arm is written from the original bytes (D024): the name nsvp, its declaration and goto out are not proven; '
                          'byte agreement is not proof of the original source; the plan 896 change record is normalised (plan 899.5)',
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
    elif a == ['stage898']:
        cmd_stage898()
    elif a == ['cmd898']:
        cmd_cmd898()
    elif len(a) == 2 and a[0] == 'compare898':
        cmd_compare898(a[1])
    elif a == ['adopt-cmd']:
        cmd_adopt_cmd()
    elif len(a) == 2 and a[0] == 'adopt-compare':
        cmd_adopt_compare(a[1])
    else:
        sys.exit(__doc__)
