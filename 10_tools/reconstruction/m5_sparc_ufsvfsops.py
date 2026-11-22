#!/usr/bin/env python3
"""m5_sparc_ufsvfsops.py -- plan 864 (M5-SPARC-47): SPARC probe of bsd/ufs/ufs_vfsops.c without the i386 superblock byte
swap of plan 216: v01 = the seven swap groups (07 lines 257-258, 308, 329, 337, 416, 691, 715) each under #ifndef sparc, at
the places of the plan 450 m68k overlay; char unused[64] (plan 216.1) is kept (the SPARC frames already equal the
original).  The SPARC original image has no _byte_swap_superblock or _byte_swap_ints.  The probe (plan 864) leaves 07
unchanged; SPARC only.
Plan 865 (D209): the v01 text is in 07_kernel/v183.34/sparc/src/bsd/ufs/ufs_vfsops.c (markers plan 865 (SPARC)); run m3p865-cc
compiles it once from m3p865-stage.
  python3 10_tools/reconstruction/m5_sparc_ufsvfsops.py adopt-cmd         (08_build/runs/tools/m3p865-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_ufsvfsops.py adopt-compare RECORD.json

  python3 10_tools/reconstruction/m5_sparc_ufsvfsops.py stage          (08_build/runs/tools/m5p864-stage)
  python3 10_tools/reconstruction/m5_sparc_ufsvfsops.py cmd            (08_build/runs/tools/m5p864-sparc-1.cmd)
  python3 10_tools/reconstruction/m5_sparc_ufsvfsops.py compare RECORD.json
"""
import sys, os, re, json, shutil, hashlib, collections, struct

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P

BASE = '08_build/runs/tools/m3p863-stage'
STAGE = '08_build/runs/tools/m5p864-stage'
SRC = 'src/bsd/ufs/ufs_vfsops.c'
MAIN = '07_kernel/' + SRC
OUT0 = 'V815__L2_157__ufs_vfsops.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_157__ufs_vfsops.o'
CTRL_SHA_FULL = '1df84d69a23d419cad60dc1d8a75feb379c92d901fb87d68516fd6562ac68390'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p815-cc/out/_log/316.err'
RID, OUT = 'm5p864-sparc-1', 'P864__L2_157__ufs_vfsops.o'
GUARD = '#ifndef\tsparc\t/* plan 864 (SPARC): i386 byte swap (plan 216) not in the SPARC original */'
ENDG = '#endif\t/* plan 864 (SPARC) */'
GROUPS = [(257, 258), (308, 308), (329, 329), (337, 337), (416, 416), (691, 691), (715, 715)]   # 07 lines (1-based, inclusive)
ANCH = {257: '\t\t\t\tfsp = tp->b_un.b_fs;\t/* plan 216 (original 0x1433d4) */', 258: '\t\t\t\tbyte_swap_superblock(fsp);',
        308: '\tbyte_swap_superblock(fsp);\t/* plan 216 (original 0x1433a0) */', 329: '\t\tbyte_swap_superblock(fsp);\t/* plan 216 (original 0x143427) */',
        337: '\t\tbyte_swap_superblock(fsp);\t/* plan 216 (original 0x143469) */',
        416: '\t\tbyte_swap_ints(space, size / sizeof (int));\t/* plan 216 (original 0x1435d7) */',
        691: '\tbyte_swap_superblock(bp->b_un.b_fs);', 715: '\t\tbyte_swap_ints(bp->b_un.b_addr, size / sizeof (int));\t/* plan 216 (original 0x143b3a) */'}
TEXT0, TEXT_LEN, DATA0, DATA_LEN = 0xf00506e8, 3236, 0xf010f090, 203
GONE_UNDEF = ['_byte_swap_ints', '_byte_swap_superblock']
LOCALS = {32: re.compile(r'^_ufsrootdone\.\d+$'), 44: re.compile(r'^_initdone\.\d+$')}


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_ufsvfsops.py) ----
def edit(text):
    """the seven swap groups of the 07 file each between GUARD and ENDG (the later group first); every anchor is checked."""
    L = text.split('\n')
    assert all(L[k - 1] == v for k, v in ANCH.items()), 'anchors'
    assert sum('byte_swap' in l for l in L) == 7
    for a, b in reversed(GROUPS):
        L = L[:a - 1] + [GUARD] + L[a - 1:b] + [ENDG] + L[b:]
    return '\n'.join(L)


def symbol_gate(ctrl, new):
    """ctrl, new: [(name, kind, section or None, ext, value relative to its section or the COMMON size)].  Text names and
    binding as in the control; external data names and offsets as in the control; at each LOCALS offset exactly one
    non-external symbol matching its pattern (the number may change); COMMON names and sizes as in the control; undefined =
    the control's less GONE_UNDEF; sections only __text/__data; no duplicate names."""
    def pick(s, kind, sec=None, val=True, ext=None):
        return sorted((n, e, v) if val else (n, e) for n, k, ss, e, v in s if k == kind and (sec is None or ss == sec) and (ext is None or e == ext))
    cu = sorted(n for n, k, *_ in ctrl if k == 'UNDF')
    R = dict(text=pick(new, 'SECT', '__text', False), data_ext=pick(new, 'SECT', '__data', ext=True), data_local=pick(new, 'SECT', '__data', ext=False),
             common=pick(new, 'COMMON'), undefined=sorted(n for n, k, *_ in new if k == 'UNDF'),
             other=sorted({(k, ss) for n, k, ss, e, v in new if k not in ('SECT', 'COMMON', 'UNDF') or (k == 'SECT' and ss not in ('__text', '__data'))}))
    names = [n for n, *_ in new]
    loc_ok = (len(R['data_local']) == len(LOCALS) and sorted(v for _, _, v in R['data_local']) == sorted(LOCALS)
              and all(LOCALS[v].match(n) for n, _, v in R['data_local'])
              and sorted(v for _, _, v in pick(ctrl, 'SECT', '__data', ext=False)) == sorted(LOCALS)
              and all(LOCALS[v].match(n) for n, _, v in pick(ctrl, 'SECT', '__data', ext=False)))
    R['ok'] = (R['text'] == pick(ctrl, 'SECT', '__text', False) and R['data_ext'] == pick(ctrl, 'SECT', '__data', ext=True) and loc_ok
               and R['common'] == pick(ctrl, 'COMMON') and set(GONE_UNDEF) <= set(cu) and R['undefined'] == sorted(set(cu) - set(GONE_UNDEF))
               and not R['other'] and len(names) == len(set(names)))
    return R


def obj_symbols(ob):
    secs = {s['index']: s for s in ob['sections']}
    out = []
    for y in ob['symbols']:
        if y['stab']:
            continue
        s = secs.get(y['sect']) if y['kind'] == 'SECT' else None
        out.append((y['name'], y['kind'], s['sectname'] if s else None, bool(y['ext']), y['value'] - s['addr'] if s else y['value']))
    return out


def manifest_entry(rdir, rel):
    for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
        f = l.split()
        if len(f) == 3 and f[2] == rel:
            return f[0], int(f[1])
    return None


def frames(d, ob, fs):
    """{function: [save immediates]} read inside each function's own range."""
    ts = [s for s in ob['sections'] if s['sectname'] == '__text'][0]
    out = {}
    for n, l, h in fs:
        v = []
        for k in range(l, min(h, l + 16), 4):
            w = struct.unpack('>I', d[ts['offset'] + k:ts['offset'] + k + 4])[0]
            if (w >> 30) == 2 and ((w >> 19) & 0x3f) == 0x3c and (w & 0x2000):
                v.append((w & 0x1fff) - 0x2000 if w & 0x1000 else (w & 0x1fff))
        out[n[0]] = v
    return out


# ---- file parts ----
def cmd_stage():
    assert not os.path.exists(STAGE)
    bw = P.walk(BASE)
    assert bw[SRC] == sha(MAIN)
    shutil.copytree(BASE, STAGE, symlinks=False)
    p = os.path.join(STAGE, SRC)
    n = edit(open(p, encoding='latin1').read())
    with open(p, 'w', encoding='latin1', newline='') as f:
        f.write(n)
    vw = P.walk(STAGE)
    assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
    json.dump(dict(plan=864, base=BASE, stage=STAGE, changed={SRC: [bw[SRC], vw[SRC]]}), open(STAGE + '.manifest.json', 'w'), indent=1)
    print('stage', STAGE)


def cmd_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + OUT
    p = os.path.join('08_build/runs/tools', RID + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 864: the ufs_vfsops.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), OUT))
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
    d = open(p, 'rb').read()
    S = collections.OrderedDict()
    S['control_sha_ok'] = sha(CTRL) == CTRL_SHA_FULL
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['output_manifest_ok'] = manifest_entry(rdir, 'stage/' + OUT) == (sha(p), os.path.getsize(p))
    S['tools_equal_to_control_run'] = open(os.path.join(rdir, 'tools.actual')).read() == open(CTRL_TOOLS).read()
    S['stderr'] = open(os.path.join(rdir, 'out', '_log', '00.err')).read()
    S['stderr_equal_to_control'] = S['stderr'] == open(CTRL_ERR).read() == ''
    ob, cb = macho_obj.parse(d), macho_obj.parse(open(CTRL, 'rb').read())
    S['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    S['symbols'] = symbol_gate(obj_symbols(cb), obj_symbols(ob))
    _, _, fs = P.functions(p)
    S['frames'] = frames(d, ob, fs)
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    S['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
    S['gates_ok'] = (S['control_sha_ok'] and S['image_sha_ok'] and S['output_manifest_ok'] and S['tools_equal_to_control_run'] and S['stderr_equal_to_control']
                     and S['symbols']['ok'] and len(S['symbols']['text']) == 12 and len(S['symbols']['data_ext']) == 2 and len(S['symbols']['data_local']) == 2
                     and len(S['symbols']['common']) == 14 and len(S['symbols']['undefined']) == 35)
    S['supported'] = (S['gates_ok'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                      and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                      and S['sections'] == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN]] and S['frames'].get('_mountfs') == [-176])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=864, run=RID, stage=dict(path=STAGE, manifest_sha256=sha(STAGE + '.manifest.json')),
                   edit=dict(groups=GROUPS, guard=GUARD, endif=ENDG),
                   objects=dict(probe=[p, sha(p)], control=[CTRL, sha(CTRL)]), control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_ufsvfsops.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py',
                                                                  'macho_obj.py')},
                   limits='SPARC only (the x86 original has the byte swap; m68k uses its plan 450 overlay with unused[58]); the control is not '
                          'recompiled (plan 864.1: same 85 dependencies, same tools); STABS not judged; the source spelling and the unused filler '
                          'are inferred; byte agreement is not proof of the original source; no runtime or whole-kernel claim',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: v for k, v in S.items() if k != 'functions'}, indent=1))


ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p865-cc', '08_build/runs/tools/m3p865-stage', 'V865__L2_157__ufs_vfsops.o'
ADOPT_GATES = '08_build/artifacts/m3p865/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
KEY = OUT0
PROBE_REC = '09_validation/reconstruction/m5-sparc-ufsvfsops-20261115.json'
UFSALLOC_ADOPT = '09_validation/reconstruction/m5-sparc-ufsalloc-adopt-20261115.json'


def changes_865():
    """the recorded OBJECT_MATCH changes after plan 841, in order: plans 848, 850, 855, 857, 859, 861 and 863 (D208)."""
    import m5_sparc_ufsalloc as UA
    return UA.changes_863() + [json.load(open(UFSALLOC_ADOPT))['summary']['object_match']['changed']]


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 865 (D209): the ufs_vfsops.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
    print(p)


def cmd_adopt_compare(out):
    import m5_sparc_minimon as MM
    import m5_sparc_specvn as SV
    import m5_sparc_nfsvn as N
    import m5_sparc_vfsbio as VB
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
    pdir = os.path.join('08_build/runs', RID)
    probe = os.path.join(pdir, 'out', OUT)
    S = collections.OrderedDict()
    S['output_manifest_ok'] = manifest_entry(rdir, 'stage/' + ADOPT_OUT) == (sha(p), os.path.getsize(p))
    S['stderr_equal_to_plan864_run'] = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read() == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() == b''
    S['tools_equal_to_plan864_and_control_runs'] = (open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(pdir, 'tools.actual')).read()
                                                    == open(CTRL_TOOLS).read())
    S['file_identical_to_plan864_probe'] = sha(p) == sha(probe)
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    sm = json.load(open(ADOPT_STAGE + '.manifest.json'))
    S['stage_plan'] = sm['plan']
    S['stage_precheck'] = [x['check'] for x in sm['precheck'] if x['ok']]
    S['stage_precheck_ok'] = len(sm['precheck']) == 3 and all(x['ok'] for x in sm['precheck'])
    S['stage_origin'] = {e_[0]: e_[1] for e_ in sm['files']}[SRC]
    G = json.load(open(ADOPT_GATES))
    S['gates_plan'] = G['plan']
    S['gates'] = {k: v['ok'] for k, v in G['gates'].items()}
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l.startswith(OVL_FILE + '\t')]
    S['provenance_ok'] = (len(prov) == 1 and len(prov[0]) == 7 and prov[0][1] == 'nextmach+derived' and sha(MAIN) in prov[0][2]
                          and ('file SHA-256 ' + sha(OVL_FILE)) in prov[0][5])
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    v = N.apply_changes(MM.verdicts_now(), changes_865())
    zf = json.load(open(MM.ZEROFILL))
    cbi = VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, json.load(open(VB.NFSVN_REC))['summary'], N.KEY)
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi, res)
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['l1']['verdict']]})
    S['expected'] = (S['output_manifest_ok'] and S['stderr_equal_to_plan864_run'] and S['tools_equal_to_plan864_and_control_runs']
                     and S['file_identical_to_plan864_probe'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                     and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                     and S['stage_plan'] == 865 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE
                     and S['gates_plan'] == 865 and sorted(S['gates']) == sorted(SV.GATE_NAMES + ['sparc848', 'sparc850', 'sparc853', 'sparc855', 'sparc857', 'sparc859', 'sparc861', 'sparc863'])
                     and all(S['gates'].values()) and S['provenance_ok'] and S['modifications_rows'] == 1
                     and before == dict(OBJECT_MATCH=173, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=23, total=221)
                     and after == dict(OBJECT_MATCH=174, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=22, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=865, decision='D209', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)},
                   objects=dict(adopted=[p, sha(p)], plan864_probe=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM,
                                                       '09_validation/reconstruction/m5-sparc-vfsbio-adopt-20261114.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsvn-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsdir-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsinode-adopt-20261115.json', UFSALLOC_ADOPT, VB.NFSVN_REC, PROBE_REC)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_ufsvfsops.py', 'stage_sparc.py', 'm5_sparc_ufsalloc.py', 'm5_sparc_ufsinode.py',
                                                                  'm5_sparc_ufsdir.py', 'm5_sparc_ufsvn.py', 'm5_sparc_vfsbio.py', 'm5_sparc_nfsvn.py',
                                                                  'm5_sparc_minimon.py', 'm5_sparc_specvn.py', 'm5_sparc_dsort.py', 'm5_sparc_probe.py',
                                                                  'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py')},
                   limits='SPARC only (the x86 original has the byte swap; m68k uses its plan 450 overlay with unused[58]); byte agreement is not '
                          'proof of the original source spelling; CODE+BSS_INFERRED is a diagnostic classification; m68k and x86 not compiled, their '
                          'stages are shown unchanged by the gates',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: x for k, x in S.items() if k != 'gates'}, indent=1))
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
