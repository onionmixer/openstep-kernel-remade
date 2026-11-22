#!/usr/bin/env python3
"""m5_sparc_uname.py -- plan 838 (M5-SPARC-21): SPARC probe of uname (bsd/kern/kern_uname.c) with the machine field as
the SPARC original has it: copyoutstr("Unknown", uap->name->machine, SYS_NMLN, &len) in place of the x86
machine_slot[0].cpu_subtype switch (lines 51-76).  07 unchanged.

  python3 10_tools/reconstruction/m5_sparc_uname.py stage          (08_build/runs/tools/m5p838-stage)
  python3 10_tools/reconstruction/m5_sparc_uname.py cmd            (08_build/runs/tools/m5p838-sparc-1.cmd)
  python3 10_tools/reconstruction/m5_sparc_uname.py compare RECORD.json
Plan 839 (D197): the text is in 07_kernel/v183.34/sparc/src/bsd/kern/kern_uname.c (marker plan 839 (SPARC)); run m3p839-cc
compiles it once from m3p839-stage.
  python3 10_tools/reconstruction/m5_sparc_uname.py adopt-cmd         (08_build/runs/tools/m3p839-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_uname.py adopt-compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_probe2 as Q

BASE = '08_build/runs/tools/m3p837-stage'
STAGE = '08_build/runs/tools/m5p838-stage'
SRC = 'src/bsd/kern/kern_uname.c'
CTRL = '08_build/runs/m3p815-cc/out/V815__L2_174__kern_uname.o'
RID, OUT = 'm5p838-sparc-1', 'P838__L2_174__kern_uname.o'
M = '\t/* plan 838 (SPARC) */'
NEW = '\tu.u_error = copyoutstr("Unknown", uap->name->machine, SYS_NMLN, &len);' + M
FIRST, LAST = '\tswitch (machine_slot[0].cpu_subtype) {', '\t}'
DATA0, DATA_LEN, TEXT_LEN = 0xf010b418, 40, 304
UNDEF = ['_active_u', '_copyoutstr', '_hostname', '_sprintf']


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def edit(text):
    """lines 51-76 (the switch and its closing brace) replaced by NEW; checked."""
    L = text.split('\n')
    assert L[50] == FIRST and L[75] == LAST and L[76] == '}' and L.count(FIRST) == 1, (L[50], L[75], L[76])
    return '\n'.join(L[:50] + [NEW] + L[76:])


def cmd_stage():
    assert not os.path.exists(STAGE)
    bw = P.walk(BASE)
    shutil.copytree(BASE, STAGE, symlinks=False)
    p = os.path.join(STAGE, SRC)
    n = edit(open(p, encoding='latin1').read())
    with open(p, 'w', encoding='latin1', newline='') as f:
        f.write(n)
    vw = P.walk(STAGE)
    assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
    json.dump(dict(plan=838, base=BASE, stage=STAGE, changed={SRC: [bw[SRC], vw[SRC]]}), open(STAGE + '.manifest.json', 'w'), indent=1)
    print('stage', STAGE)


def cmd_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/V815__L2_174__kern_uname.o'
    u[u.index('-o') + 1] = 'stage/' + OUT
    p = os.path.join('08_build/runs/tools', RID + '.cmd')
    with open(p, 'w') as f:
        f.write('# plan 838: the kern_uname.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), OUT))
    print(p)


def cmd_compare(out):
    import macho_obj
    O = P.OrigImg('sparc')
    rdir = os.path.join('08_build/runs', RID)
    for f in ('DONE', 'output.manifest', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
        assert os.path.exists(os.path.join(rdir, f)), f
    assert not os.path.exists(os.path.join(rdir, 'FAILED'))
    assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
    assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == STAGE
    assert open(os.path.join(rdir, 'out', '_log', 'status')).read().split() == ['00', '0']
    p = os.path.join(rdir, 'out', OUT)
    ob = macho_obj.parse(open(p, 'rb').read())
    sec = {s['sectname']: s for s in ob['sections']}
    d = open(p, 'rb').read()
    S = collections.OrderedDict()
    S['stderr'] = open(os.path.join(rdir, 'out', '_log', '00.err')).read()
    S['l1'] = Q.l1(O, p)
    S['sections'] = {k: v['size'] for k, v in sec.items()}
    ds = sec['__data']
    S['data_equal_to_original'] = d[ds['offset']:ds['offset'] + ds['size']] == O.img.read(DATA0, ds['size'])
    S['undefined'] = sorted(y['name'] for y in ob['symbols'] if not y['stab'] and y['kind'] == 'UNDF')
    S['functions'] = {n: v['status'] for n, v in P.func_report(O, p, None).items()}
    S['expected'] = (S['stderr'] == '' and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons'] and S['sections'].get('__text') == TEXT_LEN
                     and S['sections'].get('__data') == DATA_LEN and S['data_equal_to_original'] and S['undefined'] == UNDEF)
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=838, run=RID, stage=dict(path=STAGE, manifest_sha256=sha(STAGE + '.manifest.json')), edit=dict(lines='51-76', new=NEW),
                   objects=dict(probe=[p, sha(p)], control=[CTRL, sha(CTRL)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_uname.py', 'm5_sparc_probe.py', 'm5_sparc_probe2.py', 'l1_sparc.py', 'macho_obj.py')},
                   limits='SPARC only: the machine field differs per architecture (x86 07 switch, m68k overlay switch); byte agreement '
                          'is not proof of the original source',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(S, indent=1))


ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p839-cc', '08_build/runs/tools/m3p839-stage', 'V839__L2_174__kern_uname.o'
ADOPT_GATES = '08_build/artifacts/m3p839/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
ADOPT815 = '09_validation/reconstruction/m3-sparc-adopt-20261113.json'
CHANGES = ('09_validation/reconstruction/m5-sparc-common-20261114.json', '09_validation/reconstruction/m5-sparc-common-824-20261114.json',
           '09_validation/reconstruction/m5-sparc-netbuf-adopt-20261114.json', '09_validation/reconstruction/m5-sparc-ifvenip-adopt-20261114.json',
           '09_validation/reconstruction/m5-sparc-vmpager-adopt-20261114.json', '09_validation/reconstruction/m5-sparc-vmregion-adopt-20261114.json',
           '09_validation/reconstruction/m5-sparc-tcpoutput-adopt-20261114.json')
KEY = 'V815__L2_174__kern_uname.o'
GATE_NAMES = ['g1', 'm68k', 'm68k822', 'm68k822_manifest', 'm68k824', 'm68k824_manifest', 'm68k830', 'm68k830_manifest', 'm68k832',
              'm68k832_manifest', 'm68k837', 'm68k837_manifest', 'sparc811', 'sparc815', 'sparc822', 'sparc824', 'sparc828', 'sparc830',
              'sparc832', 'sparc834', 'sparc837', 'x86']


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/V815__L2_174__kern_uname.o'
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    with open(p, 'w') as f:
        f.write('# plan 839 (D197): the kern_uname.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
    print(p)


def cmd_adopt_compare(out):
    import m5_sparc_netbuf as NB
    O = P.OrigImg('sparc')
    rdir = os.path.join('08_build/runs', ADOPT_RUN)
    for f in ('DONE', 'output.manifest', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
        assert os.path.exists(os.path.join(rdir, f)), f
    assert not os.path.exists(os.path.join(rdir, 'FAILED'))
    assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
    assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == ADOPT_STAGE
    assert open(os.path.join(rdir, 'out', '_log', 'status')).read().split() == ['00', '0']
    p = os.path.join(rdir, 'out', ADOPT_OUT)
    probe = os.path.join('08_build/runs', RID, 'out', OUT)
    S = collections.OrderedDict()
    S['stderr_empty'] = open(os.path.join(rdir, 'out', '_log', '00.err')).read() == ''
    S['file_identical_to_plan838_probe'] = sha(p) == sha(probe)
    S['l1'] = Q.l1(O, p)
    sm = json.load(open(ADOPT_STAGE + '.manifest.json'))
    S['stage_plan'] = sm['plan']
    S['stage_precheck'] = all(x['ok'] for x in sm['precheck'])
    S['stage_origin'] = {e[0]: e[1] for e in sm['files']}[SRC]
    G = json.load(open(ADOPT_GATES))
    S['gates_plan'] = G['plan']
    S['gates'] = {k: v['ok'] for k, v in G['gates'].items()}
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l.startswith(OVL_FILE + '\t')]
    S['provenance_ok'] = len(prov) == 1 and len(prov[0]) == 7 and ('file SHA-256 ' + sha(OVL_FILE)) in prov[0][5]
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    before, after = NB.recount(json.load(open(ADOPT815))['rows'], [json.load(open(c))['summary']['object_match']['changed'] for c in CHANGES],
                               KEY, S['l1']['verdict'])
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['l1']['verdict']]})
    S['expected'] = (S['stderr_empty'] and S['file_identical_to_plan838_probe'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                     and S['stage_plan'] == 839 and S['stage_precheck'] and S['stage_origin'] == OVL_FILE and S['gates_plan'] == 839
                     and sorted(S['gates']) == GATE_NAMES and all(S['gates'].values()) and S['provenance_ok'] and S['modifications_rows'] == 1
                     and (before, after) == (164, 165))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=839, decision='D197', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={'07_kernel/' + SRC: sha('07_kernel/' + SRC)},
                   objects=dict(adopted=[p, sha(p)], plan838_probe=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, inputs={x: sha(x) for x in (ADOPT815,) + CHANGES},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_uname.py', 'stage_sparc.py', 'm5_sparc_netbuf.py', 'm5_sparc_probe.py',
                                                                  'm5_sparc_probe2.py', 'l1_sparc.py')},
                   limits='SPARC only (the x86 and m68k originals have their own machine field forms); written from the original bytes '
                          '(D024); m68k and x86 not compiled, their stages are shown unchanged by the gates',
                   summary=S), open(out, 'w'), indent=1)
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
