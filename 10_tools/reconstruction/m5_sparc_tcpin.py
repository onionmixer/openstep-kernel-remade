#!/usr/bin/env python3
"""m5_sparc_tcpin.py -- plan 866 (M5-SPARC-49): SPARC probe of bsd/netinet/tcp_input.c with the TCP header fields converted
to host format by assignment: s01 = 07 lines 302-305 (NTOHL/NTOHS, no code with the SDK SPARC endian.h) under #else of an
#if sparc arm holding NeXTMach mk-108.1/netinet/tcp_input.c:281-284 (ti->ti_seq = ntohl(ti->ti_seq); ...), in the marker
form of the m68k plan 463 overlay.  The SPARC original has the 8 load/store words of those self-assignments at 0xf00350dc.
The probe (plan 866) leaves 07 unchanged; SPARC only.
Plan 867 (D210, D211): the s01 text is in 07_kernel/v183.34/sparc/src/bsd/netinet/tcp_input.c (markers plan 867 (SPARC)); run
m3p867-cc compiles it once from m3p867-stage.
  python3 10_tools/reconstruction/m5_sparc_tcpin.py adopt-cmd         (08_build/runs/tools/m3p867-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_tcpin.py adopt-compare RECORD.json

  python3 10_tools/reconstruction/m5_sparc_tcpin.py stage          (08_build/runs/tools/m5p866-stage)
  python3 10_tools/reconstruction/m5_sparc_tcpin.py cmd            (08_build/runs/tools/m5p866-sparc-1.cmd)
  python3 10_tools/reconstruction/m5_sparc_tcpin.py compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P

BASE = '08_build/runs/tools/m3p865-stage'
STAGE = '08_build/runs/tools/m5p866-stage'
SRC = 'src/bsd/netinet/tcp_input.c'
MAIN = '07_kernel/' + SRC
OUT0 = 'V815__L2_306__tcp_input.o'
CTRL = '08_build/runs/m3p832-cc/out/V832__L2_306__tcp_input.o'
CTRL_SHA_FULL = 'ebede23c7c1040336b84dbf6a1db25993ce5063d62fefbac38636aefd3b90046'
CTRL_TOOLS = '08_build/runs/m3p832-cc/tools.actual'
CTRL_ERR = '08_build/runs/m3p815-cc/out/_log/130.err'
CTRL_ERR_LEN = 470
RID, OUT = 'm5p866-sparc-1', 'P866__L2_306__tcp_input.o'
TAG = 'plan 866 (SPARC)'
IF = '#if\tsparc\t/* plan 866 (SPARC) begin: host-format conversion as assignments (as NeXTMach mk-108.1/netinet/tcp_input.c:281-284) */'
ELSE = '#else\t/* plan 866 (SPARC) end */'
ENDIF = '#endif\t/* plan 866 (SPARC) */'
ARM = ['\tti->ti_seq = ntohl(ti->ti_seq);', '\tti->ti_ack = ntohl(ti->ti_ack);', '\tti->ti_win = ntohs(ti->ti_win);', '\tti->ti_urp = ntohs(ti->ti_urp);']
FIRST, LAST = 302, 305                                               # 07 lines (1-based, inclusive) put under #else
ANCH = {301: '\t */', 302: '\tNTOHL(ti->ti_seq);', 303: '\tNTOHL(ti->ti_ack);', 304: '\tNTOHS(ti->ti_win);', 305: '\tNTOHS(ti->ti_urp);'}
MAIN_LINES, NEW_LINES = 1509, 1516
TEXT0, TEXT_LEN, DATA0, DATA_LEN = 0xf0034c78, 7432, 0xf010c8a8, 26
ORIG_FUNCS = [('_tcp_reass', 676), ('_tcp_input', 5796), ('_tcp_dooptions', 168), ('_tcp_pulloutofband', 156), ('_tcp_xmit_timer', 260),
              ('_tcp_mss', 376)]


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_tcpin.py) ----
def edit(text):
    """07 lines 302-305 under #else of the #if sparc arm (ARM); every anchor is checked; the tag only on the three markers."""
    L = text.split('\n')
    assert len(L) == MAIN_LINES + 1 and L[-1] == '', 'lines'
    assert all(L[k - 1] == v for k, v in ANCH.items()), 'anchors'
    assert sum('NTOH' in l for l in L) == 5 and 'plan 866' not in text and 'sparc' not in text
    N = L[:FIRST - 1] + [IF] + ARM + [ELSE] + L[FIRST - 1:LAST] + [ENDIF] + L[LAST:]
    assert len(N) == NEW_LINES + 1 and [l for l in N if 'plan 866' in l] == [IF, ELSE, ENDIF]
    return '\n'.join(N)


def unedit(text):
    """inverse of edit: drop the #if line through the #else line and the #endif line (exactly one of each, in this order)."""
    N = text.split('\n')
    assert [l for l in N if 'plan 866' in l] == [IF, ELSE, ENDIF]
    i, e, j = N.index(IF), N.index(ELSE), N.index(ENDIF)
    assert i < e < j and N[i + 1:e] == ARM
    return '\n'.join(N[:i] + N[e + 1:j] + N[j + 1:])


def symbol_gate(ctrl, new):
    """ctrl, new: [(name, kind, section or None, ext, value relative to its section or the COMMON size)].  Text names and
    binding, external data names and offsets, COMMON names and sizes, undefined names and binding all as in the control;
    no local data; sections only __text/__data; no duplicate names (plan 866.5: undefined binding is compared too)."""
    def pick(s):
        return dict(text=sorted((n, e) for n, k, ss, e, v in s if k == 'SECT' and ss == '__text'),
                    data_ext=sorted((n, v) for n, k, ss, e, v in s if k == 'SECT' and ss == '__data' and e),
                    data_local=sorted((n, v) for n, k, ss, e, v in s if k == 'SECT' and ss == '__data' and not e),
                    common=sorted((n, e, v) for n, k, ss, e, v in s if k == 'COMMON'),
                    undefined=sorted((n, e) for n, k, ss, e, v in s if k == 'UNDF'),
                    other=sorted({(k, ss) for n, k, ss, e, v in s if k not in ('SECT', 'COMMON', 'UNDF') or (k == 'SECT' and ss not in ('__text', '__data'))}))
    R, C = pick(new), pick(ctrl)
    names = [n for n, *_ in new]
    R['ok'] = (all(R[k] == C[k] for k in ('text', 'data_ext', 'common', 'undefined')) and not R['data_local'] and not C['data_local']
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
    json.dump(dict(plan=866, base=BASE, stage=STAGE, changed={SRC: [bw[SRC], vw[SRC]]}), open(STAGE + '.manifest.json', 'w'), indent=1)
    print('stage', STAGE)


def cmd_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + OUT
    p = os.path.join('08_build/runs/tools', RID + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 866: the tcp_input.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), OUT))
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
    err = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read()
    S['stderr_bytes'] = len(err)
    S['stderr_equal_to_control'] = err == open(CTRL_ERR, 'rb').read() and len(err) == CTRL_ERR_LEN
    ob, cb = macho_obj.parse(d), macho_obj.parse(open(CTRL, 'rb').read())
    S['sections'] = [[s['segname'], s['sectname'], s['size']] for s in ob['sections']]
    S['symbols'] = symbol_gate(obj_symbols(cb), obj_symbols(ob))
    _, _, fs = P.functions(p)
    S['function_sizes'] = [[n[0], h - l] for n, l, h in fs]
    pl = O.mod.placements_from_image(O.img, p)
    c = O.mod.compare(O.img, p, pl, None, set(pl))
    S['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    S['placements'] = {k: (hex(v) if v is not None else None) for k, v in c['placements'].items()}
    S['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], verdict=f['verdict'], bytes=f['byte_differences'],
                           refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified'])) for f in c['functions']]
    S['gates_ok'] = (S['control_sha_ok'] and S['image_sha_ok'] and S['output_manifest_ok'] and S['tools_equal_to_control_run'] and S['stderr_equal_to_control']
                     and S['symbols']['ok'] and len(S['symbols']['text']) == 6 and len(S['symbols']['data_ext']) == 2
                     and len(S['symbols']['common']) == 25 and len(S['symbols']['undefined']) == 38)
    S['supported'] = (S['gates_ok'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                      and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                      and S['sections'] == [['__TEXT', '__text', TEXT_LEN], ['__DATA', '__data', DATA_LEN]]
                      and S['function_sizes'] == [list(x) for x in ORIG_FUNCS])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=866, run=RID, stage=dict(path=STAGE, manifest_sha256=sha(STAGE + '.manifest.json')),
                   edit=dict(first=FIRST, last=LAST, guard=[IF, ELSE, ENDIF], arm=ARM),
                   objects=dict(probe=[p, sha(p)], control=[CTRL, sha(CTRL)]), control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_tcpin.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py',
                                                                  'macho_obj.py')},
                   limits='SPARC only (m68k uses its plan 463 overlay, x86 its own original); the control is not recompiled (plan 866.1: same 56 '
                          'dependencies, same tools); STABS not judged; the source spelling is inferred (the same code could come from a header '
                          'defining NTOHL/NTOHS as assignments, not tested); byte agreement is not proof of the original source; no runtime or '
                          'whole-kernel claim',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps({k: v for k, v in S.items() if k != 'functions'}, indent=1))


ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p867-cc', '08_build/runs/tools/m3p867-stage', 'V867__L2_306__tcp_input.o'
ADOPT_GATES = '08_build/artifacts/m3p867/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
KEY = OUT0
PROBE_REC = '09_validation/reconstruction/m5-sparc-tcpin-20261115.json'
UFSVFSOPS_ADOPT = '09_validation/reconstruction/m5-sparc-ufsvfsops-adopt-20261115.json'


def changes_867():
    """the recorded OBJECT_MATCH changes after plan 841, in order: plans 848, 850, 855, 857, 859, 861, 863 (D208) and 865."""
    import m5_sparc_ufsvfsops as UV
    return UV.changes_865() + [json.load(open(UFSVFSOPS_ADOPT))['summary']['object_match']['changed']]


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/' + OUT0
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 867 (D210): the tcp_input.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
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
    err = open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read()
    S['stderr_equal_to_plan866_run'] = err == open(os.path.join(pdir, 'out', '_log', '00.err'), 'rb').read() and len(err) == CTRL_ERR_LEN
    S['tools_equal_to_plan866_and_control_runs'] = (open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(pdir, 'tools.actual')).read()
                                                    == open(CTRL_TOOLS).read())
    S['file_identical_to_plan866_probe'] = sha(p) == sha(probe)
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
    S['provenance_ok'] = (len(prov) == 1 and len(prov[0]) == 7 and prov[0][1] == 'net2+nextmach' and sha(MAIN) in prov[0][2] and 'D211' in prov[0][2]
                          and ('file SHA-256 ' + sha(OVL_FILE)) in prov[0][5])
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    v = N.apply_changes(MM.verdicts_now(), changes_867())
    zf = json.load(open(MM.ZEROFILL))
    cbi = VB.cbi_now(zf['summary']['code_bss_inferred'], MM.KEY, json.load(open(VB.NFSVN_REC))['summary'], N.KEY)
    res = set(json.load(open(MM.L1RESOLVE))['summary']['l1_resolved_match'])
    before = MM.tally(v, cbi, res)
    assert v[KEY] == 'NOT_MATCH' and KEY not in cbi and KEY not in res
    v2 = dict(v)
    v2[KEY] = S['l1']['verdict']
    after = MM.tally(v2, cbi, res)
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['l1']['verdict']]})
    S['expected'] = (S['output_manifest_ok'] and S['stderr_equal_to_plan866_run'] and S['tools_equal_to_plan866_and_control_runs']
                     and S['file_identical_to_plan866_probe'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                     and S['placements'] == {'__TEXT,__text': hex(TEXT0), '__DATA,__data': hex(DATA0)}
                     and S['stage_plan'] == 867 and S['stage_precheck_ok'] and S['stage_origin'] == OVL_FILE
                     and S['gates_plan'] == 867 and sorted(S['gates']) == sorted(SV.GATE_NAMES + ['sparc848', 'sparc850', 'sparc853', 'sparc855', 'sparc857', 'sparc859',
                                                                                                'sparc861', 'sparc863', 'sparc865'])
                     and all(S['gates'].values()) and S['provenance_ok'] and S['modifications_rows'] == 1
                     and before == dict(OBJECT_MATCH=174, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=22, total=221)
                     and after == dict(OBJECT_MATCH=175, CODE_BSS_INFERRED=23, L1_RESOLVED_MATCH=2, remaining=21, total=221))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=867, decision=['D210', 'D211'], run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)},
                   objects=dict(adopted=[p, sha(p)], plan866_probe=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, inputs={x: sha(x) for x in (MM.ADOPT815, MM.DSORT_ADOPT, MM.ZEROFILL, MM.L1RESOLVE, N.SPECVN, N.XDRMEM,
                                                       '09_validation/reconstruction/m5-sparc-vfsbio-adopt-20261114.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsvn-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsdir-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsinode-adopt-20261115.json',
                                                       '09_validation/reconstruction/m5-sparc-ufsalloc-adopt-20261115.json', UFSVFSOPS_ADOPT, VB.NFSVN_REC, PROBE_REC)},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_tcpin.py', 'stage_sparc.py', 'm5_sparc_ufsvfsops.py', 'm5_sparc_ufsalloc.py',
                                                                  'm5_sparc_ufsinode.py', 'm5_sparc_ufsdir.py', 'm5_sparc_ufsvn.py', 'm5_sparc_vfsbio.py',
                                                                  'm5_sparc_nfsvn.py', 'm5_sparc_minimon.py', 'm5_sparc_specvn.py', 'm5_sparc_dsort.py',
                                                                  'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py')},
                   limits='SPARC only (m68k uses its plan 463 overlay, x86 its own original); byte agreement is not proof of the original source '
                          'spelling (assignment-form NTOHL/NTOHS headers not tested); the NeXTMach Berkeley notice text is not in the file (D211, open '
                          'item); CODE+BSS_INFERRED is a diagnostic classification; m68k and x86 not compiled, their stages are shown unchanged by the gates',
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
