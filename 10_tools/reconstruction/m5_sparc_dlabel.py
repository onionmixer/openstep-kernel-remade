#!/usr/bin/env python3
"""m5_sparc_dlabel.py -- plan 909 (M5-SPARC-92): SPARC probe of driverkit/disk_label.c: the byte helpers in the Darwin 0.1
ppc form (byte copies, no swap) under #if sparc, instead of the i386 swap form that 07 follows.  One stage and one run.
The probe leaves 07 unchanged; SPARC only (m68k does not compile the file, x86 compiles the 07 main file).
  python3 10_tools/reconstruction/m5_sparc_dlabel.py stage | cmd | collect-fail-ok COLLECT_OUTPUT | compare RECORD.json
Plan 910 (D228): the b01 text is in 07_kernel/v183.34/sparc/src/driverkit/disk_label.c (markers plan 910 (SPARC), with a comment-only head
arm carrying the D030 note); run m3p910-cc
  python3 10_tools/reconstruction/m5_sparc_dlabel.py adopt-cmd | adopt-compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_probe2 as Q
from m5_sparc_vmkern import strip_arms, obj_symbols
from m5_sparc_kfork import collect_fail_ok, manifest_entry

BASE = '08_build/runs/tools/m3p908-stage'
SRC = 'src/driverkit/disk_label.c'
MAIN = '07_kernel/' + SRC
MAIN_SHA = '09ec0f0e9a1dd64fb08f741aedf67aebc86535de5439ce0559c5aac4d15de42b'
MAIN_LINES = 230
PPC = '01_resources/upstream/darwin01/driverkit-1/libDriver/ppc/disk_label.c'
OUT0 = 'V815__L2_203__disk_label.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_203__disk_label.o'
CTRL_SHA_FULL = '0717273727a4bcd065e87aa1fc247b4a45b2a23a4e165c7964b97b808bb41cc6'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p832-cc/out/_log/96.err'
FP_BASE = '08_build/artifacts/m3p908/tools-post-m3p908-cc.txt'
FP909 = ('08_build/artifacts/m5p909/tools-pre.txt', '08_build/artifacts/m5p909/tools-post.txt')
VIDS = ('b01',)
STAGE = '08_build/runs/tools/m5p909-%s-stage'
RID = 'm5p909-sparc-%s'
OUT = 'P909%s__L2_203__disk_label.o'
TAG = 'plan 909 (SPARC)'
IF = '#if\tsparc\t/* %s: the SPARC original copies the packed fields byte by byte (no swap; Darwin 0.1 ppc form) */' % TAG
ELSE, ENDIF = '#else\t/* %s */' % TAG, '#endif\t/* %s */' % TAG
ARM = ['static __inline__ void get_short(const char *src, char *dest)', '{', '\tdest[0] = src[0];', '\tdest[1] = src[1];', '}', '',
       'static __inline__ void get_word(const char *src, char *dest)', '{', '\tdest[0] = src[0];', '\tdest[1] = src[1];', '\tdest[2] = src[2];',
       '\tdest[3] = src[3];', '}', '', 'static __inline__ void put_char(const char *src, char *dest)', '{', '\t*dest = *src;', '}', '',
       'static __inline__ void put_short(const char *src, char *dest)', '{', '\tdest[0] = src[0];', '\tdest[1] = src[1];', '}', '',
       'static __inline__ void put_word(const char *src, char *dest)', '{', '\tdest[0] = src[0];', '\tdest[1] = src[1];', '\tdest[2] = src[2];',
       '\tdest[3] = src[3];', '}']
NEW_LINES = MAIN_LINES + len(ARM) + 3
MARKS = [23, 23 + len(ARM) + 1, 23 + len(ARM) + 1 + 28 + 1]
TEXT0, TEXT_LEN = 0xf00e03f0, 3872
ORIG_FUNCS = [('_get_partition', 204), ('_get_disktab', 672), ('_get_dl_un', 76), ('_get_disk_label', 984),
              ('_put_partition', 204), ('_put_disktab', 672), ('_put_dl_un', 76), ('_put_disk_label', 984)]
assert sum(s for _, s in ORIG_FUNCS) == TEXT_LEN
TEXT_PLACES = [(n, sum(s for _, s in ORIG_FUNCS[:i])) for i, (n, _) in enumerate(ORIG_FUNCS)]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_dlabel.py) ----
def edit(main_text):
    """b01: over 07 lines 23-50 (get_short, get_word, put_char, put_short, put_word) an #if sparc arm with the byte-copy form;
    the 07 lines under #else.  Returns (text, {07 line: new line})."""
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == MAIN_SHA, 'pinned 07 main file'
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '', 'lines'
    assert 'sparc' not in main_text and 'plan 90' not in main_text, 'already edited'
    assert L[22] == 'static __inline__ void get_short(const char *src, char *dest)' and L[49] == '}' and L[50] == '' and L[51] == '', 'anchors'
    assert L[45] == 'static __inline__ void put_word(const char *src, char *dest)' and L[21] == '' and L.count(L[22]) == 1, 'anchors'
    N = L[:22] + [IF] + ARM + [ELSE] + L[22:50] + [ENDIF] + L[50:]
    t = '\n'.join(N)
    assert len(N) == NEW_LINES + 1 and [i + 1 for i, l in enumerate(N) if TAG in l] == MARKS
    back, src = strip_arms(t, 'sparc', TAG)
    assert back == main_text
    return t, {k + 1: src[k] for k in range(len(src))}


def sparc_side(text):
    """the arm lines of an edited text (between the #if and #else markers)."""
    L = text.split('\n')
    i, e = L.index(IF), L.index(ELSE)
    return L[i + 1:e]


def ppc_block(ppc_text):
    """the Darwin 0.1 ppc lines 44-75 with inline written __inline__ (the 07 spelling)."""
    P_ = ppc_text.split('\n')
    assert P_[43].startswith('static inline void get_short') and P_[74] == '}' and P_[75] == ''
    return [l.replace('static inline void', 'static __inline__ void') for l in P_[43:75]]


def symbol_gate(ctrl, new):
    """validity only (no text places): the eight external __text definitions and the external undefined _bcopy, as in the
    control; nothing else (no local, COMMON, data, ABS or other kind); no duplicate names."""
    def pick(s):
        return dict(text_ext=sorted(n for n, k, ss, e, v in s if k == 'SECT' and ss == '__text' and e),
                    undefined=sorted((n, e) for n, k, ss, e, v in s if k == 'UNDF'),
                    other=sorted((n, k, ss, e) for n, k, ss, e, v in s if not (k == 'SECT' and ss == '__text' and e) and k != 'UNDF'))
    R, C = pick(new), pick(ctrl)
    names = [n for n, *_ in new]
    R['ok'] = (R['text_ext'] == C['text_ext'] == sorted(n for n, _ in ORIG_FUNCS) and R['undefined'] == C['undefined'] == [('_bcopy', True)]
               and R['other'] == C['other'] == [] and len(names) == len(set(names)))
    return R


def judge(run_ok, compiled, stderr_ok, symbols_ok, sections, l1, placements, function_sizes, functions, text_places, global_ok):
    """plan 909.3: 'invalid' (a validity gate false), 'compile failed', else 'supported' or 'not supported'."""
    if not run_ok or not global_ok:
        return dict(status='invalid', gates_ok=False, supported=False)
    if not compiled:
        return dict(status='compile failed', gates_ok=False, supported=False)
    if not (stderr_ok and symbols_ok):
        return dict(status='invalid', gates_ok=False, supported=False)
    sup = (l1['verdict'] == 'OBJECT_MATCH' and not l1['reasons'] and placements == {'__TEXT,__text': hex(TEXT0)}
           and sections == [['__TEXT', '__text', TEXT_LEN]] and function_sizes == [list(x) for x in ORIG_FUNCS] and text_places == sorted(TEXT_PLACES)
           and len(functions) == len(ORIG_FUNCS) and [f['names'][0] for f in functions] == [n for n, _ in ORIG_FUNCS]
           and all(f['verdict'] == 'MATCH' and not f['bytes'] and not f['refs_differ'] and not f['refs_unverified'] for f in functions))
    return dict(status='supported' if sup else 'not supported', gates_ok=True, supported=sup)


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
        n, _ = edit(open(p, encoding='latin1').read())
        assert sparc_side(n) == ppc_block(open(PPC, encoding='latin1').read())
        with open(p, 'w', encoding='latin1', newline='') as f:
            f.write(n)
        vw = P.walk(st)
        assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
        json.dump(dict(plan=909, vid=v, base=BASE, stage=st, changed={SRC: [bw[SRC], vw[SRC]]}), open(st + '.manifest.json', 'w'), indent=1)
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
            f.write('# plan 909 (%s): the disk_label.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (v, P.CMDS['sparc'], ' '.join(u), OUT % v))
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
    chk['stage_file'] = stm['plan'] == 909 and stm['vid'] == v and stm['changed'][SRC][1] == sha(os.path.join(st, SRC))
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
    assert out.endswith('.json') and not os.path.exists(out), out
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['control_sha_ok'] = sha(CTRL) == CTRL_SHA_FULL
    S['main_sha_ok'] = sha(MAIN) == MAIN_SHA
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    fp = [open(x).read() for x in FP909]
    S['fingerprints_ok'] = fp[0] == fp[1] == open(FP_BASE).read()
    S['global_ok'] = S['control_sha_ok'] and S['main_sha_ok'] and S['image_sha_ok'] and S['fingerprints_ok']
    S['rows'] = [run_row(O, v, S['global_ok']) for v in VIDS]
    S['statuses'] = {r['vid']: r['status'] for r in S['rows']}
    S['supported'] = [v for v in VIDS if S['statuses'][v] == 'supported' and S['global_ok']]
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=909, base=BASE, main_file=[MAIN, sha(MAIN)], ppc=[PPC, sha(PPC)], control=[CTRL, sha(CTRL)],
                   control_stderr=[CTRL_ERR, sha(CTRL_ERR)], image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   fingerprints={x: sha(x) for x in FP909 + (FP_BASE,)}, tag=TAG, arm=[IF] + ARM + [ELSE],
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_dlabel.py', 'm5_sparc_kfork.py', 'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                  'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py')},
                   limits='SPARC only (m68k does not compile disk_label.c, x86 compiles the 07 main file); probe stage only, 07 unchanged; the control is '
                          'not recompiled (same base file, same tools); STABS not judged; byte agreement is not proof of the original source (Darwin ancestry not shown)',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], fingerprints_ok=S['fingerprints_ok'], statuses=S['statuses'], supported=S['supported'],
                          rows=[{k: r.get(k) for k in ('vid', 'status_line', 'stderr_as_control', 'l1', 'placements', 'function_sizes')} for r in S['rows']]), indent=1))


# ---- plan 910 (D228): the b01 text in the SPARC overlay (with the D030 head arm), one compile from m3p910-stage ----
ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p910-cc', '08_build/runs/tools/m3p910-stage', 'V910__L2_203__disk_label.o'
ADOPT_GATES = '08_build/artifacts/m3p910/gates/gates.json'
KEY = OUT0
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
OVL_SHA = '67fd4d1b30e8a6bda96c86433eac8e18d1b43b0d6a285c69225f1db3da779448'
PROBE_RUN = 'm5p909-sparc-b01'
PROBE_OBJ = '08_build/runs/m5p909-sparc-b01/out/P909b01__L2_203__disk_label.o'
PROBE909_REC = '09_validation/reconstruction/m5-sparc-dlabel-909-20261116.json'
VFS_ADOPT = '09_validation/reconstruction/m5-sparc-vfs-adopt-20261116.json'
MLOADER_ADOPT = '09_validation/reconstruction/m5-sparc-mloader-adopt-20261116.json'
KMSG_ADOPT = '09_validation/reconstruction/m5-sparc-kmsg-adopt-20261116.json'
KEXIT_ADOPT = '09_validation/reconstruction/m5-sparc-kexit-adopt-20261116.json'
PROV_ARM = ('; the SPARC arm (plan 910) is nearly the same as Darwin 0.1 driverkit-1/libDriver/ppc/disk_label.c (every instruction checked against the SPARC '
            'original bytes, plan 909)')
GATES910 = ['sparc848', 'sparc850', 'sparc853', 'sparc855', 'sparc857', 'sparc859', 'sparc861', 'sparc863', 'sparc865', 'sparc867', 'sparc870', 'sparc872',
            'sparc874', 'sparc876', 'sparc880', 'sparc882', 'sparc884', 'sparc886', 'sparc888', 'sparc893', 'sparc896', 'sparc899', 'sparc901', 'sparc904',
            'sparc906', 'sparc908']


def changes_910(vfs_changed, mloader_changed, kmsg_changed, kexit_changed):
    """the recorded OBJECT_MATCH changes after plan 841, in order: changes_908 and the plan 908 change (kern_exit, the whole changed
    dictionary)."""
    import m5_sparc_kexit as KX
    assert kexit_changed == {KX.KEY: ['NOT_MATCH', 'OBJECT_MATCH']}, kexit_changed
    return KX.changes_908(vfs_changed, mloader_changed, kmsg_changed) + [kexit_changed]


def provenance_ok910(rows, main_sha, ovl_sha, main_row):
    """plan 910.2: exactly one row of the overlay with seven fields, kind authored as the 07 main row; the main row's revision field
    followed by the 07 SHA and D024, D027, D030, D228; the main row's citation; the main row's notice followed by the ppc sentence
    (the D030 wording); plan 910 (D228), the ppc path and the overlay SHA in the changes field."""
    return (len(rows) == 1 and len(rows[0]) == 7 and len(main_row) == 7 and main_row[1] == rows[0][1] == 'authored'
            and rows[0][2].startswith(main_row[2]) and ('SHA-256 ' + main_sha) in rows[0][2] and all(d in rows[0][2] for d in ('D024', 'D027', 'D030', 'D228'))
            and rows[0][3] == main_row[3] and rows[0][4] == main_row[4] + PROV_ARM
            and ('file SHA-256 ' + ovl_sha) in rows[0][5] and 'plan 910 (D228)' in rows[0][5] and 'driverkit-1/libDriver/ppc/disk_label.c' in rows[0][5])


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 910 (D228): the disk_label.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
    print(p)


def cmd_adopt_compare(out):
    import macho_obj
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
    ctrl_err = open(CTRL_ERR, 'rb').read()
    S['stderr_as_expected'] = err == ctrl_err == b''
    S['probe_stderr_equal_to_control'] = open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() == ctrl_err
    S['file_identical_to_plan909_b01_probe'] = sha(p) == sha(PROBE_OBJ)          # recorded, not required (STABS line numbers differ)
    S['canon_sig_equal_to_plan909_b01_probe'] = P.canon(p) == P.canon(PROBE_OBJ) and P.obj_sig(p) == P.obj_sig(PROBE_OBJ)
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
    mrow = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l.startswith(MAIN + '\t')]
    S['provenance_ok'] = provenance_ok910(prov, sha(MAIN), sha(OVL_FILE), mrow[0] if len(mrow) == 1 else [])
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
    v = N.apply_changes(MM.verdicts_now(), changes_910(frec['object_match']['changed'], json.load(open(MLOADER_ADOPT))['summary']['object_match']['changed'],
                                                       json.load(open(KMSG_ADOPT))['summary']['object_match']['changed'],
                                                       json.load(open(KEXIT_ADOPT))['summary']['object_match']['changed']))
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res and len(cbi) == 27
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi, res)
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['l1']['verdict']]})
    S['expected'] = (S['run_ok'] and S['stderr_as_expected'] and S['probe_stderr_equal_to_control'] and S['canon_sig_equal_to_plan909_b01_probe']
                     and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                     and S['placements'] == {'__TEXT,__text': hex(TEXT0)}
                     and len(S['functions']) == 8 and all(x[1] == 'MATCH' for x in S['functions'])
                     and S['stage_plan'] == 910 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE and S['stage_replaced_count'] == 1
                     and S['overlay_sha_ok'] and S['gates_plan'] == 910
                     and sorted(S['gates']) == sorted(SV.GATE_NAMES + GATES910) and len(S['gates']) == 52 and all(S['gates'].values())
                     and S['provenance_ok'] and S['modifications_rows'] == 1
                     and before == dict(OBJECT_MATCH=187, CODE_BSS_INFERRED=27, L1_RESOLVED_MATCH=2, remaining=5, total=221)
                     and after == dict(OBJECT_MATCH=188, CODE_BSS_INFERRED=27, L1_RESOLVED_MATCH=2, remaining=4, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=910, decision='D228', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)}, ppc={PPC: sha(PPC)},
                   objects=dict(adopted=[p, sha(p)], plan909_probe=[PROBE_OBJ, sha(PROBE_OBJ)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G,
                   inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM, MC.MINIMON_ADOPT, VN.MCLOCK_ADOPT,
                                                VN.KPROC_ADOPT, VN.KEXEC_ADOPT, VF.VNPAGER_ADOPT, KF.VNPAGER_ADOPT, '09_validation/reconstruction/m5-sparc-kfork-adopt-20261116.json',
                                                VF.LOCKF_ADOPT, VFS_ADOPT, MLOADER_ADOPT, KMSG_ADOPT, KEXIT_ADOPT, VB.NFSVN_REC, PROBE909_REC, '09_validation/reconstruction/m5-sparc-kexit-907-20261116.json', '09_validation/reconstruction/m5-sparc-mloader-903-20261116.json',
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
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_dlabel.py', 'm5_sparc_kexit.py', 'm5_sparc_kmsg.py', 'm5_sparc_mloader.py', 'stage_sparc.py', 'm5_sparc_vfs.py', 'm5_sparc_lockf.py', 'm5_sparc_kfork.py',
                                                                  'm5_sparc_vnpager.py', 'm5_sparc_kexec.py', 'm5_sparc_vmkern.py', 'm5_sparc_kproc.py', 'm5_sparc_mclock.py',
                                                                  'm5_sparc_xdrmbuf.py', 'm5_sparc_vmres.py', 'm5_sparc_vfsdnlc.py', 'm5_sparc_kclock.py', 'm5_sparc_initmain.py',
                                                                  'm5_sparc_tcpin.py', 'm5_sparc_ufsvfsops.py', 'm5_sparc_ufsalloc.py', 'm5_sparc_ufsinode.py', 'm5_sparc_ufsdir.py',
                                                                  'm5_sparc_ufsvn.py', 'm5_sparc_vfsbio.py', 'm5_sparc_nfsvn.py', 'm5_sparc_minimon.py', 'm5_sparc_specvn.py',
                                                                  'm5_sparc_dsort.py', 'm5_sparc_probe.py', 'm5_sparc_probe2.py', 'm5_sparc_probe3.py', 'l1_sparc.py', 'l1_compare.py',
                                                                  'sparc_reloc.py')},
                   limits='SPARC only (m68k does not compile disk_label.c, x86 compiles the 07 main file; their stages are shown unchanged by the gates, not compiled); STABS not '
                          'judged (canon and obj_sig equal to the plan 909 b01 object are required; that the files differ in STABS line numbers only is not examined); '
                          'byte agreement is not proof of the original source or of Darwin ancestry',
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
