#!/usr/bin/env python3
"""m5_sparc_vtrip.py -- plan 911 (M5-SPARC-94): SPARC probe of bsd/net/if_vtrip.c: vtrip_control and vtrip_getbuf defined before
vtrip_input, vtrip_attach comparing unit first (line 244) and the vmtu choice of line 249 in six forms (t01-t06), all under
#if sparc arms.  One stage and one run per variant.  07 unchanged; SPARC only (m68k does not compile the file, x86 the 07 main file).
  python3 10_tools/reconstruction/m5_sparc_vtrip.py stage | cmd | collect-fail-ok COLLECT_OUTPUT | compare RECORD.json
Plan 912 (D229): adopt-cmd | adopt-compare RECORD.json for the SPARC overlay of the t01 text (run m3p912-cc).
"""
import sys, os, json, shutil, hashlib, collections, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
from m5_sparc_vmkern import strip_arms, obj_symbols
from m5_sparc_kfork import collect_fail_ok, manifest_entry

BASE = '08_build/runs/tools/m3p910-stage'
SRC = 'src/bsd/net/if_vtrip.c'
MAIN = '07_kernel/' + SRC
MAIN_SHA = 'a860dd46c9c12406b2f723be4e7889b80e45a58f6e5b5aef73a0e46fca1e0d5a'
MAIN_LINES = 419
OUT0 = 'V815__L2_313__if_vtrip.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_313__if_vtrip.o'
CTRL_SHA = 'e7461673ac1d546064bf1c3a5c34515ff3ba9daacc822c4e4c7da1d7aaa74d26'
CTRL_ERR_SHA = '0aa34088430fb4b3528ea1e71b2fdc7dee4e6e768a320ce13d87117d4eaf2c23'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p832-cc/out/_log/136.err'
WARN_LINE = 254
FP_BASE = '08_build/artifacts/m3p910/tools-post-m3p910-cc.txt'
FP911 = ('08_build/artifacts/m5p911/tools-pre.txt', '08_build/artifacts/m5p911/tools-post.txt')
VIDS = ('t01', 't02', 't03', 't04', 't05', 't06')
CHOICE = ('t01', 't02', 't03', 't05', 't06', 't04')
STAGE = '08_build/runs/tools/m5p911-%s-stage'
RID = 'm5p911-sparc-%s'
OUT = 'P911%s__L2_313__if_vtrip.o'
TAG = 'plan 911 (SPARC)'
IF_MOVE = '#if\tsparc\t/* %s: the SPARC original defines vtrip_control and vtrip_getbuf before vtrip_input */' % TAG
IF_OLD = '#if\tsparc\t/* %s: vtrip_control and vtrip_getbuf are defined before vtrip_input */' % TAG
IF_CMP = '#if\tsparc\t/* %s: the SPARC original compares unit first */' % TAG
IF_MTU = '#if\tsparc\t/* %s: the SPARC original chooses vmtu with an if/else */' % TAG
ELSE, ENDIF = '#else\t/* %s */' % TAG, '#endif\t/* %s */' % TAG
CMP_OLD, CMP_NEW = '\tif (vp->vunit != unit) {', '\tif (unit != vp->vunit) {'
MTU_OLD = '\tvmtu = vp->vmtu ? vp->vmtu : vtrip_mtu;'
MTU = {'t01': ['\tif (vp->vmtu)', '\t\tvmtu = vp->vmtu;', '\telse', '\t\tvmtu = vtrip_mtu;'],
       't02': ['\tvmtu = vp->vmtu;', '\tif (vmtu == 0)', '\t\tvmtu = vtrip_mtu;'],
       't03': ['\tif (vp->vmtu == 0)', '\t\tvmtu = vtrip_mtu;', '\telse', '\t\tvmtu = vp->vmtu;'],
       't04': None,
       't05': ['\tvmtu = vp->vmtu;', '\tif (!vmtu)', '\t\tvmtu = vtrip_mtu;'],
       't06': ['\tif (!vp->vmtu)', '\t\tvmtu = vtrip_mtu;', '\telse', '\t\tvmtu = vp->vmtu;']}
SECTIONS = [['__TEXT', '__text', 4316], ['__DATA', '__data', 229], ['__TEXT', '__const', 55]]
TEXT0 = 0xf002a91c
ORIG_FUNCS = [('_SRHash', 44), ('_SRIsEqual', 52), ('_vtrip_output', 616), ('_vtrip_control', 324), ('_vtrip_getbuf', 112), ('_vtrip_input', 1896),
              ('_vtrip_attach', 536), ('_vtrip_config', 36), ('_nullsap_input', 512), ('_llc_reply', 28), ('_llc_send', 160)]
assert sum(s for _, s in ORIG_FUNCS) == 4316
TEXT_PLACES = sorted((n, sum(s for _, s in ORIG_FUNCS[:i])) for i, (n, _) in enumerate(ORIG_FUNCS))


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_vtrip.py) ----
def edit(main_text, vid):
    """the four arm groups over the pinned 07 main file. Returns (text, {07 line: new line})."""
    assert vid in VIDS, vid
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '', 'lines'
    assert 'sparc' not in main_text and 'plan 91' not in main_text, 'already edited'
    assert L[160] == '' and L[161] == 'static int' and L[162] == 'vtrip_input(', 'anchors'
    assert L[243] == CMP_OLD and L.count(CMP_OLD) == 1 and L[248] == MTU_OLD and L.count(MTU_OLD) == 1, 'anchors'
    assert L[285] == '}' and L[286] == '' and L[287] == 'static int' and L[288] == 'vtrip_control(' and L[321] == 'static netbuf_t' and L[322] == 'vtrip_getbuf(', 'anchors'
    assert L[338] == '}' and L[339] == '' and L[340] == 'int' and L[341] == 'nullsap_input(', 'anchors'
    defs = L[287:339]                                                     # 07 lines 288-339
    groups = [(287, 53, [IF_OLD, ELSE] + L[286:339] + [ENDIF]),           # 07 lines 287-339 (the blank before and the two definitions)
              (244, 1, [IF_CMP, CMP_NEW, ELSE, CMP_OLD, ENDIF]),
              (162, 0, [IF_MOVE] + defs + ['', ENDIF])]
    if MTU[vid]:
        groups.append((249, 1, [IF_MTU] + MTU[vid] + [ELSE, MTU_OLD, ENDIF]))
    N = list(L)
    for k, n, new in sorted(groups, reverse=True):
        N = N[:k - 1] + new + N[k - 1 + n:]
    t = '\n'.join(N)
    back, src = strip_arms(t, 'sparc', TAG)
    assert back == main_text
    return t, {k + 1: src[k] for k in range(len(src))}


def sparc_view(text):
    """the SPARC side: arms kept, #else sides and the marker lines dropped."""
    out, mode = [], None
    for l in text.split('\n'):
        if TAG in l:
            mode = {'#if': 'arm', '#el': 'else', '#en': None}[l[:3]]
            continue
        if mode != 'else':
            out.append(l)
    return out


def expected_stderr(ctrl_err, lmap):
    s = ctrl_err.decode('latin1')
    assert re.findall(r'if_vtrip\.c:(\d+):', s) == [str(WARN_LINE)] and s.count('warning:') == 1 and 'error' not in s, s
    return s.replace('if_vtrip.c:%d:' % WARN_LINE, 'if_vtrip.c:%d:' % lmap[WARN_LINE]).encode('latin1')


def symbol_gate(ctrl, new):
    """the same non-STABS symbols as the control (name, kind, section, binding; no duplicate); the __data / __const symbol
    offsets and the COMMON sizes as in the control; __text offsets are left to the support judgment."""
    key = lambda s: sorted((n, k, ss, e) for n, k, ss, e, v in s)
    fixed = lambda s: sorted((n, k, ss, e, v) for n, k, ss, e, v in s if not (k == 'SECT' and ss == '__text') and k != 'UNDF')
    names = [n for n, *_ in new]
    R = dict(names_kinds=key(new) == key(ctrl), fixed=fixed(new) == fixed(ctrl), unique=len(names) == len(set(names)), count=len(new))
    R['ok'] = R['names_kinds'] and R['fixed'] and R['unique'] and len(ctrl) == 73
    return R


def judge(run_ok, compiled, stderr_ok, symbols_ok, sections, l1, placements, text_places, functions, global_ok):
    if not run_ok or not global_ok:
        return dict(status='invalid', gates_ok=False, supported=False)
    if not compiled:
        return dict(status='compile failed', gates_ok=False, supported=False)
    if not (stderr_ok and symbols_ok):
        return dict(status='invalid', gates_ok=False, supported=False)
    tf = [f for f in functions if f['section'] == '__TEXT,__text']
    sup = (l1['verdict'] == 'OBJECT_MATCH' and not l1['reasons'] and placements.get('__TEXT,__text') == hex(TEXT0)
           and placements.get('__DATA,__data') is not None and placements.get('__TEXT,__const') is not None
           and sections == SECTIONS and text_places == TEXT_PLACES and len(functions) == 14
           and [f['names'][0] for f in tf] == [n for n, _ in ORIG_FUNCS] and [f['range'][1] - f['range'][0] for f in tf] == [s for _, s in ORIG_FUNCS]
           and all(f['verdict'] == 'MATCH' and not f['bytes'] and not f['refs_differ'] and not f['refs_unverified'] for f in functions))
    return dict(status='supported' if sup else 'not supported', gates_ok=True, supported=sup)


def choose(statuses, global_ok):
    if not global_ok:
        return []
    return [v for v in CHOICE if statuses.get(v) == 'supported']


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
        json.dump(dict(plan=911, vid=v, base=BASE, stage=st, changed={SRC: [bw[SRC], vw[SRC]]}), open(st + '.manifest.json', 'w'), indent=1)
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
            f.write('# plan 911 (%s): the if_vtrip.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (v, P.CMDS['sparc'], ' '.join(u), OUT % v))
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
    chk['stage_file'] = stm['plan'] == 911 and stm['vid'] == v and stm['changed'][SRC][1] == sha(os.path.join(st, SRC))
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
    lmap = edit(open(MAIN, encoding='latin1').read(), v)[1]
    r['warn_line'] = lmap[WARN_LINE]
    r['stderr_as_expected'] = err == expected_stderr(open(CTRL_ERR, 'rb').read(), lmap)
    ob, cb = macho_obj.parse(open(p, 'rb').read()), macho_obj.parse(open(CTRL, 'rb').read())
    r['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    sy = obj_symbols(ob)
    r['symbols'] = symbol_gate(obj_symbols(cb), sy)
    r['text_places'] = sorted((n, v_) for n, k, ss, e, v_ in sy if k == 'SECT' and ss == '__text')
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    r['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    r['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
    r['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']), data_sections=f['data_sections']) for f in c['functions']]
    r.update(judge(run_ok, True, r['stderr_as_expected'], r['symbols']['ok'], r['sections'], r['l1'], r['placements'], r['text_places'], r['functions'], global_ok))
    return r


def cmd_compare(out):
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['control_sha_ok'] = sha(CTRL) == CTRL_SHA and sha(CTRL_ERR) == CTRL_ERR_SHA
    S['main_sha_ok'] = sha(MAIN) == MAIN_SHA
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    fp = [open(x).read() for x in FP911]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read()
    S['global_ok'] = S['control_sha_ok'] and S['main_sha_ok'] and S['image_sha_ok'] and S['fingerprints_ok']
    S['rows'] = [run_row(O, v, S['global_ok']) for v in VIDS]
    S['statuses'] = {r['vid']: r['status'] for r in S['rows']}
    S['supported'] = choose(S['statuses'], S['global_ok'])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=911, base=BASE, main_file=[MAIN, sha(MAIN)], control=[CTRL, sha(CTRL)], control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), fingerprints={x: sha(x) for x in FP911 + (FP_BASE,)}, tag=TAG,
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_vtrip.py', 'm5_sparc_kfork.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                  'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only (m68k does not compile if_vtrip.c, x86 compiles the 07 main file); probe stages only, 07 unchanged; the control is not '
                          'recompiled; STABS not judged; the forms are probes: byte agreement does not fix the original spelling',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], statuses=S['statuses'], supported=S['supported'],
                          rows=[{k: r.get(k) for k in ('vid', 'status_line', 'warn_line', 'stderr_as_expected', 'l1', 'placements')} for r in S['rows']]), indent=1))


# ---- plan 912 (D229): the t01 text in the SPARC overlay, one compile from m3p912-stage ----
ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p912-cc', '08_build/runs/tools/m3p912-stage', 'V912__L2_313__if_vtrip.o'
ADOPT_GATES = '08_build/artifacts/m3p912/gates/gates.json'
KEY = OUT0
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
OVL_SHA = '55393b9c8d80ebfff5e444f428be825dde9ea8227b861df2882b847cfccbae4d'
PROBE_RUN = 'm5p911-sparc-t01'
PROBE_OBJ = '08_build/runs/m5p911-sparc-t01/out/P911t01__L2_313__if_vtrip.o'
PROBE911_REC = '09_validation/reconstruction/m5-sparc-vtrip-911-20261116.json'
DLABEL_ADOPT = '09_validation/reconstruction/m5-sparc-dlabel-adopt-20261116.json'
VFS_ADOPT = '09_validation/reconstruction/m5-sparc-vfs-adopt-20261116.json'
MLOADER_ADOPT = '09_validation/reconstruction/m5-sparc-mloader-adopt-20261116.json'
KMSG_ADOPT = '09_validation/reconstruction/m5-sparc-kmsg-adopt-20261116.json'
KEXIT_ADOPT = '09_validation/reconstruction/m5-sparc-kexit-adopt-20261116.json'
PROV_ARM = '; the SPARC arms (plan 912) are authored from the SPARC original bytes (D024, plan 911 t01)'
GATES912 = ['sparc848', 'sparc850', 'sparc853', 'sparc855', 'sparc857', 'sparc859', 'sparc861', 'sparc863', 'sparc865', 'sparc867', 'sparc870', 'sparc872',
            'sparc874', 'sparc876', 'sparc880', 'sparc882', 'sparc884', 'sparc886', 'sparc888', 'sparc893', 'sparc896', 'sparc899', 'sparc901', 'sparc904',
            'sparc906', 'sparc908', 'sparc910']
ADOPT_PLACES = {'__TEXT,__text': hex(TEXT0), '__DATA,__data': '0xf010c240', '__TEXT,__const': '0xf00f4c98'}


def changes_912(vfs_changed, mloader_changed, kmsg_changed, kexit_changed, dlabel_changed):
    """the recorded OBJECT_MATCH changes after plan 841, in order: changes_910 and the plan 910 change (disk_label, the whole changed
    dictionary)."""
    import m5_sparc_dlabel as DL
    assert dlabel_changed == {'V815__L2_203__disk_label.o': ['NOT_MATCH', 'OBJECT_MATCH']}, dlabel_changed
    return DL.changes_910(vfs_changed, mloader_changed, kmsg_changed, kexit_changed) + [dlabel_changed]


def provenance_ok912(rows, main_sha, ovl_sha, main_row):
    """plan 912.2: exactly one row of the overlay with seven fields, kind authored as the 07 main row; the main row's revision field
    followed by the 07 SHA and D024, D027, D054, D229; the main row's citation; the main row's notice followed by the plan 912
    sentence; plan 912 (D229), the diff and the overlay SHA in the changes field; the two records in the evidence field."""
    return (len(rows) == 1 and len(rows[0]) == 7 and len(main_row) == 7 and main_row[1] == rows[0][1] == 'authored'
            and rows[0][2].startswith(main_row[2]) and ('SHA-256 ' + main_sha) in rows[0][2] and all(d in rows[0][2] for d in ('D024', 'D027', 'D054', 'D229'))
            and rows[0][3] == main_row[3] and rows[0][4] == main_row[4] + PROV_ARM
            and ('file SHA-256 ' + ovl_sha) in rows[0][5] and 'plan 912 (D229)' in rows[0][5] and 'diff 06_reconstruction/evidence/sparc-if_vtrip.diff' in rows[0][5]
            and rows[0][6] == PROBE911_REC + '; 09_validation/reconstruction/m5-sparc-vtrip-adopt-20261116.json')


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 912 (D229): the if_vtrip.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
    print(p)


def cmd_adopt_compare(out):
    import macho_obj
    import m5_sparc_probe2 as Q
    import m5_sparc_minimon as MM
    import m5_sparc_specvn as SV
    import m5_sparc_nfsvn as N
    import m5_sparc_vfsbio as VB
    import m5_sparc_mclock as MC
    import m5_sparc_kproc as KP
    import m5_sparc_vnpager as VN
    import m5_sparc_kfork as KF
    import m5_sparc_vfs as VF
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
    perr = open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read()
    want = expected_stderr(open(CTRL_ERR, 'rb').read(), edit(open(MAIN, encoding='latin1').read(), 't01')[1])
    S['stderr_as_expected'] = err == perr == want and b'if_vtrip.c:320:' in err
    S['file_identical_to_plan911_t01_probe'] = sha(p) == sha(PROBE_OBJ)          # recorded, not required
    S['canon_sig_equal_to_plan911_t01_probe'] = P.canon(p) == P.canon(PROBE_OBJ) and P.obj_sig(p) == P.obj_sig(PROBE_OBJ)
    S['l1'] = Q.l1(O, p)
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    S['functions'] = [[f['names'][0], f['section'], f['verdict']] for f in c['functions']]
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
    mrow = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l.startswith(MAIN + '\t')]
    S['provenance_ok'] = provenance_ok912(prov, sha(MAIN), sha(OVL_FILE), mrow[0] if len(mrow) == 1 else [])
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    zf = json.load(open(MM.ZEROFILL))
    nrec = json.load(open(VB.NFSVN_REC))['summary']
    crec = json.load(open(VN.MCLOCK_ADOPT))['summary']
    krec = json.load(open(VN.KPROC_ADOPT))['summary']
    vrec = json.load(open(VF.VNPAGER_ADOPT))['summary']
    frec = json.load(open(VFS_ADOPT))['summary']
    assert crec['classification'] == krec['classification'] == vrec['classification'] == frec['classification'] == 'CODE+BSS_INFERRED'
    cbi893 = VN.cbi_893(KP.cbi_884(MC.cbi_882(VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, nrec, N.KEY), crec, MC.KEY), krec, KP.KEY), vrec, VN.KEY)
    cbi = VF.cbi_901(cbi893, frec, VF.KEY)
    ch = changes_912(frec['object_match']['changed'], json.load(open(MLOADER_ADOPT))['summary']['object_match']['changed'],
                     json.load(open(KMSG_ADOPT))['summary']['object_match']['changed'], json.load(open(KEXIT_ADOPT))['summary']['object_match']['changed'],
                     json.load(open(DLABEL_ADOPT))['summary']['object_match']['changed'])
    S['changes_count'] = len(ch)
    v = N.apply_changes(MM.verdicts_now(), ch)
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res and len(cbi) == 27
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi, res)
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['l1']['verdict']]})
    S['expected'] = (S['run_ok'] and S['stderr_as_expected'] and S['canon_sig_equal_to_plan911_t01_probe']
                     and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons'] and S['placements'] == ADOPT_PLACES
                     and len(S['functions']) == 14 and all(x[2] == 'MATCH' for x in S['functions'])
                     and [x[0] for x in S['functions'] if x[1] == '__TEXT,__text'] == [n for n, _ in ORIG_FUNCS]
                     and S['stage_plan'] == 912 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE and S['stage_replaced_count'] == 1
                     and S['overlay_sha_ok'] and S['gates_plan'] == 912
                     and sorted(S['gates']) == sorted(SV.GATE_NAMES + GATES912) and len(S['gates']) == 53 and all(S['gates'].values())
                     and S['provenance_ok'] and S['modifications_rows'] == 1 and S['changes_count'] == 22
                     and before == dict(OBJECT_MATCH=188, CODE_BSS_INFERRED=27, L1_RESOLVED_MATCH=2, remaining=4, total=221)
                     and after == dict(OBJECT_MATCH=189, CODE_BSS_INFERRED=27, L1_RESOLVED_MATCH=2, remaining=3, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=912, decision='D229', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)},
                   objects=dict(adopted=[p, sha(p)], plan911_probe=[PROBE_OBJ, sha(PROBE_OBJ)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G,
                   inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM, MC.MINIMON_ADOPT, VN.MCLOCK_ADOPT,
                                                VN.KPROC_ADOPT, VN.KEXEC_ADOPT, VF.VNPAGER_ADOPT, KF.VNPAGER_ADOPT, '09_validation/reconstruction/m5-sparc-kfork-adopt-20261116.json',
                                                VF.LOCKF_ADOPT, VFS_ADOPT, MLOADER_ADOPT, KMSG_ADOPT, KEXIT_ADOPT, DLABEL_ADOPT, VB.NFSVN_REC, PROBE911_REC,
                                                '09_validation/reconstruction/m5-sparc-dlabel-909-20261116.json',
                                                '09_validation/reconstruction/m5-sparc-kexit-907-20261116.json', '09_validation/reconstruction/m5-sparc-mloader-903-20261116.json',
                                                '09_validation/reconstruction/m5-sparc-kmsg-905-20261116.json',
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
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_vtrip.py', 'm5_sparc_dlabel.py', 'm5_sparc_kexit.py', 'm5_sparc_kmsg.py', 'm5_sparc_mloader.py',
                                                                  'stage_sparc.py', 'm5_sparc_vfs.py', 'm5_sparc_lockf.py', 'm5_sparc_kfork.py',
                                                                  'm5_sparc_vnpager.py', 'm5_sparc_kexec.py', 'm5_sparc_vmkern.py', 'm5_sparc_kproc.py', 'm5_sparc_mclock.py',
                                                                  'm5_sparc_xdrmbuf.py', 'm5_sparc_vmres.py', 'm5_sparc_vfsdnlc.py', 'm5_sparc_kclock.py', 'm5_sparc_initmain.py',
                                                                  'm5_sparc_tcpin.py', 'm5_sparc_ufsvfsops.py', 'm5_sparc_ufsalloc.py', 'm5_sparc_ufsinode.py', 'm5_sparc_ufsdir.py',
                                                                  'm5_sparc_ufsvn.py', 'm5_sparc_vfsbio.py', 'm5_sparc_nfsvn.py', 'm5_sparc_minimon.py', 'm5_sparc_specvn.py',
                                                                  'm5_sparc_dsort.py', 'm5_sparc_probe.py', 'm5_sparc_probe2.py', 'm5_sparc_probe3.py', 'l1_sparc.py', 'l1_compare.py',
                                                                  'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only (m68k does not compile if_vtrip.c, x86 compiles the 07 main file; their stages are shown unchanged by the gates, not compiled); STABS not '
                          'judged (canon and obj_sig equal to the plan 911 t01 object are required); byte agreement is not proof of the original source spelling',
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
