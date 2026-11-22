#!/usr/bin/env python3
"""m5_sparc_probe2.py -- plan 829 (M5-SPARC-12): source-variant probes for vm_pager_deallocate and the if_venip.c line
183 load, compiled for SPARC, m68k and x86 (mk-183.34) in test-stage copies of the current base stages (07 unchanged).
m5_sparc_probe.py (plan 821) is used for its helpers only and is not changed.

  python3 10_tools/reconstruction/m5_sparc_probe2.py stage            (08_build/runs/tools/m5p829-{arch}/wNN/src)
  python3 10_tools/reconstruction/m5_sparc_probe2.py cmd              (08_build/runs/tools/m5p829-{arch}-wNN.cmd)
  python3 10_tools/reconstruction/m5_sparc_probe2.py compare RECORD.json
Plan 830 (D191): w03 is in the 183.34 common overlay and the m68k copy of if_venip.c; runs m3p830-cc and m4p830-cc compile it
once from the stages m3p830-stage and m4p830-stage.
  python3 10_tools/reconstruction/m5_sparc_probe2.py adopt-cmd          (08_build/runs/tools/m3p830-cc.cmd, m4p830-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_probe2.py adopt-compare RECORD.json

Verdicts are object-level (plan 829.4): _venip_control has no symbol in the SPARC and x86 originals, so the name-based
per-function report of plan 821 cannot judge it.
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P

TOOLS = '08_build/runs/tools'
BASE = {'sparc': '08_build/runs/tools/m3p828-stage', 'm68k': '08_build/runs/tools/m4p824-stage', 'x86': '08_build/runs/s6ln-g1a/src'}
CMDS = P.CMDS
REFRUN = P.REFRUN
VP, VPH, VNH = P.VP, P.VPH, P.VNH
IV = 'src/bsd/net/if_venip.c'
NEXTMACH_VP = '01_resources/upstream/nextmach/mk-108.1/vm/vm_pager.c'
NM_VP = ['boolean_t vm_pager_deallocate(pager)', '\tvm_pager_t\tpager;', '{', '\tif (pager == vm_pager_null)',
         '\t\tpanic("vm_pager_deallocate: null pager");', '\tif (pager->is_device)', '\t\treturn(device_dealloc(pager));',
         '\treturn(vnode_dealloc(pager));', '}']                                          # NeXTMach vm/vm_pager.c:432-440
VR_VP = ['boolean_t vm_pager_deallocate(pager)'] + P.OLD_VP[1:5] + ['\tif (pager->is_device == 0)', '\t\treturn(vnode_dealloc(pager));',
                                                                    '\telse', '\t\treturn(device_dealloc(pager));', '}']
HDR = [P.L(VPH, 60, 'void\t\tvm_pager_deallocate();', 'boolean_t\tvm_pager_deallocate();'),
       P.L(VNH, 129, 'void\t\tvnode_dealloc();', 'boolean_t\tvnode_dealloc();')]
IV_OLD = '\t\tif (sin->sin_family == AF_INET) {\t/* plan 176.1 (EAFNOSUPPORT after, 0x11f6e0) */'
IV_NEW = '\t\tif (((struct ifreq *)data)->ifr_addr.sa_family == AF_INET) {\t/* plan 176.1 (EAFNOSUPPORT after, 0x11f6e0) */'
ARCHS = ('sparc', 'm68k', 'x86')
VARIANTS = collections.OrderedDict([
    ('w00', ('control', [], [VP, IV])),
    ('w01', ('VN: NeXTMach body, boolean_t declarations', [('block', VP, 92, P.OLD_VP, NM_VP, P.OLD_VP68)] + HDR, [VP])),
    ('w02', ('VR: vnode first if/else with returns, boolean_t declarations', [('block', VP, 92, P.OLD_VP, VR_VP, P.OLD_VP68)] + HDR, [VP])),
    ('w03', ('IS: line 183 reads ifr_addr.sa_family (u_short)', [P.L(IV, 183, IV_OLD, IV_NEW, 184)], [IV])),
])
TARGET = {VP: '_vm_pager_deallocate', IV: '_venip_control'}


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def rid(arch, vid):
    return 'm5p829-%s-%s' % (arch, vid)


def outname(vid, tokens):
    return 'p829_%s__%s' % (vid, os.path.basename(tokens[tokens.index('-o') + 1]))


# ---- pure parts (tested by test_m5_sparc_probe2.py) ----
def x86_verdict(canon_equal, sig_equal, l1_verdict, reasons):
    if canon_equal and sig_equal:
        return 'preserved'
    if l1_verdict == 'OBJECT_MATCH' and not reasons:
        return 'kept'
    if l1_verdict == 'NOT_MATCH' and any(r.endswith(': fail') for r in reasons):   # a section with byte or reference differences
        return 'conflict'
    return 'inconclusive'


def conclude(sparc_ok, x86, m68k):
    if not sparc_ok:
        return 'not supported'
    if x86 in ('preserved', 'kept') and m68k == 'preserved':
        return 'shared candidate'
    return 'SPARC only (%s)' % ', '.join('%s %s' % (a, v) for a, v in (('x86', x86), ('m68k', m68k)) if v not in ('preserved', 'kept'))


# ---- stage / cmd ----
def cmd_stage():
    nm = open(NEXTMACH_VP, encoding='latin1').read().split('\n')
    assert nm[431:440] == NM_VP, 'NeXTMach text'
    man = {}
    for arch in ARCHS:
        base = BASE[arch]
        bw = P.walk(base)
        top = os.path.join(TOOLS, 'm5p829-' + arch)
        assert not os.path.exists(top), top
        for vid, (name, edits, srcs) in VARIANTS.items():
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
            assert diff == sorted(changed), (arch, vid, diff, changed)
            man.setdefault(arch, {})[vid] = dict(variant=name, changed={k: [bw[k], vw[k]] for k in diff}, files=len(vw))
        man[arch + '_base'] = dict(path=base, files=len(bw))
    json.dump(man, open(os.path.join(TOOLS, 'm5p829-stage.manifest.json'), 'w'), indent=1, sort_keys=True)
    print(json.dumps({a: {v: (x['variant'], sorted(x['changed'])) for v, x in man[a].items()} for a in ARCHS}, indent=1))


def cmd_cmd():
    for arch in ARCHS:
        lines = open(CMDS[arch]).read().split('\n')
        for vid, (name, edits, srcs) in VARIANTS.items():
            runs, exp = [], []
            for s in srcs:
                _, t = P.compile_line(lines, s)
                on = outname(vid, t)
                runs.append(P.run_line(t, on))
                exp.append('EXPECT ' + on)
            p = os.path.join(TOOLS, rid(arch, vid) + '.cmd')
            with open(p, 'w') as f:
                f.write('# plan 829: %s %s (%s); lines of %s with only -o changed\n' % (arch, vid, name, CMDS[arch]))
                f.write('\n'.join(runs + exp) + '\n')
            print(p)


# ---- compare ----
def run_ok(arch, vid):
    r = rid(arch, vid)
    rdir = os.path.join('08_build/runs', r)
    for f in ('DONE', 'output.manifest', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
        assert os.path.exists(os.path.join(rdir, f)), (r, f)
    assert not os.path.exists(os.path.join(rdir, 'FAILED'))
    assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
    assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == os.path.join(TOOLS, 'm5p829-' + arch, vid, 'src')
    st = [l.split() for l in open(os.path.join(rdir, 'out', '_log', 'status')).read().splitlines()]
    assert len(st) == len(VARIANTS[vid][2]) and all(x[1] == '0' for x in st), (r, st)
    return rdir


def l1(O, p):
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    return dict(verdict=c['object_verdict'], reasons=c['object_reasons'],
                not_match_functions=[[f['names'], f['verdict'], f.get('byte_differences'), f.get('refs_differ')] for f in c['functions'] if f['verdict'] != 'MATCH'])


def franges(p):
    ob, ts, fs = P.functions(p)
    return [[sorted(n), lo, hi] for n, lo, hi in fs]


def cmd_compare(out):
    O = {'sparc': P.OrigImg('sparc'), 'x86': P.OrigImg('x86')}
    ctrl, res = collections.OrderedDict(), collections.OrderedDict()
    for arch in ARCHS:
        lines = open(CMDS[arch]).read().split('\n')
        d0 = run_ok(arch, 'w00')
        for k, s in enumerate(VARIANTS['w00'][2]):
            _, t = P.compile_line(lines, s)
            p0 = os.path.join(d0, 'out', outname('w00', t))
            ref = os.path.join(REFRUN[arch], os.path.basename(t[t.index('-o') + 1]))
            c = dict(object=p0, sha256=sha(p0), reference=ref, reference_sha256=sha(ref), file_equal=sha(p0) == sha(ref),
                     canon_equal=P.canon(p0) == P.canon(ref), sig_equal=P.obj_sig(p0) == P.obj_sig(ref),
                     stderr=open(os.path.join(d0, 'out', '_log', '%02d.err' % k)).read())
            if arch in O:
                c['l1'], c['reference_l1'] = l1(O[arch], p0), l1(O[arch], ref)
            c['ok'] = c['canon_equal'] and c['sig_equal'] and (arch not in O or c['l1'] == c['reference_l1']) and \
                (arch != 'x86' or (c['l1']['verdict'] == 'OBJECT_MATCH' and not c['l1']['reasons']))
            ctrl['%s:%s' % (arch, s)] = c
    for vid, (name, edits, srcs) in VARIANTS.items():
        if vid == 'w00':
            continue
        r = dict(variant=name, edits=[[str(x) for x in e] for e in edits], results={})
        for arch in ARCHS:
            lines = open(CMDS[arch]).read().split('\n')
            dv, d0 = run_ok(arch, vid), os.path.join('08_build/runs', rid(arch, 'w00'))
            for k, s in enumerate(srcs):
                _, t = P.compile_line(lines, s)
                p = os.path.join(dv, 'out', outname(vid, t))
                p0 = os.path.join(d0, 'out', outname('w00', t))
                rb, rb0 = P.range_bytes(p), P.range_bytes(p0)
                x = dict(source=s, object=p, sha256=sha(p), canon_equal=P.canon(p) == P.canon(p0), sig_equal=P.obj_sig(p) == P.obj_sig(p0),
                         functions_same_names=[a[0] for a in franges(p)] == [a[0] for a in franges(p0)],
                         functions_changed=sorted(n for n in set(rb) & set(rb0) if rb[n] != rb0[n]),
                         stderr=open(os.path.join(dv, 'out', '_log', '%02d.err' % k)).read())
                x['stderr_equal_to_control'] = set(x['stderr'].split('\n')) == set(ctrl['%s:%s' % (arch, s)]['stderr'].split('\n'))
                if arch in O:
                    x['l1'] = l1(O[arch], p)
                if arch == 'sparc':
                    x['supported'] = x['l1']['verdict'] == 'OBJECT_MATCH' and not x['l1']['reasons'] and x['functions_same_names']
                elif arch == 'x86':
                    x['verdict'] = x86_verdict(x['canon_equal'], x['sig_equal'], x['l1']['verdict'], x['l1']['reasons'])
                else:
                    x['verdict'] = 'preserved' if x['canon_equal'] and x['sig_equal'] else 'changed'
                r['results'][arch] = x
        R_ = r['results']
        r['conclusion'] = conclude(R_['sparc']['supported'], R_['x86']['verdict'], R_['m68k']['verdict'])
        res[vid] = r
    S = collections.OrderedDict()
    S['controls_ok'] = {k: v['ok'] for k, v in ctrl.items()}
    S['variants'] = {vid: dict(variant=v['variant'], sparc=v['results']['sparc']['l1']['verdict'], sparc_reasons=v['results']['sparc']['l1']['reasons'],
                               x86=v['results']['x86']['verdict'], m68k=v['results']['m68k']['verdict'], conclusion=v['conclusion']) for vid, v in res.items()}
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=829, bases=BASE, runs={a: {v: rid(a, v) for v in VARIANTS} for a in ARCHS},
                   images={a: dict(path=P.IMG[a], sha256=P.IMG_SHA[a]) for a in P.IMG},
                   stage_manifest=sha(os.path.join(TOOLS, 'm5p829-stage.manifest.json')),
                   reference_text={NEXTMACH_VP: 'https://github.com/johnsonjh/NeXTMach.git f6bdb9c3268f0eadc545d41bcc0564453b17001e mk-108.1/vm/vm_pager.c:432-440'},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_probe2.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'macho_obj.py',
                                                                  'm3_m68k_diag.py', 'l2_prefix_diff.py')},
                   limits='byte agreement is not proof of the original source; w01/w02 change vm_pager.h and vnode_pager.h, which other objects '
                          'use, and conflict with the void vnode_dealloc definition in vnode_pager.c (only vm_pager.o is compiled); '
                          'm68k preserved = equal to its control, whose reference objects built the byte-identical m68k kernel',
                   controls=ctrl, summary=S, variants=res), open(out, 'w'), indent=1)
    print(json.dumps(S, indent=1))
    assert all(S['controls_ok'].values()), S['controls_ok']


ADOPT = {'sparc': ('m3p830-cc', '08_build/runs/tools/m3p830-stage', 'V815__', 'V830__'),
         'm68k': ('m4p830-cc', '08_build/runs/tools/m4p830-stage', 'M5_', 'M830_')}
ADOPT_GATES = '08_build/artifacts/m3p830/gates/gates.json'
ADOPT815 = '09_validation/reconstruction/m3-sparc-adopt-20261113.json'
CHANGES = ('09_validation/reconstruction/m5-sparc-common-20261114.json', '09_validation/reconstruction/m5-sparc-common-824-20261114.json',
           '09_validation/reconstruction/m5-sparc-netbuf-adopt-20261114.json')
IV_KEY = 'V815__L2_122__if_venip.o'
IV_FILES = {'common': '07_kernel/v183.34/common/' + IV, 'm68k': '07_kernel/v183.34/m68k/' + IV}


def adopt_line(arch):
    rid_, st, old, new = ADOPT[arch]
    _, t = P.compile_line(open(CMDS[arch]).read().split('\n'), IV)
    u = list(t)
    o = u[u.index('-o') + 1]
    assert o.startswith('stage/' + old), o
    u[u.index('-o') + 1] = 'stage/' + new + o[len('stage/' + old):]
    return t, u


def cmd_adopt_cmd():
    for arch in ('sparc', 'm68k'):
        t, u = adopt_line(arch)
        p = os.path.join(TOOLS, ADOPT[arch][0] + '.cmd')
        with open(p, 'w') as f:
            f.write('# plan 830 (D191): the if_venip.c line of %s with the output prefix %s -> %s only\n%s\nEXPECT %s\n'
                    % (CMDS[arch], ADOPT[arch][2], ADOPT[arch][3], ' '.join(u), u[u.index('-o') + 1][len('stage/'):]))
        print(p)


def adopt_run_ok(arch):
    rid_, st = ADOPT[arch][:2]
    rdir = os.path.join('08_build/runs', rid_)
    for f in ('DONE', 'output.manifest', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
        assert os.path.exists(os.path.join(rdir, f)), (rid_, f)
    assert not os.path.exists(os.path.join(rdir, 'FAILED'))
    assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
    assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == st
    st_ = [l.split() for l in open(os.path.join(rdir, 'out', '_log', 'status')).read().splitlines()]
    assert st_ == [['00', '0']], st_
    return rdir


def cmd_adopt_compare(out):
    import m5_sparc_netbuf as NB
    O = P.OrigImg('sparc')
    rows = collections.OrderedDict()
    for arch in ('sparc', 'm68k'):
        rdir = adopt_run_ok(arch)
        t, u = adopt_line(arch)
        p = os.path.join(rdir, 'out', u[u.index('-o') + 1][len('stage/'):])
        if arch == 'sparc':
            ref = os.path.join('08_build/runs', rid('sparc', 'w03'), 'out', outname('w03', t))
        else:
            ref = os.path.join(REFRUN['m68k'], os.path.basename(t[t.index('-o') + 1]))
        r = dict(object=p, sha256=sha(p), reference=ref, reference_sha256=sha(ref), file_equal=sha(p) == sha(ref),
                 canon_equal=P.canon(p) == P.canon(ref), sig_equal=P.obj_sig(p) == P.obj_sig(ref),
                 stderr=open(os.path.join(rdir, 'out', '_log', '00.err')).read())
        if arch == 'sparc':
            r['l1'] = l1(O, p)
        rows[arch] = r
    sm = {a: json.load(open(ADOPT[a][1] + '.manifest.json')) for a in ADOPT}
    G = json.load(open(ADOPT_GATES))
    prov = {k: [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l.startswith(v + '\t')]
            for k, v in IV_FILES.items()}
    S = collections.OrderedDict()
    S['stderr_empty'] = {a: r['stderr'] == '' for a, r in rows.items()}
    S['sparc_equal_to_plan829_w03'] = rows['sparc']['canon_equal'] and rows['sparc']['sig_equal']
    S['sparc_l1'] = rows['sparc']['l1']
    S['m68k_equal_to_m7p787'] = rows['m68k']['canon_equal'] and rows['m68k']['sig_equal']
    S['file_equal'] = {a: r['file_equal'] for a, r in rows.items()}
    S['stage_precheck'] = sm['sparc']['plan'] == 830 and all(x['ok'] for x in sm['sparc']['precheck'])
    S['stage_origins'] = {a: {e[0]: e[1] for e in sm[a]['files']}[IV] for a in ADOPT}
    S['gates'] = {k: v['ok'] for k, v in G['gates'].items()}
    S['provenance'] = {k: len(v) == 1 and len(v[0]) == 7 and ('file SHA-256 ' + sha(IV_FILES[k])) in v[0][5] for k, v in prov.items()}
    S['modifications_rows'] = {k: sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`' + v[len('07_kernel/'):] + '`') in l and 'plan 830' in l)
                               for k, v in IV_FILES.items()}
    before, after = NB.recount(json.load(open(ADOPT815))['rows'], [json.load(open(c))['summary']['object_match']['changed'] for c in CHANGES],
                               IV_KEY, rows['sparc']['l1']['verdict'])
    S['object_match'] = dict(before=before, after=after, changed={IV_KEY: ['NOT_MATCH', rows['sparc']['l1']['verdict']]})
    S['expected'] = (all(S['stderr_empty'].values()) and S['sparc_equal_to_plan829_w03'] and S['sparc_l1']['verdict'] == 'OBJECT_MATCH'
                     and not S['sparc_l1']['reasons'] and S['m68k_equal_to_m7p787'] and S['stage_precheck']
                     and S['stage_origins'] == {'sparc': IV_FILES['common'], 'm68k': IV_FILES['m68k']}
                     and len(S['gates']) == 13 and all(S['gates'].values()) and all(S['provenance'].values())
                     and S['modifications_rows'] == {'common': 1, 'm68k': 1} and (before, after) == (160, 161))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=830, decision='D191', runs={a: v[0] for a, v in ADOPT.items()},
                   stages={a: dict(path=v[1], manifest_sha256=sha(v[1] + '.manifest.json')) for a, v in ADOPT.items()},
                   overlay={v: sha(v) for v in IV_FILES.values()}, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, inputs={x: sha(x) for x in (ADOPT815,) + CHANGES},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_probe2.py', 'common_18334.py', 'stage_sparc.py', 'stage_m68k.py',
                                                                  'm5_sparc_probe.py', 'm5_sparc_netbuf.py', 'l1_sparc.py')},
                   limits='byte agreement is not proof of the original source; other forms giving the same bytes were not tried; x86 builds use '
                          'the 07 main tree (unchanged) and are covered by the stage gates only',
                   summary=S, rows=rows), open(out, 'w'), indent=1)
    print(json.dumps(S, indent=1))
    assert S['expected']


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    elif a == ['adopt-cmd']:
        cmd_adopt_cmd()
    elif len(a) == 2 and a[0] == 'adopt-compare':
        cmd_adopt_compare(a[1])
    else:
        sys.exit(__doc__)
