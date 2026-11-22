#!/usr/bin/env python3
"""m5_sparc_probe3.py -- plan 835 (M5-SPARC-18): source-variant probes for get_macho_vnode (kern/mach_loader.c): the error
variable initialized, compiled for SPARC, m68k and x86 (mk-183.34) in test-stage copies of the current base stages (07
unchanged).  m5_sparc_probe.py and m5_sparc_probe2.py are used for their helpers only and are not changed.

  python3 10_tools/reconstruction/m5_sparc_probe3.py stage            (08_build/runs/tools/m5p835-{arch}/xNN/src)
  python3 10_tools/reconstruction/m5_sparc_probe3.py cmd              (08_build/runs/tools/m5p835-{arch}-xNN.cmd)
  python3 10_tools/reconstruction/m5_sparc_probe3.py compare RECORD.json
Verdicts are object-level, as in plan 829 (get_macho_vnode is static and has no symbol in the originals).
Plan 836: a leading --plan 836 probes the Net/2 'u_char *opt' pointer form of tcp_output (bsd/netinet/tcp_output.c);
runs m5p836-{arch}-yNN.  Without --plan the tool is plan 835.
Plan 837 (D195, D196): --plan 836 adopt-cmd / adopt-compare RECORD.json compile the common-overlay tcp_output.c once for
SPARC (m3p837-cc) and m68k (m4p837-cc) and compare with the plan 836 y01 objects.
Plan 842: --plan 842 probes declaration and increment forms in waitpgrp (bsd/kern/kern_exit.c) for the SPARC register
allocation difference (f and p->task); runs m5p842-{arch}-zNN on the current stages (m3p841-stage, m4p837-stage,
s6ln-g1a/src), with the SPARC control compared to the plan 832 object V832__L2_154__kern_exit.o (CONF base/ref).
Plan 843: --plan 843 probes declaration and statement orders in ipc_kmsg_copyin (ipc/ipc_kmsg.c 1432-1464) for the SPARC
instruction order of dest / saddr / eaddr; runs m5p843-{arch}-wNN on the plan 842 bases.
  python3 10_tools/reconstruction/m5_sparc_probe3.py --plan N controls   (the control checks of compare only; prints them)
Plan 845: --plan 845 probes miniMon.c (safe_prf *p++ = '\0', the plan 239.1 empty loop and the plan 239 p2 form); its
CONF has bss_only_ok: a control or variant whose L1 reason is exactly __DATA,__bss: unverified with no DIFF function is
recorded as text_data_ok / kept-bss (not OBJECT_MATCH).
Plan 847: --plan 847 probes the VBLK case of spec_open (bsd/specfs/spec_vnodeops.c 241-247): set_blocksize after the
if/else instead of inside the else.
Plan 852: --plan 852 probes the rwvp comparison order of nfs_vnodeops.c line 486 (rp->r_size > vnode_size); its CONF has
sparc_fn: SPARC is judged on that function's own byte and reference differences (fn_fixed), not on the object verdict.
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_probe2 as Q

TOOLS = '08_build/runs/tools'
ARCHS = ('sparc', 'm68k', 'x86')
BASE = {'sparc': '08_build/runs/tools/m3p834-stage', 'm68k': '08_build/runs/tools/m4p832-stage', 'x86': '08_build/runs/s6ln-g1a/src'}
CMDS, REFRUN = P.CMDS, P.REFRUN
ML = 'src/kern/mach_loader.c'
ERR_OLD, ERR_NEW = '\tint\t\t\terror;', '\tint\t\t\terror = 0;'
LK = '\tif (lookupname(path, UIO_SYSSPACE, FOLLOW_LINK,'
RET_OLD = ['\t*vpp = vp;', '\treturn(LOAD_SUCCESS);']
RET_NEW = ['\t*vpp = vp;', '\treturn(error);']
VARIANTS835 = collections.OrderedDict([
    ('x00', ('control', [])),
    ('x01', ('int error = 0', [P.L(ML, 719, ERR_OLD, ERR_NEW)])),
    ('x02', ('error = LOAD_SUCCESS before lookupname', [('block', ML, 725, [LK], ['\terror = LOAD_SUCCESS;', LK], None)])),
    ('x03', ('int error = 0 and return(error) on success', [P.L(ML, 719, ERR_OLD, ERR_NEW), ('block', ML, 777, RET_OLD, RET_NEW, None)])),
])
# plan 836: tcp_output, the Net/2 form (01_resources/upstream/net2/sys/netinet/tcp_output.c:81, 251-254, 347-348)
TO = 'src/bsd/netinet/tcp_output.c'
TI = '\tregister struct tcpiphdr *ti;'
OL = '\t\toptlen = sizeof (tcp_initopt);'
MS_OLD = '\t\t*(u_short *)(tcp_initopt + 2) = htons((u_short) tcp_mss(tp, 0));'
MS_NEW = '\t\t*(u_short *)(opt + 2) = htons((u_short) tcp_mss(tp, 0));'
BC_OLD = '\t\tbcopy((caddr_t)tcp_initopt, (caddr_t)(ti + 1), optlen);'
BC_NEW = '\t\tbcopy((caddr_t)opt, (caddr_t)(ti + 1), optlen);'


def _opt(decl, ms):
    e = [('block', TO, 68, [TI], [TI, decl], None), ('block', TO, 233, [OL], ['\t\topt = tcp_initopt;', OL], None), P.L(TO, 293, BC_OLD, BC_NEW)]
    return e + ([P.L(TO, 235, MS_OLD, MS_NEW)] if ms else [])


VARIANTS836 = collections.OrderedDict([
    ('y00', ('control', [])),
    ('y01', ('Net/2 opt pointer (declaration, opt = tcp_initopt, opt + 2, bcopy opt)', _opt('\tu_char *opt;', True))),
    ('y02', ('opt pointer for the bcopy only', _opt('\tu_char *opt;', False))),
    ('y03', ('y01 with register u_char *opt', _opt('\tregister u_char *opt;', True))),
])
# plan 842: waitpgrp (07_kernel/v183.34/common/src/bsd/kern/kern_exit.c 607-700; m68k overlay 9 lines lower); every edit
# is a block with old68 = old, so m68k is found by its unique text
KE = 'src/bsd/kern/kern_exit.c'
KE_FI = ['\t\t\tcontinue;', '\t\tf++;']
KE_DECL = ['\tregister struct proc *p, *q;', '\tregister struct proc *curproc;', '\tint f, status;']


def _ke(line, old, new):
    return ('block', KE, line, old, new, old)


VARIANTS842 = collections.OrderedDict([
    ('z00', ('control', [])),
    ('z01', ('++f', [_ke(623, KE_FI, [KE_FI[0], '\t\t++f;'])])),
    ('z02', ('f += 1', [_ke(623, KE_FI, [KE_FI[0], '\t\tf += 1;'])])),
    ('z03', ('int f = 0, status (the f = 0 statement left as an empty line)', [_ke(616, ['\tint f, status;', '', '\tf = 0;'], ['\tint f = 0, status;', '', ''])])),
    ('z04', ('int status, f', [_ke(616, ['\tint f, status;'], ['\tint status, f;'])])),
    ('z05', ('int f, status before the register pointers', [_ke(614, KE_DECL, [KE_DECL[2], KE_DECL[0], KE_DECL[1]])])),
    ('z06', ('register curproc before register p, q', [_ke(614, KE_DECL, [KE_DECL[1], KE_DECL[0], KE_DECL[2]])])),   # 614-615 alone also at 467-468
])
# plan 843: ipc_kmsg_copyin (07_kernel/src/ipc/ipc_kmsg.c, the same file for the three architectures); declaration edits use
# the block 1432-1434, statement edits the block 1449-1464 (the only unique blocks around these lines)
IK = 'src/ipc/ipc_kmsg.c'
IK_DECL = ['\tipc_object_t dest;', '\tvm_offset_t saddr, eaddr;', '\tboolean_t complex;']
IK_BODY = ['\tdest = (ipc_object_t) kmsg->ikm_header.msgh_remote_port;', '\tcomplex = FALSE;', '#if\t!MACH_OLD_VM_COPY\t/* plan 269 */',
           '\tuse_page_lists = ipc_kobject_vm_page_list(ip_kotype((ipc_port_t)dest));',
           '\tsteal_pages = ipc_kobject_vm_page_steal(ip_kotype((ipc_port_t)dest));', '#endif', '', '#if\tNORMA_IPC',
           '\tif (IP_NORMA_IS_PROXY((ipc_port_t) dest)) {', '\t\tuse_page_lists = TRUE;', '\t\tsteal_pages = TRUE;', '\t}', '#endif\tNORMA_IPC', '',
           '\tsaddr = (vm_offset_t) (&kmsg->ikm_header + 1);', '\teaddr = (vm_offset_t) &kmsg->ikm_header + kmsg->ikm_header.msgh_size;']


def _ikd(new):
    return [('block', IK, 1432, IK_DECL, new, None)]


def _ikb(new):
    assert len(new) == len(IK_BODY) and sorted(new) == sorted(IK_BODY)     # moves only
    return [('block', IK, 1449, IK_BODY, new, None)]


B = IK_BODY
VARIANTS843 = collections.OrderedDict([
    ('w00', ('control', [])),
    ('w01', ('complex = FALSE before dest = ...', _ikb([B[1], B[0]] + B[2:]))),
    ('w02', ('vm_offset_t saddr, eaddr declared first', _ikd([IK_DECL[1], IK_DECL[0], IK_DECL[2]]))),
    ('w03', ('dest = ... after eaddr (current configuration only)', _ikb(B[1:] + [B[0]]))),
    ('w04', ('declarations complex, dest, saddr/eaddr', _ikd([IK_DECL[2], IK_DECL[0], IK_DECL[1]]))),
    ('w05', ('register ipc_object_t dest', _ikd(['\tregister ipc_object_t dest;'] + IK_DECL[1:]))),
    ('w06', ('saddr, eaddr before dest and complex (current configuration only)', _ikb(B[14:] + B[:14]))),
    ('w07', ('eaddr before saddr', _ikb(B[:14] + [B[15], B[14]]))),
])
del B
# plan 845: miniMon.c (07_kernel/src/kern/miniMon.c, the same file for the three architectures)
MM = 'src/kern/miniMon.c'
MM_NUL = ["\t*p = '\\0';", '\tp = buf;']
MM_TYPE = '\t\tsafe_prf("(Type \'r\' to reboot or \'m\' for monitor)");'
MM_LOOP = ['\t\tdo {', '\t\t} while (0);', MM_TYPE]
_MM01 = [('block', MM, 217, MM_NUL, ["\t*p++ = '\\0';", MM_NUL[1]], None)]
_MM02 = [('block', MM, 159, MM_LOOP, ['', '', MM_TYPE], None)]
_MM04 = [('block', MM, 159, MM_LOOP, ['\t\tdo {', '\t' + MM_TYPE, '\t\t} while (0);'], None)]
VARIANTS845 = collections.OrderedDict([
    ('u00', ('control', [])),
    ('u01', ("safe_prf *p++ = '\\0'", _MM01)),
    ('u02', ('no empty do-while(0) loop (lines 159-160 empty)', _MM02)),
    ('u03', ('u01 + u02', _MM01 + _MM02)),
    ('u04', ('plan 239 p2: the third safe_prf inside do-while(0)', _MM04)),
    ('u05', ('u01 + u04', _MM01 + _MM04)),
])
BSS_ONLY = ['__DATA,__bss: unverified']
# plan 847: spec_open (07_kernel/src/bsd/specfs/spec_vnodeops.c, the same file for the three architectures), block 241-247
SV = 'src/bsd/specfs/spec_vnodeops.c'
SV_VBLK = ['\t\tif ((u_int)major(dev) >= nblkdev)', '\t\t\terror = ENXIO;', '\t\telse {',
           '\t\t\terror = (*bdevsw[major(dev)].d_open)(dev, flag);', '\t\t\tif (error == 0)\t\t\t\t/* plan 354 */',
           '\t\t\t\tset_blocksize(sp, dev);\t\t/* plan 354 (original call 0x139cf8) */', '\t\t}']
SV_FLAT = ['\t\tif ((u_int)major(dev) >= nblkdev)', '\t\t\terror = ENXIO;', '\t\telse',
           '\t\t\terror = (*bdevsw[major(dev)].d_open)(dev, flag);', '\t\tif (error == 0)\t\t\t\t/* plan 354 */',
           '\t\t\tset_blocksize(sp, dev);\t\t/* plan 354 (original call 0x139cf8) */', '\t\t/* plan 847 probe */']
VARIANTS847 = collections.OrderedDict([
    ('s00', ('control', [])),
    ('s01', ('set_blocksize after the if/else', [('block', SV, 241, SV_VBLK, SV_FLAT, None)])),
])
# plan 852: rwvp (07_kernel/src/bsd/nfs/nfs_vnodeops.c line 486, the same file for the three architectures)
NV = 'src/bsd/nfs/nfs_vnodeops.c'
NV_OLD = '\t\t\t\tif (vp->vm_info->vnode_size < rp->r_size)'
NV_NEW = '\t\t\t\tif (rp->r_size > vp->vm_info->vnode_size)'
VARIANTS852 = collections.OrderedDict([
    ('r00', ('control', [])),
    ('r01', ('rwvp: rp->r_size > vp->vm_info->vnode_size', [('block', NV, 486, [NV_OLD], [NV_NEW], None)])),
])
CONF = {835: dict(src=ML, variants=VARIANTS835, run='m5p835', out='p835', ctrl='x00'),
        836: dict(src=TO, variants=VARIANTS836, run='m5p836', out='p836', ctrl='y00'),
        842: dict(src=KE, variants=VARIANTS842, run='m5p842', out='p842', ctrl='z00',
                  base={'sparc': '08_build/runs/tools/m3p841-stage', 'm68k': '08_build/runs/tools/m4p837-stage', 'x86': '08_build/runs/s6ln-g1a/src'},
                  ref={'sparc': '08_build/runs/m3p832-cc/out/V832__L2_154__kern_exit.o'}),
        843: dict(src=IK, variants=VARIANTS843, run='m5p843', out='p843', ctrl='w00',
                  base={'sparc': '08_build/runs/tools/m3p841-stage', 'm68k': '08_build/runs/tools/m4p837-stage', 'x86': '08_build/runs/s6ln-g1a/src'},
                  ref={'sparc': '08_build/runs/m3p832-cc/out/V832__L2_192__ipc_kmsg.o'}),
        845: dict(src=MM, variants=VARIANTS845, run='m5p845', out='p845', ctrl='u00', bss_only_ok=True,
                  base={'sparc': '08_build/runs/tools/m3p841-stage', 'm68k': '08_build/runs/tools/m4p837-stage', 'x86': '08_build/runs/s6ln-g1a/src'},
                  ref={'sparc': '08_build/runs/m3p832-cc/out/V832__L2_341__miniMon.o'}),
        847: dict(src=SV, variants=VARIANTS847, run='m5p847', out='p847', ctrl='s00',
                  base={'sparc': '08_build/runs/tools/m3p841-stage', 'm68k': '08_build/runs/tools/m4p837-stage', 'x86': '08_build/runs/s6ln-g1a/src'},
                  ref={'sparc': '08_build/runs/m3p832-cc/out/V832__L2_307__spec_vnodeops.o'}),
        852: dict(src=NV, variants=VARIANTS852, run='m5p852', out='p852', ctrl='r00', bss_only_ok=True, sparc_fn='_rwvp',
                  base={'sparc': '08_build/runs/tools/m3p850-stage', 'm68k': '08_build/runs/tools/m4p848-stage', 'x86': '08_build/runs/s6ln-g1a/src'},
                  ref={'sparc': '08_build/runs/m3p832-cc/out/V832__L2_357__nfs_vnodeops.o'})}
PLAN = 835
VARIANTS, SRC, CTRL = VARIANTS835, ML, 'x00'


def set_plan(n):
    global PLAN, VARIANTS, SRC, CTRL
    PLAN, VARIANTS, SRC, CTRL = n, CONF[n]['variants'], CONF[n]['src'], CONF[n]['ctrl']


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def bss_only(l1):
    """plan 845: L1 whose only reason is __DATA,__bss unverified and no function is DIFF."""
    return l1['reasons'] == BSS_ONLY and all(f[1] != 'DIFF' for f in l1['not_match_functions'])


def fn_fixed(fn, l1_ctrl, l1_var):
    """plan 852: True when fn had own byte differences in the control and has none (no bytes, no references) in the
    variant, and every other function entry and the object reasons are as in the control."""
    def entry(l1, name):
        e = [f for f in l1['not_match_functions'] if name in f[0]]
        return e[0] if len(e) == 1 else (None if not e else 'many')
    c, v = entry(l1_ctrl, fn), entry(l1_var, fn)
    if c in (None, 'many') or not c[2]:
        return False
    if v == 'many' or (v is not None and (v[2] or v[3])):
        return False
    others = lambda l1: sorted([sorted(f[0]), f[1], f[2], f[3]] for f in l1['not_match_functions'] if fn not in f[0])
    return others(l1_ctrl) == others(l1_var) and l1_ctrl['reasons'] == l1_var['reasons']


def base_of(arch):
    """plan 842: the plan's own base stage when it has one, BASE otherwise (plans 835, 836)."""
    return CONF[PLAN].get('base', BASE)[arch]


def ref_of(arch, tokens):
    """plan 842: the plan's own control reference object when it has one, else REFRUN + the -o name of the line."""
    r = CONF[PLAN].get('ref', {})
    return r[arch] if arch in r else os.path.join(REFRUN[arch], os.path.basename(tokens[tokens.index('-o') + 1]))


def rid(arch, vid):
    return '%s-%s-%s' % (CONF[PLAN]['run'], arch, vid)


def outname(vid, tokens):
    return '%s_%s__%s' % (CONF[PLAN]['out'], vid, os.path.basename(tokens[tokens.index('-o') + 1]))


def topdir(arch):
    return os.path.join(TOOLS, '%s-%s' % (CONF[PLAN]['run'], arch))


def manifest():
    return os.path.join(TOOLS, '%s-stage.manifest.json' % CONF[PLAN]['run'])


def cmd_stage():
    man = {}
    for arch in ARCHS:
        base = base_of(arch)
        bw = P.walk(base)
        top = topdir(arch)
        assert not os.path.exists(top), top
        for vid, (name, edits) in VARIANTS.items():
            dst = os.path.join(top, vid, 'src')
            shutil.copytree(base, dst, symlinks=False)
            changed = []
            for path, es in P.edits_by_file(edits).items():
                p = os.path.join(dst, path)
                t = open(p, encoding='latin1').read()
                n = P.apply_edits(t, es, arch)
                assert n != t
                with open(p, 'w', encoding='latin1', newline='') as f:
                    f.write(n)
                changed.append(path)
            vw = P.walk(dst)
            assert set(vw) == set(bw)
            diff = sorted(k for k in vw if vw[k] != bw[k])
            assert diff == sorted(changed), (arch, vid, diff)
            man.setdefault(arch, {})[vid] = dict(variant=name, changed={k: [bw[k], vw[k]] for k in diff}, files=len(vw))
        man[arch + '_base'] = dict(path=base, files=len(bw))
    json.dump(man, open(manifest(), 'w'), indent=1, sort_keys=True)
    print(json.dumps({a: {v: (x['variant'], sorted(x['changed'])) for v, x in man[a].items()} for a in ARCHS}, indent=1))


def cmd_cmd():
    for arch in ARCHS:
        lines = open(CMDS[arch]).read().split('\n')
        _, t = P.compile_line(lines, SRC)
        for vid, (name, edits) in VARIANTS.items():
            on = outname(vid, t)
            p = os.path.join(TOOLS, rid(arch, vid) + '.cmd')
            with open(p, 'w') as f:
                f.write('# plan %d: %s %s (%s); the %s line of %s with only -o changed\n%s\nEXPECT %s\n'
                        % (PLAN, arch, vid, name, os.path.basename(SRC), CMDS[arch], P.run_line(t, on), on))
            print(p)


def run_ok(arch, vid):
    rdir = os.path.join('08_build/runs', rid(arch, vid))
    for f in ('DONE', 'output.manifest', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
        assert os.path.exists(os.path.join(rdir, f)), (arch, vid, f)
    assert not os.path.exists(os.path.join(rdir, 'FAILED'))
    assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
    assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == os.path.join(topdir(arch), vid, 'src')
    assert open(os.path.join(rdir, 'out', '_log', 'status')).read().split() == ['00', '0'], (arch, vid)
    return rdir


def controls(O):
    """the control checks of compare (plan 843: shared with the controls command)."""
    ctrl = collections.OrderedDict()
    for arch in ARCHS:
        _, t = P.compile_line(open(CMDS[arch]).read().split('\n'), SRC)
        d0 = run_ok(arch, CTRL)
        p0 = os.path.join(d0, 'out', outname(CTRL, t))
        ref = ref_of(arch, t)
        c = dict(object=p0, sha256=sha(p0), reference=ref, file_equal=sha(p0) == sha(ref), canon_equal=P.canon(p0) == P.canon(ref),
                 sig_equal=P.obj_sig(p0) == P.obj_sig(ref), stderr=open(os.path.join(d0, 'out', '_log', '00.err')).read())
        if arch in O:
            c['l1'], c['reference_l1'] = Q.l1(O[arch], p0), Q.l1(O[arch], ref)
        c['ok'] = c['canon_equal'] and c['sig_equal'] and (arch not in O or c['l1'] == c['reference_l1']) and \
            (arch != 'x86' or (c['l1']['verdict'] == 'OBJECT_MATCH' and not c['l1']['reasons'])
             or (CONF[PLAN].get('bss_only_ok', False) and bss_only(c['l1'])))     # plan 845: the x86 reference is bss-only
        ctrl[arch] = c
    return ctrl


def cmd_controls():
    O = {'sparc': P.OrigImg('sparc'), 'x86': P.OrigImg('x86')}
    ctrl = controls(O)
    print(json.dumps({a: dict(reference=c['reference'], canon_equal=c['canon_equal'], sig_equal=c['sig_equal'], l1=c.get('l1'),
                              reference_l1=c.get('reference_l1'), stderr_bytes=len(c['stderr']), ok=c['ok']) for a, c in ctrl.items()}, indent=1))
    assert all(c['ok'] for c in ctrl.values())


def cmd_compare(out):
    O = {'sparc': P.OrigImg('sparc'), 'x86': P.OrigImg('x86')}
    res = collections.OrderedDict()
    ctrl = controls(O)
    assert all(c['ok'] for c in ctrl.values()), {a: c['ok'] for a, c in ctrl.items()}
    for vid, (name, edits) in VARIANTS.items():
        if vid == CTRL:
            continue
        r = dict(variant=name, edits=[[str(x) for x in e] for e in edits], results={})
        for arch in ARCHS:
            _, t = P.compile_line(open(CMDS[arch]).read().split('\n'), SRC)
            dv = run_ok(arch, vid)
            p, p0 = os.path.join(dv, 'out', outname(vid, t)), ctrl[arch]['object']
            rb, rb0 = P.range_bytes(p), P.range_bytes(p0)
            x = dict(object=p, sha256=sha(p), canon_equal=P.canon(p) == P.canon(p0), sig_equal=P.obj_sig(p) == P.obj_sig(p0),
                     functions_same_names=sorted(rb) == sorted(rb0), functions_changed=sorted(n for n in set(rb) & set(rb0) if rb[n] != rb0[n]),
                     stderr=open(os.path.join(dv, 'out', '_log', '00.err')).read())
            x['stderr_equal_to_control'] = x['stderr'] == ctrl[arch]['stderr']
            if arch in O:
                x['l1'] = Q.l1(O[arch], p)
            if arch == 'sparc':
                x['supported'] = x['l1']['verdict'] == 'OBJECT_MATCH' and not x['l1']['reasons'] and x['functions_same_names']
                if CONF[PLAN].get('bss_only_ok', False):                     # plan 845
                    x['text_data_ok'] = bss_only(x['l1']) and x['functions_same_names']
                if CONF[PLAN].get('sparc_fn'):                               # plan 852: judged on the function
                    x['fn_fixed'] = fn_fixed(CONF[PLAN]['sparc_fn'], ctrl[arch]['l1'], x['l1'])
                    x['supported'] = x['fn_fixed'] and x['functions_same_names'] and x['stderr_equal_to_control']
            elif arch == 'x86':
                x['verdict'] = Q.x86_verdict(x['canon_equal'], x['sig_equal'], x['l1']['verdict'], x['l1']['reasons'])
                if CONF[PLAN].get('bss_only_ok', False) and x['verdict'] == 'inconclusive' and bss_only(x['l1']):
                    x['verdict'] = 'kept-bss'                                 # plan 845: changed, L1 bss-only
            else:
                x['verdict'] = 'preserved' if x['canon_equal'] and x['sig_equal'] else 'changed'
            r['results'][arch] = x
        R_ = r['results']
        r['conclusion'] = Q.conclude(R_['sparc']['supported'], R_['x86']['verdict'], R_['m68k']['verdict'])
        if CONF[PLAN].get('sparc_fn'):                                       # plan 852: the x86 control itself is bss-only
            r['conclusion'] = Q.conclude(R_['sparc']['supported'], 'kept' if R_['x86']['verdict'] == 'kept-bss' else R_['x86']['verdict'],
                                         R_['m68k']['verdict'])
        elif CONF[PLAN].get('bss_only_ok', False):                           # plan 845: text and data only, bss unverified
            r['conclusion_text_data'] = Q.conclude(R_['sparc']['supported'] or R_['sparc']['text_data_ok'],
                                                   'kept' if R_['x86']['verdict'] == 'kept-bss' else R_['x86']['verdict'], R_['m68k']['verdict'])
        res[vid] = r
    S = collections.OrderedDict()
    S['controls_ok'] = {a: c['ok'] for a, c in ctrl.items()}
    S['variants'] = {vid: dict(variant=v['variant'], sparc=v['results']['sparc']['l1']['verdict'], sparc_not_match=v['results']['sparc']['l1']['not_match_functions'],
                               x86=v['results']['x86']['verdict'], m68k=v['results']['m68k']['verdict'], conclusion=v['conclusion'],
                               **({'conclusion_text_data': v['conclusion_text_data']} if 'conclusion_text_data' in v else {})) for vid, v in res.items()}
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=PLAN, bases={a: base_of(a) for a in ARCHS} if 'base' in CONF[PLAN] else BASE, runs={a: {v: rid(a, v) for v in VARIANTS} for a in ARCHS},
                   images={a: dict(path=P.IMG[a], sha256=P.IMG_SHA[a]) for a in P.IMG}, stage_manifest=sha(manifest()),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_probe3.py', 'm5_sparc_probe2.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py',
                                                                  'macho_obj.py', 'm3_m68k_diag.py', 'l2_prefix_diff.py')},
                   limits='byte agreement is not proof of the original source; m68k preserved = equal to its control, whose reference '
                          'objects built the byte-identical m68k kernel',
                   controls=ctrl, summary=S, variants=res), open(out, 'w'), indent=1)
    print(json.dumps(S, indent=1))


ADOPT = {'sparc': ('m3p837-cc', '08_build/runs/tools/m3p837-stage', 'V837__', 'V815__'),
         'm68k': ('m4p837-cc', '08_build/runs/tools/m4p837-stage', 'M837_', 'M5_')}
ADOPT_GATES = '08_build/artifacts/m3p837/gates/gates.json'
ADOPT815 = '09_validation/reconstruction/m3-sparc-adopt-20261113.json'
CHANGES = ('09_validation/reconstruction/m5-sparc-common-20261114.json', '09_validation/reconstruction/m5-sparc-common-824-20261114.json',
           '09_validation/reconstruction/m5-sparc-netbuf-adopt-20261114.json', '09_validation/reconstruction/m5-sparc-ifvenip-adopt-20261114.json',
           '09_validation/reconstruction/m5-sparc-vmpager-adopt-20261114.json', '09_validation/reconstruction/m5-sparc-vmregion-adopt-20261114.json')
TO_KEY = 'V815__L2_121__tcp_output.o'
OVL_TO = '07_kernel/v183.34/common/src/bsd/netinet/tcp_output.c'
GATE_NAMES = ['g1', 'm68k', 'm68k822', 'm68k822_manifest', 'm68k824', 'm68k824_manifest', 'm68k830', 'm68k830_manifest', 'm68k832',
              'm68k832_manifest', 'm68k837', 'sparc811', 'sparc815', 'sparc822', 'sparc824', 'sparc828', 'sparc830', 'sparc832', 'sparc834', 'x86']
NOTICE_AT, NOTICE_N = 20, 34                    # the Net/2 notice occupies lines 20-53 of the 183.34 side


def adopt_line(arch):
    rid_, st, new, old = ADOPT[arch]
    _, t = P.compile_line(open(CMDS[arch]).read().split('\n'), TO)
    u = list(t)
    o = u[u.index('-o') + 1]
    assert o.startswith('stage/' + old), o
    u[u.index('-o') + 1] = 'stage/' + new + o[len('stage/' + old):]
    return t, u


def cmd_adopt_cmd():
    assert PLAN == 836
    for arch in ('sparc', 'm68k'):
        t, u = adopt_line(arch)
        p = os.path.join(TOOLS, ADOPT[arch][0] + '.cmd')
        with open(p, 'w') as f:
            f.write('# plan 837 (D195): the tcp_output.c line of %s with the output prefix %s -> %s only\n%s\nEXPECT %s\n'
                    % (CMDS[arch], ADOPT[arch][3], ADOPT[arch][2], ' '.join(u), u[u.index('-o') + 1][len('stage/'):]))
        print(p)


def line_map(stage_text):
    """plan 837: staged line -> plan 836 y01 file line (None for lines with no counterpart)."""
    import common_18334 as C18
    vl = C18.view_lines(stage_text)
    out = {}
    for k, n in enumerate(vl, 1):
        if NOTICE_AT <= k < NOTICE_AT + NOTICE_N:
            continue
        out[n] = k if k < NOTICE_AT else k - NOTICE_N
    return out


def stabs_check(p, q, mp):
    """STABS of p (staged lines) against q (y01 lines): same count, only n_desc differs, line entries mapped by mp."""
    import macho_obj
    a = [y for y in macho_obj.parse(open(p, 'rb').read())['symbols'] if y['stab']]
    b = [y for y in macho_obj.parse(open(q, 'rb').read())['symbols'] if y['stab']]
    if len(a) != len(b):
        return dict(ok=False, why='count %d vs %d' % (len(a), len(b)))
    bad = []
    for x, y in zip(a, b):
        if (x['name'], x['type'], x['sect'], x['value']) != (y['name'], y['type'], y['sect'], y['value']):
            bad.append(('field', x['name']))
        elif x['type'] == 0x44 and mp.get(x['desc']) != y['desc']:
            bad.append(('line', x['desc'], y['desc']))
        elif x['type'] != 0x44 and x['desc'] != y['desc'] and mp.get(x['desc']) != y['desc']:
            bad.append(('desc', x['name'], x['desc'], y['desc']))
    return dict(ok=not bad, count=len(a), differing=sum(1 for x, y in zip(a, b) if x['desc'] != y['desc']), bad=bad[:5])


def cmd_adopt_compare(out):
    import m5_sparc_netbuf as NB
    assert PLAN == 836
    O = P.OrigImg('sparc')
    rows = collections.OrderedDict()
    for arch in ('sparc', 'm68k'):
        rid_, st = ADOPT[arch][:2]
        rdir = os.path.join('08_build/runs', rid_)
        for f in ('DONE', 'output.manifest', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
            assert os.path.exists(os.path.join(rdir, f)), (rid_, f)
        assert not os.path.exists(os.path.join(rdir, 'FAILED'))
        assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
        assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
        assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == st
        assert open(os.path.join(rdir, 'out', '_log', 'status')).read().split() == ['00', '0'], rid_
        t, u = adopt_line(arch)
        p = os.path.join(rdir, 'out', u[u.index('-o') + 1][len('stage/'):])
        y01 = os.path.join('08_build/runs', rid(arch, 'y01'), 'out', outname('y01', t))
        r = dict(object=p, sha256=sha(p), y01=y01, y01_sha256=sha(y01), canon_equal_y01=P.canon(p) == P.canon(y01), sig_equal_y01=P.obj_sig(p) == P.obj_sig(y01),
                 stderr=open(os.path.join(rdir, 'out', '_log', '00.err')).read(),
                 stabs=stabs_check(p, y01, line_map(open(os.path.join(st, TO), encoding='latin1').read())))
        if arch == 'sparc':
            r['l1'] = Q.l1(O, p)
        else:
            ref = os.path.join(REFRUN['m68k'], os.path.basename(t[t.index('-o') + 1]))
            r.update(reference=ref, canon_equal_ref=P.canon(p) == P.canon(ref), sig_equal_ref=P.obj_sig(p) == P.obj_sig(ref))
        rows[arch] = r
    sm = {a: json.load(open(ADOPT[a][1] + '.manifest.json')) for a in ADOPT}
    G = json.load(open(ADOPT_GATES))
    PL = open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n')
    S = collections.OrderedDict()
    S['stderr_empty'] = {a: r['stderr'] == '' for a, r in rows.items()}
    S['sparc_equal_to_y01'] = rows['sparc']['canon_equal_y01'] and rows['sparc']['sig_equal_y01']
    S['sparc_l1'] = rows['sparc']['l1']
    S['m68k_equal_to_y01'] = rows['m68k']['canon_equal_y01'] and rows['m68k']['sig_equal_y01']
    S['m68k_equal_to_reference'] = rows['m68k']['canon_equal_ref'] and rows['m68k']['sig_equal_ref']
    S['stabs'] = {a: r['stabs'] for a, r in rows.items()}
    S['stage_precheck'] = sm['sparc']['plan'] == 837 and all(x['ok'] for x in sm['sparc']['precheck'])
    S['stage_origins'] = {a: {e[0]: e[1] for e in sm[a]['files']}[TO] for a in ADOPT}
    S['gates_plan'] = G['plan']
    S['gates'] = {k: v['ok'] for k, v in G['gates'].items()}
    S['provenance'] = sum(1 for l in PL if l.startswith(OVL_TO + '\t') and ('file SHA-256 ' + sha(OVL_TO)) in l.split('\t')[5]) == 1
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if '`v183.34/common/src/bsd/netinet/tcp_output.c`' in l)
    before, after = NB.recount(json.load(open(ADOPT815))['rows'], [json.load(open(c))['summary']['object_match']['changed'] for c in CHANGES],
                               TO_KEY, S['sparc_l1']['verdict'])
    S['object_match'] = dict(before=before, after=after, changed={TO_KEY: ['NOT_MATCH', S['sparc_l1']['verdict']]})
    S['expected'] = (all(S['stderr_empty'].values()) and S['sparc_equal_to_y01'] and S['sparc_l1']['verdict'] == 'OBJECT_MATCH' and not S['sparc_l1']['reasons']
                     and S['m68k_equal_to_y01'] and S['m68k_equal_to_reference'] and all(v['ok'] for v in S['stabs'].values())
                     and S['stage_precheck'] and S['stage_origins'] == {'sparc': OVL_TO, 'm68k': OVL_TO} and S['gates_plan'] == 837
                     and sorted(S['gates']) == GATE_NAMES and all(S['gates'].values()) and S['provenance'] and S['modifications_rows'] == 1
                     and (before, after) == (163, 164))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=837, decisions=['D195', 'D196'], runs={a: v[0] for a, v in ADOPT.items()},
                   stages={a: dict(path=v[1], manifest_sha256=sha(v[1] + '.manifest.json')) for a, v in ADOPT.items()},
                   overlay={OVL_TO: sha(OVL_TO)}, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), gates=G,
                   inputs={x: sha(x) for x in (ADOPT815,) + CHANGES},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_probe3.py', 'common_18334.py', 'stage_sparc.py', 'stage_m68k.py',
                                                                  'm5_sparc_probe.py', 'm5_sparc_probe2.py', 'm5_sparc_netbuf.py', 'l1_sparc.py')},
                   limits='canon/obj_sig compare executable content without STABS, STABS checked separately by the line map; x86 builds use '
                          'the 07 main tree (unchanged), covered by the stage gates; byte agreement is not proof of the original source',
                   summary=S, rows=rows), open(out, 'w'), indent=1)
    print(json.dumps(S, indent=1))
    assert S['expected']


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--plan']:
        assert int(a[1]) in CONF, a[1]
        set_plan(int(a[1]))
        a = a[2:]
    if a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    elif a == ['controls']:
        cmd_controls()
    elif a == ['adopt-cmd']:
        cmd_adopt_cmd()
    elif len(a) == 2 and a[0] == 'adopt-compare':
        cmd_adopt_compare(a[1])
    else:
        sys.exit(__doc__)
