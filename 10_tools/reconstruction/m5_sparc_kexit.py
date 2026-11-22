#!/usr/bin/env python3
"""m5_sparc_kexit.py -- plan 907 (M5-SPARC-90): three-architecture probe of waitpgrp (bsd/kern/kern_exit.c): f declared
register (one-line declarations so that the line count and the stderr line numbers stay).  The three architectures compile
three different files (SPARC the 183.34 common overlay, m68k the m68k overlay, x86 the 07 main file), each pinned here.
The plan 835 machinery of m5_sparc_probe3.py is used unchanged (CONF[907] added at run time); finalize is
m5_sparc_mloader.finalize.  07 and the overlays are not changed.

  python3 10_tools/reconstruction/m5_sparc_kexit.py stage | cmd | controls | compare RECORD.json
Plan 908 (D227): the f01 text (two lines) is in 07_kernel/v183.34/sparc/src/bsd/kern/kern_exit.c (markers plan 908 (SPARC)), shadowing the
common overlay; run m3p908-cc
  python3 10_tools/reconstruction/m5_sparc_kexit.py adopt-cmd | adopt-compare RECORD.json
"""
import sys, os, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_probe2 as Q
import m5_sparc_probe3 as R
from m5_sparc_mloader import finalize

PLAN = 907
KE = 'src/bsd/kern/kern_exit.c'
FILES = {'sparc': ('07_kernel/v183.34/common/' + KE, 'b82c106bb47bb8847b7ed4aded0fdc3a8143b1047bad29aa9ae2560153adfe6f', 755, 616),
         'm68k': ('07_kernel/v183.34/m68k/' + KE, 'f614beb2f049549eefcb69e5be68436abbad52e026bfa207b0e4d426e4b459d9', 765, 625),
         'x86': ('07_kernel/' + KE, '1474527d0bb07b5465a7d34b9ffa1842d41d1a48580d5096132da13cf4a80c4b', 751, 616)}
OLD = '\tint f, status;'
NEW = {'f01': '\tregister int f; int status;', 'f02': '\tint status; register int f;', 'f03': '\tint f; int status;', 'f04': '\tint status; int f;'}
VARIANTS907 = collections.OrderedDict([('f00', ('control', []))] + [
    (v, ('line 616 (m68k 625): ' + NEW[v].strip(), [P.L(KE, 616, OLD, NEW[v], m68k=625)])) for v in ('f01', 'f02', 'f03', 'f04')])
CONF907 = dict(src=KE, variants=VARIANTS907, run='m5p907', out='p907', ctrl='f00',
               base={'sparc': '08_build/runs/tools/m3p906-stage', 'm68k': '08_build/runs/tools/m4p848-stage', 'x86': '08_build/runs/s6ln-g1a/src'},
               ref={'sparc': '08_build/runs/m3p832-cc/out/V832__L2_154__kern_exit.o'})
FP_BASE = '08_build/artifacts/m3p906/tools-post-m3p906-cc.txt'
FP907 = ('08_build/artifacts/m5p907/tools-pre.txt', '08_build/artifacts/m5p907/tools-post.txt')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def pinned():
    """the SHA of each architecture's source file, each checked against its pinned constant."""
    out = {a: sha(f[0]) for a, f in FILES.items()}
    assert all(out[a] == FILES[a][1] for a in FILES), out
    return out


def install():
    prev = R.PLAN
    assert R.CONF.get(PLAN, CONF907) is CONF907, 'another CONF[907]'
    R.CONF[PLAN] = CONF907
    R.set_plan(PLAN)
    return prev


def check_text(text, vid, arch):
    """the variant text of one architecture's base file; the file must have the stated length and the OLD line once at its line."""
    f, _, n, line = FILES[arch]
    L = text.split('\n')
    assert len(L) == n + 1 and L[-1] == '' and L[line - 1] == OLD and L.count(OLD) == 1, (arch, vid)
    edits = VARIANTS907[vid][1]
    t = P.apply_edits(text, edits, arch) if edits else text
    N = t.split('\n')
    assert len(N) == len(L) and [i for i in range(len(L)) if L[i] != N[i]] == ([] if vid == 'f00' else [line - 1]), (arch, vid)
    return t


# ---- file parts ----
def cmd_files():
    return [os.path.join(R.TOOLS, R.rid(a, v) + '.cmd') for a in R.ARCHS for v in VARIANTS907]


def cmd_stage():
    install()
    assert not os.path.exists(R.manifest()), R.manifest()
    pin = pinned()
    for a in R.ARCHS:
        b = os.path.join(R.base_of(a), KE)
        assert sha(b) == pin[a], (a, 'the base stage file is the pinned source file')
        for v in VARIANTS907:
            check_text(open(b, encoding='latin1').read(), v, a)
    R.cmd_stage()
    for a in R.ARCHS:
        base = open(FILES[a][0], encoding='latin1').read()
        for v in VARIANTS907:
            t = open(os.path.join(R.topdir(a), v, 'src', KE), encoding='latin1').read()
            assert t == check_text(base, v, a), (a, v)


def cmd_cmd():
    install()
    for p in cmd_files():
        assert not os.path.exists(p), p
    R.cmd_cmd()
    for a in R.ARCHS:
        _, t = P.compile_line(open(R.CMDS[a]).read().split('\n'), KE)
        for v in VARIANTS907:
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
    pin = pinned()
    R.cmd_compare(raw)
    fp = [open(x).read() for x in FP907]
    fingerprints_ok = fp[0] == fp[1] == open(FP_BASE).read()
    rec = finalize(json.load(open(raw)), fingerprints_ok)
    here = os.path.dirname(os.path.abspath(__file__))
    rec['plan907'] = dict(probe3_record_sha256=sha(raw), source_files={FILES[a][0]: pin[a] for a in R.ARCHS},
                          fingerprints={x: sha(x) for x in FP907 + (FP_BASE,)},
                          tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_kexit.py', 'm5_sparc_mloader.py', 'm5_sparc_probe3.py', 'm5_sparc_probe2.py',
                                                                         'm5_sparc_probe.py')},
                          gates='SPARC supported = probe3 supported (reasonless OBJECT_MATCH, same function names) and the stderr of all three '
                                'architectures equal to their controls and fingerprints pre = post = plan 906 post; f03-f04 are diagnostic variants')
    json.dump(rec, open(out, 'w'), indent=1)
    print(json.dumps(dict(fingerprints_ok=fingerprints_ok, supported=rec['summary']['supported'],
                          variants={v: dict(sparc=x['sparc'], sparc_supported=x['sparc_supported'], x86=x['x86'], m68k=x['m68k'], conclusion=x['conclusion'],
                                            sparc_not_match=x['sparc_not_match']) for v, x in rec['summary']['variants'].items()}), indent=1))


# ---- plan 908 (D227): the f01 text (two-line form) in a SPARC overlay shadowing the common overlay, one compile from m3p908-stage ----
ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p908-cc', '08_build/runs/tools/m3p908-stage', 'V908__L2_154__kern_exit.o'
ADOPT_GATES = '08_build/artifacts/m3p908/gates/gates.json'
OUT0 = 'V815__L2_154__kern_exit.o'
KEY = OUT0
MAIN = '07_kernel/' + KE
COMMON = '07_kernel/v183.34/common/' + KE
OVL_FILE = '07_kernel/v183.34/sparc/' + KE
OVL_SHA = '96eccd7c235f4547581c17ac4931083f5f19121be7c957134696e8f9dd315394'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p832-cc/out/_log/312.err'          # the kern_exit.c line (RUN line index 312) of m3p832-cc
PROBE_RUN = 'm5p907-sparc-f01'
PROBE_OBJ = '08_build/runs/m5p907-sparc-f01/out/p907_f01__V815__L2_154__kern_exit.o'
PROBE907_REC = '09_validation/reconstruction/m5-sparc-kexit-907-20261116.json'
VFS_ADOPT = '09_validation/reconstruction/m5-sparc-vfs-adopt-20261116.json'
MLOADER_ADOPT = '09_validation/reconstruction/m5-sparc-mloader-adopt-20261116.json'
KMSG_ADOPT = '09_validation/reconstruction/m5-sparc-kmsg-adopt-20261116.json'
TEXT0, DATA0 = 0xf000c6f0, 0xf010b058
WARN_OLD, WARN_NEW = 634, 639                                   # the waitpgrp warning line moves by the 5 added lines
NEXTMACH = 'https://github.com/johnsonjh/NeXTMach.git f6bdb9c3268f0eadc545d41bcc0564453b17001e'
PROV_ORIG = 'mk-108.1/bsd/kern_exit.c (waitpgrp has no NeXTMach text: written from the x86 bytes in plan 213, D024)'
PROV_ARM = '; the SPARC arm lines are written from the SPARC original bytes (D024)'
GATES908 = ['sparc848', 'sparc850', 'sparc853', 'sparc855', 'sparc857', 'sparc859', 'sparc861', 'sparc863', 'sparc865', 'sparc867', 'sparc870', 'sparc872',
            'sparc874', 'sparc876', 'sparc880', 'sparc882', 'sparc884', 'sparc886', 'sparc888', 'sparc893', 'sparc896', 'sparc899', 'sparc901', 'sparc904', 'sparc906']


def expected_stderr(ctrl_err):
    """plan 908.1: the control stderr with the waitpgrp warning line 634 renumbered to 639 (the lines 381 and 510 stay)."""
    import re
    s = ctrl_err.decode('latin1')
    assert re.findall(r'kern_exit\.c:(\d+):', s) == ['381', '510', '634'] and s.count('warning:') == 3 and 'error' not in s, s
    return s.replace('kern_exit.c:%d:' % WARN_OLD, 'kern_exit.c:%d:' % WARN_NEW).encode('latin1')


def changes_908(vfs_changed, mloader_changed, kmsg_changed):
    """the recorded OBJECT_MATCH changes after plan 841, in order: changes_906 and the plan 906 change (ipc_kmsg, the whole
    changed dictionary)."""
    import m5_sparc_kmsg as KM
    assert kmsg_changed == {KM.KEY: ['NOT_MATCH', 'OBJECT_MATCH']}, kmsg_changed
    return KM.changes_906(vfs_changed, mloader_changed) + [kmsg_changed]


def provenance_ok908(rows, common_sha, main_sha, ovl_sha, common_row):
    """plan 908.2: exactly one row of the overlay with seven fields, kind nextmach+derived as the common overlay row; the
    NeXTMach URL and commit, the common and 07 main SHAs and D013, D024, D186, D227 in the revision field; the citation; the
    common row's notice field followed by the SPARC arm sentence; plan 908 (D227) and the overlay SHA in the changes field."""
    return (len(rows) == 1 and len(rows[0]) == 7 and len(common_row) == 7 and common_row[1] == rows[0][1] == 'nextmach+derived'
            and rows[0][2].startswith(NEXTMACH) and ('SHA-256 ' + common_sha) in rows[0][2] and ('SHA-256 ' + main_sha) in rows[0][2]
            and all(d in rows[0][2] for d in ('D013', 'D024', 'D186', 'D227')) and rows[0][3] == PROV_ORIG and rows[0][4] == common_row[4] + PROV_ARM
            and ('file SHA-256 ' + ovl_sha) in rows[0][5] and 'plan 908 (D227)' in rows[0][5])


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), KE)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 908 (D227): the kern_exit.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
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
    S['stderr_as_expected'] = err == expected_stderr(ctrl_err)
    S['probe_stderr_equal_to_control'] = open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() == ctrl_err
    S['file_identical_to_plan907_f01_probe'] = sha(p) == sha(PROBE_OBJ)          # recorded, not required (STABS line numbers differ)
    S['canon_sig_equal_to_plan907_f01_probe'] = P.canon(p) == P.canon(PROBE_OBJ) and P.obj_sig(p) == P.obj_sig(PROBE_OBJ)
    S['l1'] = Q.l1(O, p)
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    S['functions'] = [[f['names'][0], f['verdict']] for f in c['functions']]
    sm = json.load(open(ADOPT_STAGE + '.manifest.json'))
    S['stage_plan'] = sm['plan']
    S['stage_precheck'] = [x['check'] for x in sm['precheck'] if x['ok']]
    S['stage_precheck_ok'] = len(sm['precheck']) == 3 and all(x['ok'] for x in sm['precheck'])
    S['stage_origin'] = {e_[0]: e_[1] for e_ in sm['files']}[KE]
    S['stage_replaced_count'] = sm['replaced'].count(KE)
    S['overlay_sha_ok'] = sha(OVL_FILE) == OVL_SHA
    G = json.load(open(ADOPT_GATES))
    S['gates_plan'] = G['plan']
    S['gates'] = {k: v['ok'] for k, v in G['gates'].items()}
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l.startswith(OVL_FILE + '\t')]
    mrow = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l.startswith(COMMON + '\t')]
    S['provenance_ok'] = provenance_ok908(prov, sha(COMMON), sha(MAIN), sha(OVL_FILE), mrow[0] if len(mrow) == 1 else [])
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + KE + '`') in l)
    zf = json.load(open(MM.ZEROFILL))
    nrec = json.load(open(VB.NFSVN_REC))['summary']
    crec = json.load(open(VN.MCLOCK_ADOPT))['summary']
    krec = json.load(open(VN.KPROC_ADOPT))['summary']
    vrec = json.load(open(VF.VNPAGER_ADOPT))['summary']
    frec = json.load(open(VFS_ADOPT))['summary']
    assert crec['classification'] == krec['classification'] == vrec['classification'] == frec['classification'] == 'CODE+BSS_INFERRED'
    cbi893 = VN.cbi_893(KP.cbi_884(MC.cbi_882(VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, nrec, N.KEY), crec, MC.KEY), krec, KP.KEY), vrec, VN.KEY)
    cbi = VF.cbi_901(cbi893, frec, VF.KEY)
    v = N.apply_changes(MM.verdicts_now(), changes_908(frec['object_match']['changed'], json.load(open(MLOADER_ADOPT))['summary']['object_match']['changed'],
                                                       json.load(open(KMSG_ADOPT))['summary']['object_match']['changed']))
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res and len(cbi) == 27
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi, res)
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['l1']['verdict']]})
    S['expected'] = (S['run_ok'] and S['stderr_as_expected'] and S['probe_stderr_equal_to_control'] and S['canon_sig_equal_to_plan907_f01_probe']
                     and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                     and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                     and len(S['functions']) == 9 and all(x[1] == 'MATCH' for x in S['functions'])
                     and S['stage_plan'] == 908 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE and S['stage_replaced_count'] == 2
                     and S['overlay_sha_ok'] and S['gates_plan'] == 908
                     and sorted(S['gates']) == sorted(SV.GATE_NAMES + GATES908) and len(S['gates']) == 51 and all(S['gates'].values())
                     and S['provenance_ok'] and S['modifications_rows'] == 1
                     and before == dict(OBJECT_MATCH=186, CODE_BSS_INFERRED=27, L1_RESOLVED_MATCH=2, remaining=6, total=221)
                     and after == dict(OBJECT_MATCH=187, CODE_BSS_INFERRED=27, L1_RESOLVED_MATCH=2, remaining=5, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=908, decision='D227', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)}, common_file={COMMON: sha(COMMON)},
                   objects=dict(adopted=[p, sha(p)], plan907_probe=[PROBE_OBJ, sha(PROBE_OBJ)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G,
                   inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM, MC.MINIMON_ADOPT, VN.MCLOCK_ADOPT,
                                                VN.KPROC_ADOPT, VN.KEXEC_ADOPT, VF.VNPAGER_ADOPT, KF.VNPAGER_ADOPT, '09_validation/reconstruction/m5-sparc-kfork-adopt-20261116.json',
                                                VF.LOCKF_ADOPT, VFS_ADOPT, MLOADER_ADOPT, KMSG_ADOPT, VB.NFSVN_REC, PROBE907_REC, '09_validation/reconstruction/m5-sparc-mloader-903-20261116.json',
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
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_kexit.py', 'm5_sparc_kmsg.py', 'm5_sparc_mloader.py', 'stage_sparc.py', 'm5_sparc_vfs.py', 'm5_sparc_lockf.py', 'm5_sparc_kfork.py',
                                                                  'm5_sparc_vnpager.py', 'm5_sparc_kexec.py', 'm5_sparc_vmkern.py', 'm5_sparc_kproc.py', 'm5_sparc_mclock.py',
                                                                  'm5_sparc_xdrmbuf.py', 'm5_sparc_vmres.py', 'm5_sparc_vfsdnlc.py', 'm5_sparc_kclock.py', 'm5_sparc_initmain.py',
                                                                  'm5_sparc_tcpin.py', 'm5_sparc_ufsvfsops.py', 'm5_sparc_ufsalloc.py', 'm5_sparc_ufsinode.py', 'm5_sparc_ufsdir.py',
                                                                  'm5_sparc_ufsvn.py', 'm5_sparc_vfsbio.py', 'm5_sparc_nfsvn.py', 'm5_sparc_minimon.py', 'm5_sparc_specvn.py',
                                                                  'm5_sparc_dsort.py', 'm5_sparc_probe.py', 'm5_sparc_probe2.py', 'm5_sparc_probe3.py', 'l1_sparc.py', 'l1_compare.py',
                                                                  'sparc_reloc.py')},
                   limits='SPARC only (m68k and x86 compile the 07 main file; their stages are shown unchanged by the gates, not compiled); STABS not '
                          'judged (the adopted object differs from the plan 907 f01 object in STABS line numbers only: canon and obj_sig equal); '
                          'the declaration order and the two-line form are not proven by the bytes; byte agreement is not proof of the original source',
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
