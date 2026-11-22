#!/usr/bin/env python3
"""m5_sparc_mloader.py -- plan 903 (M5-SPARC-86): three-architecture probe of get_macho_vnode (kern/mach_loader.c) with
two success exits (fat and non-fat each ending in *vpp = vp; return) and the error variable initialized to 0.
The plan 835 machinery of m5_sparc_probe3.py is used unchanged: CONF[903] is added at run time and set_plan(903) is
called; probe3's CMDS, REFRUN and BASE are not touched.  07 is not changed.

  python3 10_tools/reconstruction/m5_sparc_mloader.py stage | cmd | controls | compare RECORD.json
Plan 904 (D225): the d02 text is in 07_kernel/v183.34/sparc/src/kern/mach_loader.c (markers plan 904 (SPARC)); run m3p904-cc
  python3 10_tools/reconstruction/m5_sparc_mloader.py adopt-cmd | adopt-compare RECORD.json
compare runs probe3's compare into RECORD.probe3.json and writes RECORD.json with the plan 903 gates (stderr of the three
architectures equal to their controls, fingerprints pre = post = plan 902 post) folded into supported and conclusion.
"""
import sys, os, json, hashlib, collections, copy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_probe2 as Q
import m5_sparc_probe3 as R

PLAN = 903
ML = 'src/kern/mach_loader.c'
MAIN = '07_kernel/' + ML
MAIN_SHA = 'a44b9004769e'
MAIN_LINES = 783
LK = '\tif (lookupname(path, UIO_SYSSPACE, FOLLOW_LINK,'
INIT = '\terror = LOAD_SUCCESS;'
ERR_OLD, ERR_NEW = '\tint\t\t\terror;', '\tint\t\t\terror = 0;'
TAIL_OLD = ['\t\t*mach_header = header.mach_header;', '\t\t*file_offset = fat_arch.offset;', '\t\t*macho_size = fat_arch.size;', '\t} else {',
            '\t\t*mach_header = header.mach_header;', '\t\t*file_offset = 0;', '\t\t*macho_size = vp->vm_info->vnode_size;', '\t}', '',
            '\t*vpp = vp;', '\treturn(LOAD_SUCCESS);']
RD_OLD = ['\t\tif (vn_rdwr(UIO_READ, vp, (caddr_t)&header,', '\t\t    sizeof(header.mach_header), fat_arch.offset,', '\t\t    UIO_SYSSPACE, IO_UNIT, (int *)0)) {']
RD_NEW = ['\t\terror = vn_rdwr(UIO_READ, vp, (caddr_t)&header,', '\t\t    sizeof(header.mach_header), fat_arch.offset,', '\t\t    UIO_SYSSPACE, IO_UNIT, (int *)0);',
          '\t\tif (error) {']


def tail(fat_ret):
    return ['\t\t*mach_header = header.mach_header;', '\t\t*file_offset = fat_arch.offset;', '\t\t*macho_size = fat_arch.size;', '\t\t*vpp = vp;',
            '\t\treturn(%s);' % fat_ret, '\t} else {', '\t\t*mach_header = header.mach_header;', '\t\t*file_offset = 0;',
            '\t\t*macho_size = vp->vm_info->vnode_size;', '\t\t*vpp = vp;', '\t\treturn(error);', '\t}']


E_INIT = ('block', ML, 725, [LK], [INIT, LK], None)
E_DECL = P.L(ML, 719, ERR_OLD, ERR_NEW)
E_RD = ('block', ML, 756, RD_OLD, RD_NEW, None)
VARIANTS903 = collections.OrderedDict([
    ('d00', ('control', [])),
    ('d01', ('error = LOAD_SUCCESS before lookupname; fat return(LOAD_SUCCESS), non-fat return(error)',
             [E_INIT, ('block', ML, 768, TAIL_OLD, tail('LOAD_SUCCESS'), None)])),
    ('d02', ('error = LOAD_SUCCESS before lookupname; both branches return(error)', [E_INIT, ('block', ML, 768, TAIL_OLD, tail('error'), None)])),
    ('d03', ('int error = 0; fat return(LOAD_SUCCESS), non-fat return(error)', [E_DECL, ('block', ML, 768, TAIL_OLD, tail('LOAD_SUCCESS'), None)])),
    ('d04', ('d02 with the fat second read as error = vn_rdwr(...); if (error)', [E_INIT, E_RD, ('block', ML, 768, TAIL_OLD, tail('error'), None)])),
])
NEW_LINES = {'d01': 785, 'd02': 785, 'd03': 784, 'd04': 786}
BAD_LINE = {'d00': 780, 'd01': 782, 'd02': 782, 'd03': 781, 'd04': 783}
CONF903 = dict(src=ML, variants=VARIANTS903, run='m5p903', out='p903', ctrl='d00',
               base={'sparc': '08_build/runs/tools/m3p901-stage', 'm68k': '08_build/runs/tools/m4p848-stage', 'x86': '08_build/runs/s6ln-g1a/src'},
               ref={'sparc': '08_build/runs/m3p832-cc/out/V832__L2_185__mach_loader.o'})
FP902 = '08_build/artifacts/m5p902/tools-post.txt'
FP903 = ('08_build/artifacts/m5p903/tools-pre.txt', '08_build/artifacts/m5p903/tools-post.txt')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def install():
    """add CONF[903] to probe3 (once, the same object) and make it the active plan; returns the previous plan."""
    prev = R.PLAN
    assert R.CONF.get(PLAN, CONF903) is CONF903, 'another CONF[903]'
    R.CONF[PLAN] = CONF903
    R.set_plan(PLAN)
    return prev


def variant_text(main_text, vid, arch='sparc'):
    """the stage text of one variant made with probe3's own edit function (P.apply_edits)."""
    edits = VARIANTS903[vid][1]
    return P.apply_edits(main_text, edits, arch) if edits else main_text


def check_text(main_text, vid, arch='sparc'):
    assert hashlib.sha256(main_text.encode('latin1')).hexdigest().startswith(MAIN_SHA), 'pinned base file'
    L = main_text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '' and L[779] == 'bad:'
    n = variant_text(main_text, vid, arch)
    N = n.split('\n')
    assert len(N) - 1 == NEW_LINES.get(vid, MAIN_LINES) and N[BAD_LINE[vid] - 1] == 'bad:' and N.count('bad:') == 1
    return n


def finalize(rec, fingerprints_ok):
    """plan 903.3.4-5: fold the stderr and fingerprint gates into supported and conclusion (results and summary
    together); probe3's values are kept as probe3_supported / probe3_conclusion."""
    out = copy.deepcopy(rec)
    for vid, v in out['variants'].items():
        Rs = v['results']
        stderr_all = all(Rs[a]['stderr_equal_to_control'] for a in R.ARCHS)
        s = Rs['sparc']
        s['probe3_supported'] = s['supported']
        s['stderr_all_equal'] = stderr_all
        s['supported'] = bool(s['probe3_supported'] and stderr_all and fingerprints_ok and s['functions_same_names'])
        v['probe3_conclusion'] = v['conclusion']
        v['conclusion'] = Q.conclude(s['supported'], Rs['x86']['verdict'], Rs['m68k']['verdict'])
        sv = out['summary']['variants'][vid]
        sv['probe3_conclusion'], sv['conclusion'], sv['sparc_supported'] = sv['conclusion'], v['conclusion'], s['supported']
    out['summary']['fingerprints_ok'] = fingerprints_ok
    out['summary']['supported'] = [vid for vid, v in out['variants'].items() if v['results']['sparc']['supported']]
    return out


# ---- file parts ----
def cmd_files():
    return [os.path.join(R.TOOLS, R.rid(a, v) + '.cmd') for a in R.ARCHS for v in VARIANTS903]


def cmd_stage():
    install()
    assert not os.path.exists(R.manifest()), R.manifest()
    assert sha(MAIN).startswith(MAIN_SHA)
    for a in R.ARCHS:
        b = R.base_of(a)
        assert sha(os.path.join(b, ML)) == sha(MAIN), a
        for v in VARIANTS903:
            check_text(open(os.path.join(b, ML), encoding='latin1').read(), v, a)
    R.cmd_stage()
    for a in R.ARCHS:
        for v in VARIANTS903:
            t = open(os.path.join(R.topdir(a), v, 'src', ML), encoding='latin1').read()
            assert t == check_text(open(MAIN, encoding='latin1').read(), v, a), (a, v)


def cmd_cmd():
    install()
    for p in cmd_files():
        assert not os.path.exists(p), p
    R.cmd_cmd()
    for a in R.ARCHS:
        _, t = P.compile_line(open(R.CMDS[a]).read().split('\n'), ML)
        for v in VARIANTS903:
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
    fp = [open(x).read() for x in FP903]
    fingerprints_ok = fp[0] == fp[1] == open(FP902).read()
    rec = finalize(json.load(open(raw)), fingerprints_ok)
    here = os.path.dirname(os.path.abspath(__file__))
    rec['plan903'] = dict(probe3_record_sha256=sha(raw), main_file=[MAIN, sha(MAIN)], fingerprints={x: sha(x) for x in FP903 + (FP902,)},
                          tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_mloader.py', 'm5_sparc_probe3.py', 'm5_sparc_probe2.py', 'm5_sparc_probe.py')},
                          gates='SPARC supported = probe3 supported (reasonless OBJECT_MATCH, same function names) and the stderr of all three '
                                'architectures equal to their controls and fingerprints pre = post = plan 902 post')
    json.dump(rec, open(out, 'w'), indent=1)
    print(json.dumps(dict(fingerprints_ok=fingerprints_ok, supported=rec['summary']['supported'],
                          variants={v: dict(sparc=x['sparc'], sparc_supported=x['sparc_supported'], x86=x['x86'], m68k=x['m68k'], conclusion=x['conclusion'],
                                            sparc_not_match=x['sparc_not_match']) for v, x in rec['summary']['variants'].items()}), indent=1))


# ---- plan 904 (D225): the d02 text in the SPARC overlay, one compile from m3p904-stage ----
ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p904-cc', '08_build/runs/tools/m3p904-stage', 'V904__L2_185__mach_loader.o'
ADOPT_GATES = '08_build/artifacts/m3p904/gates/gates.json'
OUT0 = 'V815__L2_185__mach_loader.o'
KEY = OUT0
OVL_FILE = '07_kernel/v183.34/sparc/' + ML
OVL_SHA = 'b67629e2693e5be63e010803decac2319c30da1cb153932ce369f12a7575273b'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p832-cc/out/_log/342.err'          # the mach_loader.c line (RUN line index 342) of m3p832-cc
PROBE_RUN = 'm5p903-sparc-d02'
PROBE_OBJ = '08_build/runs/m5p903-sparc-d02/out/p903_d02__V815__L2_185__mach_loader.o'
PROBE903_REC = '09_validation/reconstruction/m5-sparc-mloader-903-20261116.json'
VFS_ADOPT = '09_validation/reconstruction/m5-sparc-vfs-adopt-20261116.json'
TEXT0 = 0xf006a78c
PROV_CITE = '(none; written from the original bytes)'
PROV_NOTICE = ('authored for this project (D024, D027), as the 07 main file; the SPARC arms of get_macho_vnode (plan 904) are authored from the original bytes (D024); '
               'the two-exit structure resembles Darwin 0.1 kern/mach_loader.c get_macho_vnode (APSL), consulted for structure only, no text copied')
GATES904 = ['sparc848', 'sparc850', 'sparc853', 'sparc855', 'sparc857', 'sparc859', 'sparc861', 'sparc863', 'sparc865', 'sparc867', 'sparc870', 'sparc872',
            'sparc874', 'sparc876', 'sparc880', 'sparc882', 'sparc884', 'sparc886', 'sparc888', 'sparc893', 'sparc896', 'sparc899', 'sparc901']


def changes_904(vfs_changed):
    """the recorded OBJECT_MATCH changes after plan 841, in order: changes_901; plan 901 (vfs) was CODE+BSS_INFERRED and recorded no
    OBJECT_MATCH change (its changed must be {})."""
    import m5_sparc_vfs as VF
    assert vfs_changed == {}, vfs_changed
    return VF.changes_901()


def provenance_ok904(rows, main_sha, ovl_sha):
    """plan 904.2: exactly one row of the overlay with seven fields, kind authored, the 07 main file SHA and D024, D027, D225 in the
    revision field, the citation (none), the notice field, the overlay SHA in the changes field."""
    return (len(rows) == 1 and len(rows[0]) == 7 and rows[0][1] == 'authored' and ('SHA-256 ' + main_sha) in rows[0][2]
            and all(d in rows[0][2] for d in ('D024', 'D027', 'D225')) and rows[0][3] == PROV_CITE and rows[0][4] == PROV_NOTICE
            and ('file SHA-256 ' + ovl_sha) in rows[0][5] and 'plan 904 (D225)' in rows[0][5])


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), ML)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 904 (D225): the mach_loader.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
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
    S['stderr_equal_to_plan903_run_and_control'] = err == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() == open(CTRL_ERR, 'rb').read()
    S['file_identical_to_plan903_d02_probe'] = sha(p) == sha(PROBE_OBJ)          # recorded, not required (STABS line numbers differ)
    S['canon_sig_equal_to_plan903_d02_probe'] = P.canon(p) == P.canon(PROBE_OBJ) and P.obj_sig(p) == P.obj_sig(PROBE_OBJ)
    S['l1'] = Q.l1(O, p)
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    S['functions'] = [[f['names'][0], f['verdict']] for f in c['functions']]
    sm = json.load(open(ADOPT_STAGE + '.manifest.json'))
    S['stage_plan'] = sm['plan']
    S['stage_precheck'] = [x['check'] for x in sm['precheck'] if x['ok']]
    S['stage_precheck_ok'] = len(sm['precheck']) == 3 and all(x['ok'] for x in sm['precheck'])
    S['stage_origin'] = {e_[0]: e_[1] for e_ in sm['files']}[ML]
    S['stage_replaced_count'] = sm['replaced'].count(ML)
    S['overlay_sha_ok'] = sha(OVL_FILE) == OVL_SHA
    G = json.load(open(ADOPT_GATES))
    S['gates_plan'] = G['plan']
    S['gates'] = {k: v['ok'] for k, v in G['gates'].items()}
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l.startswith(OVL_FILE + '\t')]
    S['provenance_ok'] = provenance_ok904(prov, sha(MAIN), sha(OVL_FILE))
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + ML + '`') in l)
    zf = json.load(open(MM.ZEROFILL))
    nrec = json.load(open(VB.NFSVN_REC))['summary']
    crec = json.load(open(VN.MCLOCK_ADOPT))['summary']
    krec = json.load(open(VN.KPROC_ADOPT))['summary']
    vrec = json.load(open(VF.VNPAGER_ADOPT))['summary']
    frec = json.load(open(VFS_ADOPT))['summary']
    assert crec['classification'] == krec['classification'] == vrec['classification'] == frec['classification'] == 'CODE+BSS_INFERRED'
    cbi893 = VN.cbi_893(KP.cbi_884(MC.cbi_882(VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, nrec, N.KEY), crec, MC.KEY), krec, KP.KEY), vrec, VN.KEY)
    cbi = VF.cbi_901(cbi893, frec, VF.KEY)
    v = N.apply_changes(MM.verdicts_now(), changes_904(frec['object_match']['changed']))
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res and len(cbi) == 27
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi, res)
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['l1']['verdict']]})
    S['expected'] = (S['run_ok'] and S['stderr_equal_to_plan903_run_and_control'] and S['canon_sig_equal_to_plan903_d02_probe']
                     and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                     and S['placements'] == {'__TEXT,__text': hex(TEXT0)}
                     and len(S['functions']) == 12 and all(x[1] == 'MATCH' for x in S['functions'])
                     and S['stage_plan'] == 904 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE and S['stage_replaced_count'] == 1
                     and S['overlay_sha_ok'] and S['gates_plan'] == 904
                     and sorted(S['gates']) == sorted(SV.GATE_NAMES + GATES904) and len(S['gates']) == 49 and all(S['gates'].values())
                     and S['provenance_ok'] and S['modifications_rows'] == 1
                     and before == dict(OBJECT_MATCH=184, CODE_BSS_INFERRED=27, L1_RESOLVED_MATCH=2, remaining=8, total=221)
                     and after == dict(OBJECT_MATCH=185, CODE_BSS_INFERRED=27, L1_RESOLVED_MATCH=2, remaining=7, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=904, decision='D225', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)},
                   objects=dict(adopted=[p, sha(p)], plan903_probe=[PROBE_OBJ, sha(PROBE_OBJ)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G,
                   inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM, MC.MINIMON_ADOPT, VN.MCLOCK_ADOPT,
                                                VN.KPROC_ADOPT, VN.KEXEC_ADOPT, VF.VNPAGER_ADOPT, KF.VNPAGER_ADOPT, '09_validation/reconstruction/m5-sparc-kfork-adopt-20261116.json',
                                                VF.LOCKF_ADOPT, VFS_ADOPT, VB.NFSVN_REC, PROBE903_REC,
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
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_mloader.py', 'stage_sparc.py', 'm5_sparc_vfs.py', 'm5_sparc_lockf.py', 'm5_sparc_kfork.py',
                                                                  'm5_sparc_vnpager.py', 'm5_sparc_kexec.py', 'm5_sparc_vmkern.py', 'm5_sparc_kproc.py', 'm5_sparc_mclock.py',
                                                                  'm5_sparc_xdrmbuf.py', 'm5_sparc_vmres.py', 'm5_sparc_vfsdnlc.py', 'm5_sparc_kclock.py', 'm5_sparc_initmain.py',
                                                                  'm5_sparc_tcpin.py', 'm5_sparc_ufsvfsops.py', 'm5_sparc_ufsalloc.py', 'm5_sparc_ufsinode.py', 'm5_sparc_ufsdir.py',
                                                                  'm5_sparc_ufsvn.py', 'm5_sparc_vfsbio.py', 'm5_sparc_nfsvn.py', 'm5_sparc_minimon.py', 'm5_sparc_specvn.py',
                                                                  'm5_sparc_dsort.py', 'm5_sparc_probe.py', 'm5_sparc_probe2.py', 'm5_sparc_probe3.py', 'l1_sparc.py', 'l1_compare.py',
                                                                  'sparc_reloc.py')},
                   limits='SPARC only (m68k and x86 compile the 07 main file; their stages are shown unchanged by the gates, not compiled); STABS not '
                          'judged (the adopted object differs from the plan 903 d02 object in STABS line numbers only: canon and obj_sig equal); '
                          'the initialization form and the fat return expression are not proven by the bytes; byte agreement is not proof of the original source',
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
