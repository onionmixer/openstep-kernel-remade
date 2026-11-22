#!/usr/bin/env python3
"""m5_sparc_vmregion.py -- plan 833 (M5-SPARC-16): SPARC probe of vm_alloc_from_regions written from the original bytes
(D024): the pmap_initialized panic check, and in the found branch econtig alignment, pmap_map(econtig, first_addr, 0,
size, VM_PROT_READ|VM_PROT_WRITE, TRUE), econtig += size, virtual_avail = econtig, return of the old econtig.  07 unchanged.

  python3 10_tools/reconstruction/m5_sparc_vmregion.py stage          (08_build/runs/tools/m5p833-stage)
  python3 10_tools/reconstruction/m5_sparc_vmregion.py cmd            (08_build/runs/tools/m5p833-sparc-1.cmd)
  python3 10_tools/reconstruction/m5_sparc_vmregion.py compare RECORD.json
Plan 834 (D194): the text is in 07_kernel/v183.34/sparc/src/vm/vm_mem_region.c (marker plan 834 (SPARC)); run m3p834-cc
compiles it once from m3p834-stage.
  python3 10_tools/reconstruction/m5_sparc_vmregion.py adopt-cmd         (08_build/runs/tools/m3p834-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_vmregion.py adopt-compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_probe2 as Q

BASE = '08_build/runs/tools/m3p832-stage'
STAGE = '08_build/runs/tools/m5p833-stage'
SRC = 'src/vm/vm_mem_region.c'
CTRL = '08_build/runs/m3p815-cc/out/V815__L2_032__vm_mem_region.o'
RID, OUT = 'm5p833-sparc-1', 'P833__L2_032__vm_mem_region.o'
M = '\t/* plan 833 (SPARC) */'
EXT = ['\textern', '\t    vm_offset_t\tvirtual_avail;']
ASRT = ['\tASSERT((align & (align - 1)) == 0);']
RET = ['\t\t\treturn (vm_offset_t) first_addr;']
EDITS = [('block', SRC, 116, EXT, EXT + ['\textern boolean_t\tpmap_initialized;' + M, '\textern vm_offset_t\tecontig;' + M], None),
         ('block', SRC, 120, ASRT, ASRT + ['\tif (pmap_initialized)' + M, '\t\tpanic("vm_mem_alloc_from_regions: pmap_initialized");' + M], None),
         ('block', SRC, 139, RET, ['\t\t\tecontig = (econtig + (align - 1)) & ~(align - 1);' + M,
                                   '\t\t\tpmap_map(econtig, first_addr, 0, size,' + M,
                                   '\t\t\t    VM_PROT_READ|VM_PROT_WRITE, TRUE);' + M,
                                   '\t\t\tfirst_addr = econtig;' + M,
                                   '\t\t\tecontig += size;' + M,
                                   '\t\t\tvirtual_avail = econtig;' + M] + RET, None)]
DATA0, DATA_LEN = 0xf0111ae0, 82             # the original __data of the object: mem_ppi, the new panic text (+4 B), the old one


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def cmd_stage():
    assert not os.path.exists(STAGE)
    bw = P.walk(BASE)
    shutil.copytree(BASE, STAGE, symlinks=False)
    p = os.path.join(STAGE, SRC)
    t = open(p, encoding='latin1').read()
    n = P.apply_edits(t, EDITS, 'sparc')
    with open(p, 'w', encoding='latin1', newline='') as f:
        f.write(n)
    vw = P.walk(STAGE)
    assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
    json.dump(dict(plan=833, base=BASE, stage=STAGE, changed={SRC: [bw[SRC], vw[SRC]]}, added_lines=n.count(M)),
              open(STAGE + '.manifest.json', 'w'), indent=1)
    print('stage', STAGE, 'marked lines', n.count(M))


def cmd_cmd():
    lines = open(P.CMDS['sparc']).read().split('\n')
    _, t = P.compile_line(lines, SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/V815__L2_032__vm_mem_region.o'
    u[u.index('-o') + 1] = 'stage/' + OUT
    p = os.path.join('08_build/runs/tools', RID + '.cmd')
    with open(p, 'w') as f:
        f.write('# plan 833: the vm_mem_region.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), OUT))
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
    S = collections.OrderedDict()
    S['stderr'] = open(os.path.join(rdir, 'out', '_log', '00.err')).read()
    S['l1'] = Q.l1(O, p)
    fr, f0 = P.func_report(O, p, None), P.func_report(O, CTRL, None)
    S['functions'] = {n: dict(before=f0.get(n, {}).get('status'), after=v['status'], byte_differences=v['byte_differences'], refs_differ=v['refs_differ'],
                              refs_unverified=v['refs_unverified']) for n, v in fr.items()}
    rb, rb0 = P.range_bytes(p), P.range_bytes(CTRL)
    S['other_functions_raw_equal'] = {n: rb[n] == rb0[n] for n in rb0 if n != '_vm_alloc_from_regions'}   # information only: __data moves in the object
    S['other_functions_not_worse'] = {n: (v['after'] == 'same' and not P.worse(f0[n], fr[n])) for n, v in S['functions'].items() if n != '_vm_alloc_from_regions'}
    ob = macho_obj.parse(open(p, 'rb').read())
    ds = [s for s in ob['sections'] if s['sectname'] == '__data'][0]
    d = open(p, 'rb').read()[ds['offset']:ds['offset'] + ds['size']]
    S['data'] = dict(size=ds['size'], equal_to_original=(d == O.img.read(DATA0, ds['size'])), original_size=DATA_LEN, text=d.decode('latin1'))
    S['undefined'] = sorted(y['name'] for y in ob['symbols'] if not y['stab'] and y['kind'] == 'UNDF')
    a = S['functions']['_vm_alloc_from_regions']
    S['expected'] = (S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons'] and a['after'] == 'same' and a['byte_differences'] == 0
                     and a['refs_differ'] == 0 and not a['refs_unverified'] and all(S['other_functions_not_worse'].values())
                     and S['data']['equal_to_original'] and S['data']['size'] == DATA_LEN)
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=833, run=RID, stage=dict(path=STAGE, manifest_sha256=sha(STAGE + '.manifest.json')), edits=[[str(x) for x in e] for e in EDITS],
                   objects=dict(probe=[p, sha(p)], control=[CTRL, sha(CTRL)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_vmregion.py', 'm5_sparc_probe.py', 'm5_sparc_probe2.py', 'l1_sparc.py', 'macho_obj.py')},
                   limits='SPARC only: the x86 mk-183.34 and m68k originals have neither path; written from the original bytes (D024), '
                          'not proof of the original source; the conditional form of the original source is not determined',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(S, indent=1))


ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p834-cc', '08_build/runs/tools/m3p834-stage', 'V834__L2_032__vm_mem_region.o'
ADOPT_GATES = '08_build/artifacts/m3p834/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
ADOPT815 = '09_validation/reconstruction/m3-sparc-adopt-20261113.json'
CHANGES = ('09_validation/reconstruction/m5-sparc-common-20261114.json', '09_validation/reconstruction/m5-sparc-common-824-20261114.json',
           '09_validation/reconstruction/m5-sparc-netbuf-adopt-20261114.json', '09_validation/reconstruction/m5-sparc-ifvenip-adopt-20261114.json',
           '09_validation/reconstruction/m5-sparc-vmpager-adopt-20261114.json')
KEY = 'V815__L2_032__vm_mem_region.o'
GATE_NAMES = ['g1', 'm68k', 'm68k822', 'm68k822_manifest', 'm68k824', 'm68k824_manifest', 'm68k830', 'm68k830_manifest', 'm68k832',
              'm68k832_manifest', 'sparc811', 'sparc815', 'sparc822', 'sparc824', 'sparc828', 'sparc830', 'sparc832', 'x86']


def cmd_adopt_cmd():
    lines = open(P.CMDS['sparc']).read().split('\n')
    _, t = P.compile_line(lines, SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/V815__L2_032__vm_mem_region.o'
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    with open(p, 'w') as f:
        f.write('# plan 834 (D194): the vm_mem_region.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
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
    S['file_identical_to_plan833_probe'] = sha(p) == sha(probe)
    if not S['file_identical_to_plan833_probe']:
        S['canon_equal'], S['sig_equal'] = P.canon(p) == P.canon(probe), P.obj_sig(p) == P.obj_sig(probe)
    S['l1'] = Q.l1(O, p)
    sm = json.load(open(ADOPT_STAGE + '.manifest.json'))
    S['stage_precheck'] = sm['plan'] == 834 and all(x['ok'] for x in sm['precheck'])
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
    S['expected'] = (S['stderr_empty'] and S['file_identical_to_plan833_probe'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                     and S['stage_precheck'] and S['stage_origin'] == OVL_FILE and S['gates_plan'] == 834 and sorted(S['gates']) == GATE_NAMES
                     and all(S['gates'].values()) and S['provenance_ok'] and S['modifications_rows'] == 1 and (before, after) == (162, 163))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=834, decision='D194', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={'07_kernel/' + SRC: sha('07_kernel/' + SRC)},
                   objects=dict(adopted=[p, sha(p)], plan833_probe=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, inputs={x: sha(x) for x in (ADOPT815,) + CHANGES},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_vmregion.py', 'stage_sparc.py', 'm5_sparc_netbuf.py', 'm5_sparc_probe.py',
                                                                  'm5_sparc_probe2.py', 'l1_sparc.py')},
                   limits='SPARC only (the x86 mk-183.34 and m68k originals have neither path); written from the original bytes (D024); '
                          'm68k and x86 not compiled, their stages are shown unchanged by the gates',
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
