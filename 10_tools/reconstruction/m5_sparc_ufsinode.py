#!/usr/bin/env python3
"""m5_sparc_ufsinode.py -- plan 860 (M5-SPARC-43): SPARC probe of bsd/ufs/ufs_inode.c without the i386 inode byte swap of
plan 215: i01 = the plan 449 m68k form for sparc (lines 471 and 646 each between #if sparc + the NeXTMach structure
assignment + #else ... #endif); i02 = i01 and the NeXTMach uid/gid assignments for lines 653-654 (no NXSwapHostLongToBig).
The SPARC original image has no _byte_swap_inode_in/out and calls _memcpy at those places.  The probe (plan 860) leaves 07
unchanged; SPARC only.
Plan 861 (D207): the i02 text is in 07_kernel/v183.34/sparc/src/bsd/ufs/ufs_inode.c (markers plan 861 (SPARC)); run m3p861-cc
compiles it once from m3p861-stage.
  python3 10_tools/reconstruction/m5_sparc_ufsinode.py adopt-cmd         (08_build/runs/tools/m3p861-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_ufsinode.py adopt-compare RECORD.json

  python3 10_tools/reconstruction/m5_sparc_ufsinode.py stage          (08_build/runs/tools/m5p860-iNN)
  python3 10_tools/reconstruction/m5_sparc_ufsinode.py cmd            (08_build/runs/tools/m5p860-sparc-iNN.cmd)
  python3 10_tools/reconstruction/m5_sparc_ufsinode.py compare RECORD.json
"""
import sys, os, re, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P

BASE = '08_build/runs/tools/m3p859-stage'
SRC = 'src/bsd/ufs/ufs_inode.c'
MAIN = '07_kernel/' + SRC
OUT0 = 'V815__L2_156__ufs_inode.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_156__ufs_inode.o'
CTRL_SHA_FULL = '02cf1cfb1be705f1e8501e40f72c552319027462451564a870e311892b743ca6'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p815-cc/out/_log/314.err'
M = '\t/* plan 860 (SPARC) */'
IF = '#if\tsparc\t/* plan 860 (SPARC): NeXTMach ufs_inode.c structure assignment (original _memcpy, 0x80) */'
ELSE = '#else' + M
ENDIF = '#endif' + M
L471 = '\tbyte_swap_inode_in(dp, ip);\t/* plan 215 (original 0x140b29) */'
L646 = '\t\tbyte_swap_inode_out(ip, dp);\t/* plan 215 (original 0x140fc7) */'
L653 = '\t\t\t dp->di_uid = NXSwapHostLongToBig(ip->i_ruid);'
L654 = '\t\t\t dp->di_gid = NXSwapHostLongToBig(ip->i_rgid);'
IF_UID = '#if\tsparc\t/* plan 860 (SPARC): NeXTMach ufs_inode.c uid/gid assignment (original lduh) */'
VARIANTS = collections.OrderedDict([('i01', 'the plan 449 m68k form for sparc (structure assignments)'),
                                    ('i02', 'i01 and the NeXTMach uid/gid assignments')])
TEXT0, TEXT_LEN, DATA0, DATA_LEN = 0xf004dac4, 6012, 0xf010ebb8, 288
GONE_UNDEF = ['_byte_swap_inode_in', '_byte_swap_inode_out']


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_ufsinode.py) ----
def edit(text, vid):
    """the edits on the 07 file text, in 07 line numbers (1-based), the later places first; every anchor is checked."""
    L = text.split('\n')
    assert (L[470], L[645], L[652], L[653]) == (L471, L646, L653, L654), 'anchors'
    assert L[469] == '\tdp += itoo(fs, ino);' and L[644] == '\t\tip->i_flag &= ~IFREE;' and L[651].strip().startswith('/* plan 215')
    assert sum('byte_swap_inode' in l for l in L) == 2 and sum('NXSwapHostLongToBig' in l for l in L) == 2
    assert vid in VARIANTS, vid
    if vid == 'i02':
        L = L[:652] + [IF_UID, '\t\t\t dp->di_uid = ip->i_ruid;' + M, '\t\t\t dp->di_gid = ip->i_rgid;' + M, ELSE] + L[652:654] + [ENDIF] + L[654:]
    L = L[:645] + [IF, '\t\tdp->di_ic = ip->i_ic;' + M, ELSE, L[645], ENDIF] + L[646:]
    L = L[:470] + [IF, '\tip->i_ic = dp->di_ic;' + M, ELSE, L[470], ENDIF] + L[471:]
    return '\n'.join(L)


def line_map(vid):
    """staged line (1-based) -> 07 line, or None for an inserted line, as a function."""
    ins = [471, 472, 473, 475, 650, 651, 652, 654] + ([661, 662, 663, 664, 667] if vid == 'i02' else [])
    def f(n):
        if n in ins:
            return None
        return n - sum(1 for i in ins if i < n)
    return f


def map_stderr(text, vid):
    """the staged-file line numbers of 'ufs_inode.c:N:' mapped to 07-file lines; an inserted line raises."""
    f = line_map(vid)

    def g(m):
        o = f(int(m.group(2)))
        assert o is not None, m.group(0)
        return '%s%d:' % (m.group(1), o)
    return re.sub(r'(ufs_inode\.c:)(\d+):', g, text)


def symbol_gate(ctrl, new):
    """ctrl, new: [(name, kind, section or None, ext, value relative to its section or the COMMON size)].  Text definitions
    by name and binding (offsets may move), data definitions by name, binding and offset, COMMON by name and size, undefined
    = the control's less GONE_UNDEF; no other kinds or sections; no duplicate names."""
    def pick(s, kind, sec=None, with_value=True):
        return sorted((n, e, v) if with_value else (n, e) for n, k, ss, e, v in s if k == kind and (sec is None or ss == sec))
    R = dict(text=pick(new, 'SECT', '__text', False), data=pick(new, 'SECT', '__data'), common=pick(new, 'COMMON'),
             undefined=sorted(n for n, k, _, _, _ in new if k == 'UNDF'),
             other=sorted({(k, ss) for n, k, ss, e, v in new if k not in ('SECT', 'COMMON', 'UNDF') or (k == 'SECT' and ss not in ('__text', '__data'))}))
    names = [n for n, *_ in new]
    cu = sorted(n for n, k, _, _, _ in ctrl if k == 'UNDF')
    R['ok'] = (R['text'] == pick(ctrl, 'SECT', '__text', False) and R['data'] == pick(ctrl, 'SECT', '__data')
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


# ---- file parts ----
def stage_dir(vid):
    return '08_build/runs/tools/m5p860-%s' % vid


def rid(vid):
    return 'm5p860-sparc-%s' % vid


def outname(vid):
    return 'P860_%s__%s' % (vid, OUT0)


def cmd_stage():
    bw = P.walk(BASE)
    assert bw[SRC] == sha(MAIN)
    man = {}
    for vid in VARIANTS:
        st = stage_dir(vid)
        assert not os.path.exists(st), st
        shutil.copytree(BASE, st, symlinks=False)
        p = os.path.join(st, SRC)
        n = edit(open(p, encoding='latin1').read(), vid)
        with open(p, 'w', encoding='latin1', newline='') as f:
            f.write(n)
        vw = P.walk(st)
        assert set(vw) == set(bw) and sorted(k for k in vw if vw[k] != bw[k]) == [SRC]
        man[vid] = dict(stage=st, changed={SRC: [bw[SRC], vw[SRC]]})
    json.dump(dict(plan=860, base=BASE, variants=man), open('08_build/runs/tools/m5p860-stage.manifest.json', 'w'), indent=1)
    print(json.dumps(man, indent=1))


def cmd_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    for vid, name in VARIANTS.items():
        u = list(t)
        assert u[u.index('-o') + 1] == 'stage/' + OUT0
        u[u.index('-o') + 1] = 'stage/' + outname(vid)
        p = os.path.join('08_build/runs/tools', rid(vid) + '.cmd')
        assert not os.path.exists(p), p
        with open(p, 'w') as f:
            f.write('# plan 860: SPARC %s (%s); the ufs_inode.c line of %s with only -o changed\n%s\nEXPECT %s\n'
                    % (vid, name, P.CMDS['sparc'], ' '.join(u), outname(vid)))
        print(p)


def manifest_entry(rdir, rel):
    for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
        f = l.split()
        if len(f) == 3 and f[2] == rel:
            return f[0], int(f[1])
    return None


def run_ok(vid):
    rdir = os.path.join('08_build/runs', rid(vid))
    for f in ('DONE', 'output.manifest', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
        assert os.path.exists(os.path.join(rdir, f)), (vid, f)
    assert not os.path.exists(os.path.join(rdir, 'FAILED'))
    assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
    assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == stage_dir(vid)
    assert open(os.path.join(rdir, 'out', '_log', 'status')).read().split() == ['00', '0'], vid
    return rdir


def uid_loads(d, ob, lo, hi):
    """the halfword loads [reg + 0xe4] / [reg + 0xe6] in [lo, hi) of the object __text: (offset, word, op)."""
    import struct
    ts = [s for s in ob['sections'] if s['sectname'] == '__text'][0]
    out = []
    for k in range(lo, hi, 4):
        w = struct.unpack('>I', d[ts['offset'] + k:ts['offset'] + k + 4])[0]
        if w >> 30 == 3 and (w & 0x2000) and (w & 0x1fff) in (0xe4, 0xe6):
            out.append([hex(k - lo), hex(w), {0x02: 'lduh', 0x0a: 'ldsh'}.get((w >> 19) & 0x3f, 'other')])
    return out


def cmd_compare(out):
    import macho_obj
    O = P.OrigImg('sparc')
    cb = macho_obj.parse(open(CTRL, 'rb').read())
    ctrl_ok = sha(CTRL) == CTRL_SHA_FULL and sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    res = collections.OrderedDict()
    for vid, name in VARIANTS.items():
        rdir = run_ok(vid)
        p = os.path.join(rdir, 'out', outname(vid))
        d = open(p, 'rb').read()
        ob = macho_obj.parse(d)
        r = collections.OrderedDict(variant=name, object=p, sha256=sha(p))
        r['output_manifest_ok'] = manifest_entry(rdir, 'stage/' + outname(vid)) == (sha(p), os.path.getsize(p))
        r['stderr'] = open(os.path.join(rdir, 'out', '_log', '00.err')).read()
        try:
            r['stderr_maps_to_control'] = map_stderr(r['stderr'], vid) == open(CTRL_ERR).read() and r['stderr'] != ''
        except AssertionError:
            r['stderr_maps_to_control'] = False
        r['tools_equal_to_control'] = open(os.path.join(rdir, 'tools.actual')).read() == open(CTRL_TOOLS).read()
        r['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
        r['symbols'] = symbol_gate(obj_symbols(cb), obj_symbols(ob))
        pl = O.mod.placements_from_image(O.img, p)
        c = O.mod.compare(O.img, p, pl, None, set(pl))
        r['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
        r['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
        r['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                               refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
        _, _, fs = P.functions(p)
        iu = [(l, h) for n, l, h in fs if n[0] == '_iupdat'][0]
        r['iupdat_uid_loads'] = uid_loads(d, ob, *iu)
        r['gates_ok'] = (ctrl_ok and r['output_manifest_ok'] and r['stderr_maps_to_control'] and r['tools_equal_to_control'] and r['symbols']['ok']
                         and len(r['symbols']['text']) == 15 and len(r['symbols']['data']) == 3 and len(r['symbols']['common']) == 17
                         and len(r['symbols']['undefined']) == 32)
        r['supported'] = (r['gates_ok'] and r['l1']['verdict'] == 'OBJECT_MATCH' and not r['l1']['reasons']
                          and r['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                          and r['sections'] == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN]])
        res[vid] = r
    S = collections.OrderedDict((vid, dict(supported=r['supported'], gates_ok=r['gates_ok'], l1=r['l1'], placements=r['placements'], sections=r['sections'],
                                           undefined=len(r['symbols']['undefined']), iupdat_uid_loads=r['iupdat_uid_loads'],
                                           not_clean=[f for f in r['functions'] if f['bytes'] or f['refs_differ'] or f['verdict'] not in ('MATCH',)]))
                                for vid, r in res.items())
    S['chosen'] = next((v for v in VARIANTS if S[v]['supported']), None)
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=860, base=BASE, stage_manifest_sha256=sha('08_build/runs/tools/m5p860-stage.manifest.json'), control=[CTRL, sha(CTRL)],
                   control_sha_ok=sha(CTRL) == CTRL_SHA_FULL, control_stderr=[CTRL_ERR, sha(CTRL_ERR)], runs={v: rid(v) for v in VARIANTS},
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc'], sha_ok=sha(P.IMG['sparc']) == P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_ufsinode.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'macho_obj.py')},
                   limits='SPARC only (the x86 original has the byte swap; m68k uses its plan 449 overlay); the control is not recompiled '
                          '(plan 860.1: same 75 dependencies in m3p832-stage and m3p859-stage); STABS not judged; byte agreement is not proof '
                          'of the original source; a supported probe does not change the adoption or the tally',
                   summary=S, variants=res), open(out, 'w'), indent=1)
    print(json.dumps(S, indent=1))



ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p861-cc', '08_build/runs/tools/m3p861-stage', 'V861__L2_156__ufs_inode.o'
ADOPT_GATES = '08_build/artifacts/m3p861/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
KEY = OUT0
PROBE_REC = '09_validation/reconstruction/m5-sparc-ufsinode-20261115.json'
UFSDIR_ADOPT = '09_validation/reconstruction/m5-sparc-ufsdir-adopt-20261115.json'


def changes_861():
    """the recorded OBJECT_MATCH changes after plan 841, in order: plans 848, 850, 855, 857 and 859."""
    import m5_sparc_ufsdir as UD
    return UD.changes_859() + [json.load(open(UFSDIR_ADOPT))['summary']['object_match']['changed']]


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 861 (D207): the ufs_inode.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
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
    pdir = os.path.join('08_build/runs', rid('i02'))
    probe = os.path.join(pdir, 'out', outname('i02'))
    S = collections.OrderedDict()
    S['output_manifest_ok'] = manifest_entry(rdir, 'stage/' + ADOPT_OUT) == (sha(p), os.path.getsize(p))
    e = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read()
    S['stderr_equal_to_plan860_i02'] = e == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() and e != b''
    S['tools_equal_to_plan860_i02_and_control_runs'] = (open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(pdir, 'tools.actual')).read()
                                                        == open(CTRL_TOOLS).read())
    S['file_identical_to_plan860_i02'] = sha(p) == sha(probe)
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'],
                   not_match_functions=[[f['names'], f['verdict']] for f in c['functions'] if f['verdict'] != 'MATCH'])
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
    v = N.apply_changes(MM.verdicts_now(), changes_861())
    zf = json.load(open(MM.ZEROFILL))
    cbi = VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, json.load(open(VB.NFSVN_REC))['summary'], N.KEY)
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi, res)
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['l1']['verdict']]})
    S['expected'] = (S['output_manifest_ok'] and S['stderr_equal_to_plan860_i02'] and S['tools_equal_to_plan860_i02_and_control_runs']
                     and S['file_identical_to_plan860_i02'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                     and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                     and S['stage_plan'] == 861 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE
                     and S['gates_plan'] == 861 and sorted(S['gates']) == sorted(SV.GATE_NAMES + ['sparc848', 'sparc850', 'sparc853', 'sparc855', 'sparc857', 'sparc859'])
                     and all(S['gates'].values()) and S['provenance_ok'] and S['modifications_rows'] == 1
                     and before == dict(OBJECT_MATCH=171, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=25, total=221)
                     and after == dict(OBJECT_MATCH=172, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=24, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=861, decision='D207', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)},
                   objects=dict(adopted=[p, sha(p)], plan860_i02=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM,
                                                       '09_validation/reconstruction/m5-sparc-vfsbio-adopt-20261114.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsvn-adopt-20261115.json', UFSDIR_ADOPT, VB.NFSVN_REC, PROBE_REC)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_ufsinode.py', 'stage_sparc.py', 'm5_sparc_ufsdir.py', 'm5_sparc_ufsvn.py',
                                                                  'm5_sparc_vfsbio.py', 'm5_sparc_nfsvn.py', 'm5_sparc_minimon.py', 'm5_sparc_specvn.py',
                                                                  'm5_sparc_dsort.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py')},
                   limits='SPARC only (the x86 original has the byte swap; m68k uses its plan 449 overlay); byte agreement is not proof of the '
                          'original source spelling; CODE+BSS_INFERRED is a diagnostic classification; ufs_alloc and ufs_vfsops still reference '
                          'ufs_byte_order.c functions (link obligations); m68k and x86 not compiled, their stages are shown unchanged by the gates',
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
