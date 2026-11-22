#!/usr/bin/env python3
"""m5_sparc_vfs.py -- plan 900 (M5-SPARC-83): SPARC probe of bsd/kern/vfs.c where smount does the VROOT / M_REMOUNT EBUSY test
of NeXTMach mk-108.1/bsd/vfs.c:144-148 and then tests separately whether the access check is needed (the SPARC original tests
both conditions twice) under #if sparc.  Three variants that differ only in how the access condition is written, one stage and
one run each (plan 821.8).  The probe leaves 07 unchanged; SPARC only.  __bss is left unverified (placed in the adoption plan).
  python3 10_tools/reconstruction/m5_sparc_vfs.py stage | cmd | collect-fail-ok COLLECT_OUTPUT | compare RECORD.json
Plan 901 (D224): the v01 text is in 07_kernel/v183.34/sparc/src/bsd/kern/vfs.c (markers plan 901 (SPARC)); run m3p901-cc compiles
it once from m3p901-stage; __bss by the plan 825 method with the overlap against the 26 earlier candidates (CODE+BSS_INFERRED).
  python3 10_tools/reconstruction/m5_sparc_vfs.py adopt-cmd | adopt-compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
from m5_sparc_vmkern import strip_arms, obj_symbols
from m5_sparc_kfork import collect_fail_ok, manifest_entry

BASE = '08_build/runs/tools/m3p899-stage'
SRC = 'src/bsd/kern/vfs.c'
MAIN = '07_kernel/' + SRC
MAIN_SHA = '7afe6b73f9ca3d4c4c52c908e9525d3da29f0c8fe39ab41f6b6f80c012287980'
MAIN_LINES = 1074
NEXTMACH = '01_resources/upstream/nextmach/mk-108.1/bsd/vfs.c'
OUT0 = 'V815__L2_328__vfs.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_328__vfs.o'
CTRL_SHA_FULL = '1ba48c665fd1f6c8d01a415e43183ad78eb4f5027928e5917c24ae65a4e265c6'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p832-cc/out/_log/398.err'
FP899 = '08_build/artifacts/m3p899/tools-post-m3p899-cc.txt'
FP900 = ('08_build/artifacts/m5p900/tools-pre.txt', '08_build/artifacts/m5p900/tools-post.txt')
VIDS = ('v01', 'v02', 'v03')
STAGE = '08_build/runs/tools/m5p900-%s-stage'
RID = 'm5p900-sparc-%s'
OUT = 'P900%s__L2_328__vfs.o'
TAG = 'plan 900 (SPARC)'
OLD = ['\t\tif (vp->v_flag & VROOT) {\t/* plan 164 (authored; original bytes) */', '\t\t\tif (!(uap->flags & M_REMOUNT)) {', '\t\t\t\tVN_RELE(vp);',
       '\t\t\t\tu.u_error = EBUSY;', '\t\t\t\treturn;', '\t\t\t}', '\t\t} else {', '\t\t\terror = VOP_ACCESS(vp, VWRITE, u.u_cred);', '\t\t\tif (error) {',
       '\t\t\t\tVN_RELE(vp);', '\t\t\t\tu.u_error = error;', '\t\t\t\treturn;', '\t\t\t}', '\t\t}']          # 07 lines 145-158
FIRST = ['\t\tif ((vp->v_flag & VROOT) && !(uap->flags & M_REMOUNT)) {', '\t\t\tVN_RELE(vp);', '\t\t\tu.u_error = EBUSY;', '\t\t\treturn;', '\t\t}']   # NeXTMach 144-148
ACCESS = ['\t\t\terror = VOP_ACCESS(vp, VWRITE, u.u_cred);', '\t\t\tif (error) {', '\t\t\t\tVN_RELE(vp);', '\t\t\t\tu.u_error = error;', '\t\t\t\treturn;', '\t\t\t}', '\t\t}']
COND = {'v01': '\t\tif (!(vp->v_flag & VROOT) || !(uap->flags & M_REMOUNT)) {',
        'v02': '\t\tif (!((vp->v_flag & VROOT) && (uap->flags & M_REMOUNT))) {',
        'v03': '\t\tif ((vp->v_flag & VROOT) == 0 || (uap->flags & M_REMOUNT) == 0) {'}
IF = '#if\tsparc\t/* %s: the SPARC original does the NeXTMach VROOT test, then tests again whether the access check is needed */' % TAG
ELSE, ENDIF = '#else\t/* %s */' % TAG, '#endif\t/* %s */' % TAG
NEW_LINES, MARKS = 1090, [145, 159, 174]
TEXT0, TEXT_LEN, DATA_LEN, BSS_LEN = 0xf0023308, 4632, 331, 16
ORIG_FUNCS = [('_smount', 1808), ('_sync', 96), ('_statfs', 96), ('_fstatfs', 80), ('_cstatfs', 100), ('_unmount', 216), ('_dounmount', 136),
              ('_vfssw_lookup', 92), ('_vfs_mountroot', 588), ('_vfs_add', 300), ('_vfs_remove', 228), ('_vfs_lock', 40), ('_vfs_unlock', 76), ('_getvfs', 92),
              ('_vafsidtovfs', 156), ('_vfs_getmajor', 168), ('_vfs_fixedmajor', 96), ('_vfs_putmajor', 64), ('_vfs_getnum', 144), ('_vfs_putnum', 56)]
assert sum(s for _, s in ORIG_FUNCS) == TEXT_LEN
TEXT_PLACES = [(n, sum(s for _, s in ORIG_FUNCS[:i])) for i, (n, _) in enumerate(ORIG_FUNCS)]
LOCAL = [('_devmap', 'SECT', '__bss', 0), ('_fixtype', 'SECT', '__data', 32)]
BSS_ONLY = ['__DATA,__bss: unverified']


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_vfs.py) ----
def edit(main_text, nextmach_text, vid):
    """07 lines 145-158 under #else of an #if sparc arm: NeXTMach 144-148, then COND[vid] and the access check (07 lines 152-158).
    Returns (text, {07 line: new line})."""
    assert vid in VIDS, vid
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '', 'lines'
    assert 'sparc' not in main_text and 'm68k' not in main_text and 'plan 89' not in main_text and 'plan 90' not in main_text, 'already edited or arch word'
    assert L[144:158] == OLD and L[143] == '\t\t */' and L[158] == '\t} else {' and L.count(OLD[0]) == 1, 'anchors'
    assert nextmach_text.split('\n')[143:148] == FIRST, 'NeXTMach 144-148'
    assert OLD[7:14] == ACCESS, 'the access check is 07 lines 152-158 as they are'
    N = L[:144] + [IF] + FIRST + [COND[vid]] + ACCESS + [ELSE] + L[144:158] + [ENDIF] + L[158:]
    t = '\n'.join(N)
    assert len(N) == NEW_LINES + 1 and [i + 1 for i, l in enumerate(N) if TAG in l] == MARKS
    back, src = strip_arms(t, 'sparc', TAG)
    assert back == main_text
    return t, {k + 1: src[k] for k in range(len(src))}


def unedit(text):
    t, _ = strip_arms(text, 'sparc', TAG)
    assert TAG not in t and 'sparc' not in t
    return t


def symbol_gate(ctrl, new):
    """validity only (no text places): external text names and binding as in the control (20); external data exactly _mftovt_tab
    at __data 0 in both; the non-external symbols exactly LOCAL in both; COMMON names, binding and sizes and undefined names and
    binding as in the control; no other kind or section; no duplicate names."""
    def pick(s):
        return dict(text_ext=sorted(n for n, k, ss, e, v in s if k == 'SECT' and ss == '__text' and e),
                    local=sorted((n, k, ss, v) for n, k, ss, e, v in s if not e),
                    data_ext=sorted((n, ss, v) for n, k, ss, e, v in s if k == 'SECT' and ss != '__text' and e),
                    common=sorted((n, e, v) for n, k, ss, e, v in s if k == 'COMMON'),
                    undefined=sorted((n, e) for n, k, ss, e, v in s if k == 'UNDF'),
                    other=sorted({(k, ss) for n, k, ss, e, v in s if k not in ('SECT', 'COMMON', 'UNDF') or (k == 'SECT' and ss not in ('__text', '__data', '__bss'))}))
    R, C = pick(new), pick(ctrl)
    names = [n for n, *_ in new]
    R['ok'] = (R['text_ext'] == C['text_ext'] == sorted(n for n, _ in ORIG_FUNCS) and R['data_ext'] == C['data_ext'] == [('_mftovt_tab', '__data', 0)]
               and R['local'] == C['local'] == sorted(LOCAL) and R['common'] == C['common'] and R['undefined'] == C['undefined']
               and not R['other'] and not C['other'] and len(names) == len(set(names)))
    return R


def judge(run_ok, compiled, stderr_ok, symbols_ok, sections, l1, placements, function_sizes, functions, text_places, global_ok):
    """plan 900.3: 'invalid' (a validity gate false), 'compile failed', else 'supported' (OBJECT_MATCH), 'text and data supported,
    bss unverified' or 'not supported'. text_and_data is the support condition shared by both."""
    if not run_ok or not global_ok:
        return dict(status='invalid', gates_ok=False, text_data_supported=False, bss_only_unverified=False, supported=False)
    if not compiled:
        return dict(status='compile failed', gates_ok=False, text_data_supported=False, bss_only_unverified=False, supported=False)
    if not (stderr_ok and symbols_ok):
        return dict(status='invalid', gates_ok=False, text_data_supported=False, bss_only_unverified=False, supported=False)
    td = (l1['reasons'] in ([], BSS_ONLY) and placements.get('__TEXT,__text') == hex(TEXT0) and placements.get('__DATA,__data') is not None
          and sections == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN], ['__DATA', '__bss', BSS_LEN]]
          and function_sizes == [list(x) for x in ORIG_FUNCS] and text_places == sorted(TEXT_PLACES)
          and len(functions) == len(ORIG_FUNCS) and [f['names'][0] for f in functions] == [n for n, _ in ORIG_FUNCS]
          and all(not f['bytes'] and not f['refs_differ'] for f in functions))
    sup = td and l1['verdict'] == 'OBJECT_MATCH' and not l1['reasons']
    bss = td and not sup and l1['verdict'] == 'NOT_MATCH' and l1['reasons'] == BSS_ONLY
    return dict(status='supported' if sup else 'text and data supported, bss unverified' if bss else 'not supported', gates_ok=True,
                text_data_supported=td, bss_only_unverified=bss, supported=sup)


def choose(rows, global_ok):
    """the first of VIDS whose text and data are supported; None when the global gate is false."""
    if not global_ok:
        return None
    return next((v for v in VIDS if rows.get(v, {}).get('text_data_supported')), None)


# ---- file parts ----
def cmd_stage():
    assert sha(MAIN) == MAIN_SHA
    bw = P.walk(BASE)
    assert bw[SRC] == MAIN_SHA
    nm = open(NEXTMACH, encoding='latin1').read()
    for v in VIDS:
        assert not os.path.exists(STAGE % v), STAGE % v
    for v in VIDS:
        st = STAGE % v
        shutil.copytree(BASE, st, symlinks=False)
        p = os.path.join(st, SRC)
        n, _ = edit(open(p, encoding='latin1').read(), nm, v)
        with open(p, 'w', encoding='latin1', newline='') as f:
            f.write(n)
        vw = P.walk(st)
        assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
        json.dump(dict(plan=900, vid=v, base=BASE, stage=st, changed={SRC: [bw[SRC], vw[SRC]]}), open(st + '.manifest.json', 'w'), indent=1)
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
            f.write('# plan 900 (%s): the vfs.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (v, P.CMDS['sparc'], ' '.join(u), OUT % v))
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
    chk['stage_file'] = stm['plan'] == 900 and stm['vid'] == v and stm['changed'][SRC][1] == sha(os.path.join(st, SRC))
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
    r['stderr_as_control'] = err == open(CTRL_ERR, 'rb').read()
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
    r.update(judge(run_ok, True, r['stderr_as_control'], r['symbols']['ok'], r['sections'], r['l1'], r['placements'], r['function_sizes'],
                   r['functions'], r['text_places'], global_ok))
    return r


def cmd_compare(out):
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['control_sha_ok'] = sha(CTRL) == CTRL_SHA_FULL
    S['main_sha_ok'] = sha(MAIN) == MAIN_SHA
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    fp = [open(x).read() for x in FP900]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP899).read()
    S['global_ok'] = S['control_sha_ok'] and S['main_sha_ok'] and S['image_sha_ok'] and S['fingerprints_ok']
    S['rows'] = [run_row(O, v, S['global_ok']) for v in VIDS]
    S['statuses'] = {r['vid']: r['status'] for r in S['rows']}
    S['chosen'] = choose({r['vid']: r for r in S['rows']}, S['global_ok'])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=900, base=BASE, main_file=[MAIN, sha(MAIN)], nextmach=[NEXTMACH, sha(NEXTMACH)], control=[CTRL, sha(CTRL)],
                   control_stderr=[CTRL_ERR, sha(CTRL_ERR)], image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   fingerprints={x: sha(x) for x in FP900 + (FP899,)}, tag=TAG, arms={v: [IF] + FIRST + [COND[v]] + ACCESS for v in VIDS},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_vfs.py', 'm5_sparc_kfork.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                  'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only (m68k and x86 compile the 07 main file); probe stages only, 07 unchanged; the control is not recompiled '
                          '(same base file, same tools); STABS not judged; __bss placement not judged here; the #if sparc arm is inferred from the '
                          'bytes and NeXTMach mk-108.1/bsd/vfs.c:144-148; byte agreement is not proof of the original source (the access condition form)',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], fingerprints_ok=S['fingerprints_ok'], statuses=S['statuses'], chosen=S['chosen'],
                          rows=[{k: r.get(k) for k in ('vid', 'status_line', 'stderr_as_control', 'l1', 'placements')} for r in S['rows']]), indent=1))


# ---- plan 901 (D224): the v01 text in the SPARC overlay, one compile from m3p901-stage; __bss by the plan 825 method ----
ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p901-cc', '08_build/runs/tools/m3p901-stage', 'V901__L2_328__vfs.o'
ADOPT_GATES = '08_build/artifacts/m3p901/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
KEY = OUT0
LOCKF_ADOPT = '09_validation/reconstruction/m5-sparc-lockf-adopt-20261116.json'
VNPAGER_ADOPT = '09_validation/reconstruction/m5-sparc-vnpager-adopt-20261116.json'
PROBE900_REC = '09_validation/reconstruction/m5-sparc-vfs-20261116.json'
DATA0 = 0xf010bd88                                     # plan 901: the __data place found by the plan 900 probe
OVL_SHA = '54a44820387cad1456e6022361299e26375cf1bb6a932592182ecc8767ce21e5'
PROV_CITE = 'mk-108.1/bsd/vfs.c:144-148 (smount VROOT test)'
PROV_NOTICE = "notices in the file (D013; license judgement is the user's); the access check line of the SPARC arm is authored from the original bytes (D024)"


def changes_901():
    """the recorded OBJECT_MATCH changes after plan 841, in order: changes_899 and the plan 899 change (ufs_lockf, the usual form)."""
    import m5_sparc_lockf as LK
    ch = json.load(open(LOCKF_ADOPT))['summary']['object_match']['changed']
    assert ch == {LK.KEY: ['NOT_MATCH', 'OBJECT_MATCH']}, ch
    return LK.changes_899() + [ch]


def cbi_901(cbi_893_set, vfs_summary, vfs_key):
    """plan 901: the CODE+BSS_INFERRED set after plan 901: the plan 893 set and vfs when this record classifies it so (and its L1
    verdict stays NOT_MATCH)."""
    assert vfs_key not in cbi_893_set
    if vfs_summary['classification'] != 'CODE+BSS_INFERRED':
        return set(cbi_893_set)
    assert vfs_summary['l1']['verdict'] == 'NOT_MATCH'
    return set(cbi_893_set) | {vfs_key}


def bss_candidates901(zf_objects, mrec, mkey, nrec, nkey, crec, ckey, krec, kkey, vrec, vkey, cbi, key):
    """the 26 earlier __bss candidates (lo, hi, object): the plan 825 21 + miniMon + nfs_vnodeops (m5_sparc_mclock.bss_candidates),
    mach_clock, kern_proc and vnode_pager from their records; asserted complete: 26, no duplicate key, the keys = the CBI set, key not among them."""
    import m5_sparc_mclock as MC
    others = (MC.bss_candidates(zf_objects, mrec, mkey, nrec, nkey) + [tuple(int(x, 16) for x in crec['bss']['candidate']) + (ckey,)]
              + [tuple(int(x, 16) for x in krec['bss']['candidate']) + (kkey,)] + [tuple(int(x, 16) for x in vrec['bss']['candidate']) + (vkey,)])
    keys = [x[2] for x in others]
    assert len(others) == 26 and len(set(keys)) == 26 and set(keys) == set(cbi) and key not in keys, (len(others), len(set(keys)))
    return others


def bss_classify901(l1_bss_only, checks, problems, overlap, negative_detected, records):
    """plan 901.4: the plan 893 classification (the plan 825 checks + no_candidate_overlap, split_single, conclude)."""
    import m5_sparc_vnpager as VN
    return VN.bss_classify(l1_bss_only, checks, problems, overlap, negative_detected, records)


def provenance_ok901(rows, main_sha, ovl_sha):
    return (len(rows) == 1 and len(rows[0]) == 7 and rows[0][1] == 'nextmach+derived'
            and 'https://github.com/johnsonjh/NeXTMach.git f6bdb9c3268f0eadc545d41bcc0564453b17001e' in rows[0][2] and ('SHA-256 ' + main_sha) in rows[0][2]
            and all(d in rows[0][2] for d in ('D013', 'D024', 'D224')) and rows[0][3] == PROV_CITE and rows[0][4] == PROV_NOTICE
            and ('file SHA-256 ' + ovl_sha) in rows[0][5])


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 901 (D224): the vfs.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
    print(p)


def cmd_adopt_compare(out):
    import macho_obj
    import zerofill_sparc as Z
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
    pdir = os.path.join('08_build/runs', RID % 'v01')
    probe = os.path.join(pdir, 'out', OUT % 'v01')
    S = collections.OrderedDict()
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = os.path.exists(os.path.join(rdir, 'DONE')) and open(os.path.join(rdir, 'DONE')).read().split()[:1] == [ADOPT_RUN]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['tools'] = (open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
                    == open(os.path.join(pdir, 'tools.actual')).read() == open(CTRL_TOOLS).read())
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
    S['stderr_equal_to_plan900_run_and_control'] = err == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() == open(CTRL_ERR, 'rb').read()
    S['file_identical_to_plan900_v01_probe'] = sha(p) == sha(probe)
    S['l1'] = Q.l1(O, p)
    S['l1_bss_only'] = S['l1']['reasons'] == BSS_ONLY and all(f[1] != 'DIFF' for f in S['l1']['not_match_functions'])
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    sy = obj_symbols(macho_obj.parse(open(p, 'rb').read()))
    S['text_places'] = sorted((n, v_) for n, k, ss, e, v_ in sy if e and k == 'SECT' and ss == '__text')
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
    S['provenance_ok'] = provenance_ok901(prov, sha(MAIN), sha(OVL_FILE))
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    # bss: the plan 825 analysis of this object, then the overlap with the 26 earlier candidates
    zr = Z.analyse(O, KEY, p)
    zf = json.load(open(MM.ZEROFILL))
    mrec = json.load(open(MC.MINIMON_ADOPT))['summary']
    nrec = json.load(open(VB.NFSVN_REC))['summary']
    crec = json.load(open(VN.MCLOCK_ADOPT))['summary']
    krec = json.load(open(VN.KPROC_ADOPT))['summary']
    vrec = json.load(open(VNPAGER_ADOPT))['summary']
    assert crec['classification'] == krec['classification'] == vrec['classification'] == 'CODE+BSS_INFERRED'
    cbi = VN.cbi_893(KP.cbi_884(MC.cbi_882(VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, nrec, N.KEY), crec, MC.KEY), krec, KP.KEY), vrec, VN.KEY)
    others = bss_candidates901(zf['objects'], mrec, MM.KEY, nrec, N.KEY, crec, MC.KEY, krec, KP.KEY, vrec, VN.KEY, cbi, KEY)
    over = MM.overlaps(zr['candidate'], others) if 'candidate' in zr else None
    bc = bss_classify901(S['l1_bss_only'], zr['checks'], zr['problems'], over, zr['negative_check']['detected'], zr['records'])
    S['bss'] = dict(candidate=[hex(x) for x in zr.get('candidate', [])], references=zr['references'], kinds=zr['kinds'], checks=dict(bc['checks']),
                    overlapping=over, neighbours=[[hex(lo), hex(hi), n] for lo, hi, n in sorted(others)
                                                  if 'candidate' in zr and (hi == zr['candidate'][0] or lo == zr['candidate'][1])],
                    negative_check=zr['negative_check'], checks_ok=bc['checks_ok'], split_single=bc['split_single'], conclusion=bc['conclusion'])
    S['classification'] = bc['classification']
    v = N.apply_changes(MM.verdicts_now(), changes_901())
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res and len(cbi) == 26
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi_901(cbi, S, KEY), res)
    S['object_match'] = dict(before=before, after=after, changed={})
    S['tally'] = dict(before=before, after=after, verdict=S['l1']['verdict'], classification=S['classification'])
    bss0 = int(S['bss']['candidate'][0], 16) if S['bss']['candidate'] else None
    S['expected'] = (S['run_ok'] and S['stderr_equal_to_plan900_run_and_control'] and S['file_identical_to_plan900_v01_probe']
                     and S['l1']['verdict'] == 'NOT_MATCH' and S['l1_bss_only'] and S['text_places'] == sorted(TEXT_PLACES)
                     and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0), '__DATA,__bss': hex(bss0) if bss0 is not None else None}
                     and S['stage_plan'] == 901 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE and S['stage_replaced_count'] == 1
                     and S['overlay_sha_ok'] and S['gates_plan'] == 901
                     and sorted(S['gates']) == sorted(SV.GATE_NAMES + ['sparc848', 'sparc850', 'sparc853', 'sparc855', 'sparc857', 'sparc859', 'sparc861', 'sparc863',
                                                                        'sparc865', 'sparc867', 'sparc870', 'sparc872', 'sparc874', 'sparc876', 'sparc880', 'sparc882',
                                                                        'sparc884', 'sparc886', 'sparc888', 'sparc893', 'sparc896', 'sparc899'])
                     and len(S['gates']) == 48 and all(S['gates'].values()) and S['provenance_ok'] and S['modifications_rows'] == 1
                     and S['bss']['conclusion'] == 'reference-inferred' and not S['bss']['split_single'] and S['bss']['negative_check']['detected']
                     and S['bss']['candidate'] == ['0xf012f404', '0xf012f414'] and S['bss']['overlapping'] == [] and S['bss']['checks_ok']
                     and S['classification'] == 'CODE+BSS_INFERRED'
                     and before == dict(OBJECT_MATCH=184, CODE_BSS_INFERRED=26, L1_RESOLVED_MATCH=2, remaining=9, total=221)
                     and after == dict(OBJECT_MATCH=184, CODE_BSS_INFERRED=27, L1_RESOLVED_MATCH=2, remaining=8, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=901, decision='D224', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)}, nextmach={NEXTMACH: sha(NEXTMACH)},
                   objects=dict(adopted=[p, sha(p)], plan900_probe=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, bss_records=zr['records'], bss_others=[[hex(lo), hex(hi), n] for lo, hi, n in sorted(others)],
                   inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM, MC.MINIMON_ADOPT, VN.MCLOCK_ADOPT,
                                                VN.KPROC_ADOPT, VN.KEXEC_ADOPT, VNPAGER_ADOPT, KF.VNPAGER_ADOPT, '09_validation/reconstruction/m5-sparc-kfork-adopt-20261116.json',
                                                LOCKF_ADOPT, VB.NFSVN_REC, PROBE900_REC,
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
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_vfs.py', 'stage_sparc.py', 'zerofill_sparc.py', 'm5_sparc_lockf.py', 'm5_sparc_kfork.py',
                                                                  'm5_sparc_vnpager.py', 'm5_sparc_kexec.py', 'm5_sparc_vmkern.py', 'm5_sparc_kproc.py', 'm5_sparc_mclock.py',
                                                                  'm5_sparc_xdrmbuf.py', 'm5_sparc_vmres.py', 'm5_sparc_vfsdnlc.py', 'm5_sparc_kclock.py', 'm5_sparc_initmain.py',
                                                                  'm5_sparc_tcpin.py', 'm5_sparc_ufsvfsops.py', 'm5_sparc_ufsalloc.py', 'm5_sparc_ufsinode.py', 'm5_sparc_ufsdir.py',
                                                                  'm5_sparc_ufsvn.py', 'm5_sparc_vfsbio.py', 'm5_sparc_nfsvn.py', 'm5_sparc_minimon.py', 'm5_sparc_specvn.py',
                                                                  'm5_sparc_dsort.py', 'm5_sparc_probe.py', 'm5_sparc_probe2.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py')},
                   limits='SPARC only (m68k and x86 compile the 07 main file; their stages are shown unchanged by the gates, not compiled); STABS not '
                          'judged; the access condition form and #if sparc are not proven by the bytes; the __bss place is inferred from references '
                          '(plan 825 method), not read from a symbol',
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
    elif a == ['adopt-cmd']:
        cmd_adopt_cmd()
    elif len(a) == 2 and a[0] == 'adopt-compare':
        cmd_adopt_compare(a[1])
    else:
        sys.exit(__doc__)
