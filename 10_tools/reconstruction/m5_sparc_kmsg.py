#!/usr/bin/env python3
"""m5_sparc_kmsg.py -- plan 905 (M5-SPARC-88): three-architecture probe of ipc_kmsg_copyin (ipc/ipc_kmsg.c): Mach4's dead
use_page_lists / steal_pages computations kept (the plan 269 '#if !MACH_OLD_VM_COPY' directive lines removed), with diagnostic
variants per line.  The plan 835 machinery of m5_sparc_probe3.py is used unchanged: CONF[905] is added at run time and
set_plan(905) is called; probe3's CMDS, REFRUN and BASE are not touched; finalize is m5_sparc_mloader.finalize (pure).
07 is not changed.

  python3 10_tools/reconstruction/m5_sparc_kmsg.py stage | cmd | controls | compare RECORD.json
Plan 906 (D226): the e01 text is in 07_kernel/v183.34/sparc/src/ipc/ipc_kmsg.c (markers plan 906 (SPARC)); run m3p906-cc
  python3 10_tools/reconstruction/m5_sparc_kmsg.py adopt-cmd | adopt-compare RECORD.json
"""
import sys, os, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_probe2 as Q
import m5_sparc_probe3 as R
from m5_sparc_mloader import finalize

PLAN = 905
IK = 'src/ipc/ipc_kmsg.c'
MAIN = '07_kernel/' + IK
MAIN_SHA = 'a6fa1bf8c3792761978d6f5c34cd6d50d61e63dd576a8e4320106a8eabd616d2'
MAIN_LINES = 3659
IF, ENDIF = '#if\t!MACH_OLD_VM_COPY\t/* plan 269 */', '#endif'
CPX, DECL, MR = '\tboolean_t complex;', '\tboolean_t use_page_lists, steal_pages;', '\tmach_msg_return_t mr;'
DEST = '\tdest = (ipc_object_t) kmsg->ikm_header.msgh_remote_port;'
CF = '\tcomplex = FALSE;'
UL = '\tuse_page_lists = ipc_kobject_vm_page_list(ip_kotype((ipc_port_t)dest));'
SP = '\tsteal_pages = ipc_kobject_vm_page_steal(ip_kotype((ipc_port_t)dest));'
KR, RET = '\tkern_return_t kr;', '\t\treturn MACH_MSG_SUCCESS;'
B1 = [CPX, IF, DECL, ENDIF]                                    # 1434-1437
B1M = [CPX, IF, DECL, ENDIF, '', MR]                           # 1434-1439
B2 = [DEST, CF, IF, UL, SP, ENDIF]                             # 1449-1454
B3 = [KR, IF, DECL, ENDIF]                                     # 2816-2819
B4 = [RET, '', CF, IF, UL, SP, ENDIF]                          # 2851-2857


def blk(line, old, new):
    return ('block', IK, line, old, new, None)


E1 = blk(1434, B1, [CPX, DECL])
E2 = blk(1449, B2, [DEST, CF, UL, SP])
VARIANTS905 = collections.OrderedDict([
    ('e00', ('control', [])),
    ('e01', ('copyin: the plan 269 directives removed (declaration and both computations kept, Mach4 lines)', [E1, E2])),
    ('e02', ('e01 and the same in ipc_kmsg_copyin_compat', [E1, E2, blk(2816, B3, [KR, DECL]), blk(2851, B4, [RET, '', CF, UL, SP])])),
    ('e03', ('copyin: declaration and the page-list computation only', [E1, blk(1449, B2, [DEST, CF, UL])])),
    ('e04', ('copyin: declaration and the steal computation only', [E1, blk(1449, B2, [DEST, CF, SP])])),
    ('e05', ('copyin: the declaration directives removed only', [E1])),
    ('e06', ('e01 with the Mach4 declaration order (complex, mr, use_page_lists / steal_pages)', [blk(1434, B1M, [CPX, MR, DECL, '']), E2])),
])
NEW_LINES = {'e00': 3659, 'e01': 3655, 'e02': 3651, 'e03': 3654, 'e04': 3654, 'e05': 3657, 'e06': 3655}
CONF905 = dict(src=IK, variants=VARIANTS905, run='m5p905', out='p905', ctrl='e00',
               base={'sparc': '08_build/runs/tools/m3p904-stage', 'm68k': '08_build/runs/tools/m4p848-stage', 'x86': '08_build/runs/s6ln-g1a/src'},
               ref={'sparc': '08_build/runs/m3p832-cc/out/V832__L2_192__ipc_kmsg.o'})
FP_BASE = '08_build/artifacts/m3p904/tools-post-m3p904-cc.txt'
FP905 = ('08_build/artifacts/m5p905/tools-pre.txt', '08_build/artifacts/m5p905/tools-post.txt')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def install():
    """add CONF[905] to probe3 (once, the same object) and make it the active plan; returns the previous plan."""
    prev = R.PLAN
    assert R.CONF.get(PLAN, CONF905) is CONF905, 'another CONF[905]'
    R.CONF[PLAN] = CONF905
    R.set_plan(PLAN)
    return prev


def variant_text(main_text, vid, arch='sparc'):
    edits = VARIANTS905[vid][1]
    return P.apply_edits(main_text, edits, arch) if edits else main_text


def check_text(main_text, vid, arch='sparc'):
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest() == MAIN_SHA, 'pinned base file'
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == ''
    n = variant_text(main_text, vid, arch)
    N = n.split('\n')
    assert len(N) - 1 == NEW_LINES[vid], (vid, len(N) - 1)
    return n


# ---- file parts ----
def cmd_files():
    return [os.path.join(R.TOOLS, R.rid(a, v) + '.cmd') for a in R.ARCHS for v in VARIANTS905]


def cmd_stage():
    install()
    assert not os.path.exists(R.manifest()), R.manifest()
    assert sha(MAIN) == MAIN_SHA
    for a in R.ARCHS:
        b = R.base_of(a)
        assert sha(os.path.join(b, IK)) == MAIN_SHA, a
        for v in VARIANTS905:
            check_text(open(os.path.join(b, IK), encoding='latin1').read(), v, a)
    R.cmd_stage()
    for a in R.ARCHS:
        for v in VARIANTS905:
            t = open(os.path.join(R.topdir(a), v, 'src', IK), encoding='latin1').read()
            assert t == check_text(open(MAIN, encoding='latin1').read(), v, a), (a, v)


def cmd_cmd():
    install()
    for p in cmd_files():
        assert not os.path.exists(p), p
    R.cmd_cmd()
    for a in R.ARCHS:
        _, t = P.compile_line(open(R.CMDS[a]).read().split('\n'), IK)
        for v in VARIANTS905:
            run = [l for l in open(os.path.join(R.TOOLS, R.rid(a, v) + '.cmd')).read().split('\n') if l.startswith('RUN ')]
            u = list(t)
            u[u.index('-o') + 1] = 'stage/' + R.outname(v, t)
            assert run == [' '.join(u)], (a, v)


def cmd_controls():
    install()
    R.cmd_controls()


def cmd_compare(out):
    install()
    raw = out[:-len('.json')] + '.probe3.json'
    assert out.endswith('.json') and not os.path.exists(out) and not os.path.exists(raw), out
    R.cmd_compare(raw)
    fp = [open(x).read() for x in FP905]
    fingerprints_ok = fp[0] == fp[1] == open(FP_BASE).read()
    rec = finalize(json.load(open(raw)), fingerprints_ok)
    here = os.path.dirname(os.path.abspath(__file__))
    rec['plan905'] = dict(probe3_record_sha256=sha(raw), main_file=[MAIN, sha(MAIN)], fingerprints={x: sha(x) for x in FP905 + (FP_BASE,)},
                          tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_kmsg.py', 'm5_sparc_mloader.py', 'm5_sparc_probe3.py', 'm5_sparc_probe2.py',
                                                                         'm5_sparc_probe.py')},
                          gates='SPARC supported = probe3 supported (reasonless OBJECT_MATCH, same function names) and the stderr of all three '
                                'architectures equal to their controls and fingerprints pre = post = plan 904 post; e03-e06 are diagnostic variants')
    json.dump(rec, open(out, 'w'), indent=1)
    print(json.dumps(dict(fingerprints_ok=fingerprints_ok, supported=rec['summary']['supported'],
                          variants={v: dict(sparc=x['sparc'], sparc_supported=x['sparc_supported'], x86=x['x86'], m68k=x['m68k'], conclusion=x['conclusion'],
                                            sparc_not_match=x['sparc_not_match']) for v, x in rec['summary']['variants'].items()}), indent=1))


# ---- plan 906 (D226): the e01 text in the SPARC overlay, one compile from m3p906-stage ----
ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p906-cc', '08_build/runs/tools/m3p906-stage', 'V906__L2_192__ipc_kmsg.o'
ADOPT_GATES = '08_build/artifacts/m3p906/gates/gates.json'
OUT0 = 'V815__L2_192__ipc_kmsg.o'
KEY = OUT0
OVL_FILE = '07_kernel/v183.34/sparc/' + IK
OVL_SHA = '6b5eb81bd0be695522786c86bd745b9c1e70dd4d1a1e80f72bb76a3e1e4ed16f'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p832-cc/out/_log/356.err'          # the ipc_kmsg.c line (RUN line index 356) of m3p832-cc
PROBE_RUN = 'm5p905-sparc-e01'
PROBE_OBJ = '08_build/runs/m5p905-sparc-e01/out/p905_e01__V815__L2_192__ipc_kmsg.o'
PROBE905_REC = '09_validation/reconstruction/m5-sparc-kmsg-905-20261116.json'
VFS_ADOPT = '09_validation/reconstruction/m5-sparc-vfs-adopt-20261116.json'
MLOADER_ADOPT = '09_validation/reconstruction/m5-sparc-mloader-adopt-20261116.json'
TEXT0 = 0xf0054d4c
PROV_ORIG = 'mach4/kernel/ipc/ipc_kmsg.c (ipc_kmsg_copyin_body:1389, 1393-1394)'
PROV_ARMS = '; the SPARC arms (plan 906) keep the Mach4 lines (use_page_lists / steal_pages declaration and computations) without the plan 269 directives'
MACH4 = 'https://github.com/openmach/mach4.git 69fa77870f20d854c875135e116ebc80b118e7ff'
GATES906 = ['sparc848', 'sparc850', 'sparc853', 'sparc855', 'sparc857', 'sparc859', 'sparc861', 'sparc863', 'sparc865', 'sparc867', 'sparc870', 'sparc872',
            'sparc874', 'sparc876', 'sparc880', 'sparc882', 'sparc884', 'sparc886', 'sparc888', 'sparc893', 'sparc896', 'sparc899', 'sparc901', 'sparc904']


def changes_906(vfs_changed, mloader_changed):
    """the recorded OBJECT_MATCH changes after plan 841, in order: changes_904 (plan 901 none) and the plan 904 change
    (mach_loader, the whole changed dictionary)."""
    import m5_sparc_mloader as ML
    assert mloader_changed == {ML.KEY: ['NOT_MATCH', 'OBJECT_MATCH']}, mloader_changed
    return ML.changes_904(vfs_changed) + [mloader_changed]


def provenance_ok906(rows, main_sha, ovl_sha, main_row):
    """plan 906.2: exactly one row of the overlay with seven fields, kind mach4 as the 07 main row; the Mach4 URL and commit,
    the 07 main SHA and D024, D027, D226 in the revision field; the Mach4 function citation; the main row's notice field
    followed by the SPARC arm sentence; plan 906 (D226) and the overlay SHA in the changes field."""
    return (len(rows) == 1 and len(rows[0]) == 7 and len(main_row) == 7 and main_row[1] == rows[0][1] == 'mach4' and rows[0][2].startswith(MACH4)
            and main_row[2] == MACH4 and ('SHA-256 ' + main_sha) in rows[0][2] and all(d in rows[0][2] for d in ('D024', 'D027', 'D226'))
            and rows[0][3] == PROV_ORIG and rows[0][4] == main_row[4] + PROV_ARMS
            and ('file SHA-256 ' + ovl_sha) in rows[0][5] and 'plan 906 (D226)' in rows[0][5])


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), IK)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 906 (D226): the ipc_kmsg.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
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
    S['stderr_equal_to_plan905_run_and_control'] = err == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() == open(CTRL_ERR, 'rb').read()
    S['file_identical_to_plan905_e01_probe'] = sha(p) == sha(PROBE_OBJ)          # recorded, not required (STABS line numbers differ)
    S['canon_sig_equal_to_plan905_e01_probe'] = P.canon(p) == P.canon(PROBE_OBJ) and P.obj_sig(p) == P.obj_sig(PROBE_OBJ)
    S['l1'] = Q.l1(O, p)
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    S['functions'] = [[f['names'][0], f['verdict']] for f in c['functions']]
    sm = json.load(open(ADOPT_STAGE + '.manifest.json'))
    S['stage_plan'] = sm['plan']
    S['stage_precheck'] = [x['check'] for x in sm['precheck'] if x['ok']]
    S['stage_precheck_ok'] = len(sm['precheck']) == 3 and all(x['ok'] for x in sm['precheck'])
    S['stage_origin'] = {e_[0]: e_[1] for e_ in sm['files']}[IK]
    S['stage_replaced_count'] = sm['replaced'].count(IK)
    S['overlay_sha_ok'] = sha(OVL_FILE) == OVL_SHA
    G = json.load(open(ADOPT_GATES))
    S['gates_plan'] = G['plan']
    S['gates'] = {k: v['ok'] for k, v in G['gates'].items()}
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l.startswith(OVL_FILE + '\t')]
    mrow = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l.startswith(MAIN + '\t')]
    S['provenance_ok'] = provenance_ok906(prov, sha(MAIN), sha(OVL_FILE), mrow[0] if len(mrow) == 1 else [])
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + IK + '`') in l)
    zf = json.load(open(MM.ZEROFILL))
    nrec = json.load(open(VB.NFSVN_REC))['summary']
    crec = json.load(open(VN.MCLOCK_ADOPT))['summary']
    krec = json.load(open(VN.KPROC_ADOPT))['summary']
    vrec = json.load(open(VF.VNPAGER_ADOPT))['summary']
    frec = json.load(open(VFS_ADOPT))['summary']
    assert crec['classification'] == krec['classification'] == vrec['classification'] == frec['classification'] == 'CODE+BSS_INFERRED'
    cbi893 = VN.cbi_893(KP.cbi_884(MC.cbi_882(VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, nrec, N.KEY), crec, MC.KEY), krec, KP.KEY), vrec, VN.KEY)
    cbi = VF.cbi_901(cbi893, frec, VF.KEY)
    v = N.apply_changes(MM.verdicts_now(), changes_906(frec['object_match']['changed'], json.load(open(MLOADER_ADOPT))['summary']['object_match']['changed']))
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res and len(cbi) == 27
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi, res)
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['l1']['verdict']]})
    S['expected'] = (S['run_ok'] and S['stderr_equal_to_plan905_run_and_control'] and S['canon_sig_equal_to_plan905_e01_probe']
                     and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                     and S['placements'] == {'__TEXT,__text': hex(TEXT0)}
                     and len(S['functions']) == 25 and all(x[1] == 'MATCH' for x in S['functions'])
                     and S['stage_plan'] == 906 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE and S['stage_replaced_count'] == 1
                     and S['overlay_sha_ok'] and S['gates_plan'] == 906
                     and sorted(S['gates']) == sorted(SV.GATE_NAMES + GATES906) and len(S['gates']) == 50 and all(S['gates'].values())
                     and S['provenance_ok'] and S['modifications_rows'] == 1
                     and before == dict(OBJECT_MATCH=185, CODE_BSS_INFERRED=27, L1_RESOLVED_MATCH=2, remaining=7, total=221)
                     and after == dict(OBJECT_MATCH=186, CODE_BSS_INFERRED=27, L1_RESOLVED_MATCH=2, remaining=6, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=906, decision='D226', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)},
                   objects=dict(adopted=[p, sha(p)], plan905_probe=[PROBE_OBJ, sha(PROBE_OBJ)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G,
                   inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM, MC.MINIMON_ADOPT, VN.MCLOCK_ADOPT,
                                                VN.KPROC_ADOPT, VN.KEXEC_ADOPT, VF.VNPAGER_ADOPT, KF.VNPAGER_ADOPT, '09_validation/reconstruction/m5-sparc-kfork-adopt-20261116.json',
                                                VF.LOCKF_ADOPT, VFS_ADOPT, MLOADER_ADOPT, VB.NFSVN_REC, PROBE905_REC, '09_validation/reconstruction/m5-sparc-mloader-903-20261116.json',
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
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_kmsg.py', 'm5_sparc_mloader.py', 'stage_sparc.py', 'm5_sparc_vfs.py', 'm5_sparc_lockf.py', 'm5_sparc_kfork.py',
                                                                  'm5_sparc_vnpager.py', 'm5_sparc_kexec.py', 'm5_sparc_vmkern.py', 'm5_sparc_kproc.py', 'm5_sparc_mclock.py',
                                                                  'm5_sparc_xdrmbuf.py', 'm5_sparc_vmres.py', 'm5_sparc_vfsdnlc.py', 'm5_sparc_kclock.py', 'm5_sparc_initmain.py',
                                                                  'm5_sparc_tcpin.py', 'm5_sparc_ufsvfsops.py', 'm5_sparc_ufsalloc.py', 'm5_sparc_ufsinode.py', 'm5_sparc_ufsdir.py',
                                                                  'm5_sparc_ufsvn.py', 'm5_sparc_vfsbio.py', 'm5_sparc_nfsvn.py', 'm5_sparc_minimon.py', 'm5_sparc_specvn.py',
                                                                  'm5_sparc_dsort.py', 'm5_sparc_probe.py', 'm5_sparc_probe2.py', 'm5_sparc_probe3.py', 'l1_sparc.py', 'l1_compare.py',
                                                                  'sparc_reloc.py')},
                   limits='SPARC only (m68k and x86 compile the 07 main file; their stages are shown unchanged by the gates, not compiled); STABS not '
                          'judged (the adopted object differs from the plan 905 e01 object in STABS line numbers only: canon and obj_sig equal); '
                          'which of the Mach4 lines (e01/e02/e03/e06) the original kept is not proven by the bytes; byte agreement is not proof of the original source',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: x for k, x in S.items() if k != 'gates'}, indent=1))
    assert S['expected']


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif a == ['controls']:
        cmd_controls()
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    elif a == ['adopt-cmd']:
        cmd_adopt_cmd()
    elif len(a) == 2 and a[0] == 'adopt-compare':
        cmd_adopt_compare(a[1])
    else:
        sys.exit(__doc__)
