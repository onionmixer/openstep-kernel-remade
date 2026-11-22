#!/usr/bin/env python3
"""m5_sparc_dsort.py -- plan 840 (M5-SPARC-23): SPARC probe of bsd/ufs/ufs_dsort.c without the classic disksort
(lines 55-134 of the 07 file under #ifndef sparc, as plan 457 does for m68k with #ifndef m68k).  07 unchanged.

  python3 10_tools/reconstruction/m5_sparc_dsort.py stage          (08_build/runs/tools/m5p840-stage)
  python3 10_tools/reconstruction/m5_sparc_dsort.py cmd            (08_build/runs/tools/m5p840-sparc-1.cmd)
  python3 10_tools/reconstruction/m5_sparc_dsort.py compare RECORD.json
Plan 841 (D198): the text is in 07_kernel/v183.34/sparc/src/bsd/ufs/ufs_dsort.c (markers plan 841 (SPARC)); run m3p841-cc
compiles it once from m3p841-stage.
  python3 10_tools/reconstruction/m5_sparc_dsort.py adopt-cmd         (08_build/runs/tools/m3p841-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_dsort.py adopt-compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_probe2 as Q

BASE = '08_build/runs/tools/m3p839-stage'
STAGE = '08_build/runs/tools/m5p840-stage'
SRC = 'src/bsd/ufs/ufs_dsort.c'
MAIN = '07_kernel/' + SRC
CTRL = '08_build/runs/m3p815-cc/out/V815__L2_149__ufs_dsort.o'
CTRL_SHA = '9a453f7f4b7eaa6c1c577d659da7e1d246c4efccbd3985a185b6890fde131e82'
CTRL832 = '08_build/runs/m3p832-cc/out/V832__L2_149__ufs_dsort.o'
CTRL_TOOLS = '08_build/runs/m3p815-cc/tools.actual'
RID, OUT = 'm5p840-sparc-1', 'P840__L2_149__ufs_dsort.o'
OPEN = '#ifndef\tsparc\t/* plan 840 (SPARC): no classic disksort in the SPARC original */'
CLOSE = '#endif\t/* plan 840 (SPARC) */'
L55 = '#if\t1\t/* plan 206: the classic disksort is in the original (0x13f90c) */'
L56, L134, L136 = 'disksort(dp, bp)', '#endif\tNeXT', '#if\tNeXT'
CUT = 256                      # object range of _disksort in the control
PLACE = 0xf004d11c
UNDEF = ['_active_threads', '_bzero', '_kalloc', '_kfree', '_simple_lock_try', '_splbio', '_splx']


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def edit(text):
    """OPEN before line 55 and CLOSE after line 134 (1-based lines of the 07 file); checked."""
    L = text.split('\n')
    assert (L[54], L[55], L[133], L[135]) == (L55, L56, L134, L136) and L.count(L55) == 1 and L.count(L56) == 1, (L[54], L[133])
    return '\n'.join(L[:54] + [OPEN] + L[54:134] + [CLOSE] + L[134:])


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
    json.dump(dict(plan=840, base=BASE, stage=STAGE, changed={SRC: [bw[SRC], vw[SRC]]}), open(STAGE + '.manifest.json', 'w'), indent=1)
    print('stage', STAGE)


def cmd_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/V815__L2_149__ufs_dsort.o'
    u[u.index('-o') + 1] = 'stage/' + OUT
    p = os.path.join('08_build/runs/tools', RID + '.cmd')
    with open(p, 'w') as f:
        f.write('# plan 840: the ufs_dsort.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), OUT))
    print(p)


CTRL_ERR = '08_build/runs/m3p815-cc/out/_log/302.err'


def old_line(n):
    """line n of the staged file -> line of the 07 file (None for the two inserted lines)."""
    if n <= 54:
        return n
    if n in (55, 136):
        return None
    return n - 1 if n <= 135 else n - 2


def map_stderr(text):
    """the staged-file line numbers of 'ufs_dsort.c:N:' in compiler messages mapped to 07-file lines."""
    import re

    def f(m):
        o = old_line(int(m.group(2)))
        assert o is not None, m.group(0)
        return '%s%d:' % (m.group(1), o)
    return re.sub(r'(ufs_dsort\.c:)(\d+):', f, text)


def text_section(ob):
    return [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]


def rel_key(r, shift, names=None):
    """all fields of one relocation entry; the address of a non-PAIR entry is moved by shift (a PAIR's address
    holds the rest of the reference value, not a code location: sparc_reloc.py).  plan 840.5: an external
    entry's symbolnum is a symbol-table index, which moves when STABS entries go, so it is compared by name."""
    k = dict(r)
    if not (not r['scattered'] and r['type'] == 1):
        k['address'] = r['address'] - shift
    if names is not None and not r['scattered'] and r['extern']:
        k['symbolnum'] = names[r['symbolnum']]
    return sorted(k.items())


def ext_call_sites(t):
    """addresses of external WDISP30 entries (the call word's field depends on its own section offset)."""
    return set(r['address'] for r in t['relocs'] if not r['scattered'] and r['extern'] and r['type'] == 5)


def shifted_checks(c, n, cb, nb):
    """control object c / new object n (parsed), with file bytes cb / nb."""
    import macho_obj
    ct, nt = text_section(c), text_section(n)
    R = collections.OrderedDict()
    R['sections'] = [[s['segname'], s['sectname'], s['size']] for s in n['sections']]
    R['text_size'] = nt['size']
    import struct
    cw = cb[ct['offset'] + CUT:ct['offset'] + ct['size']]
    nw = nb[nt['offset']:nt['offset'] + nt['size']]
    R['text_bytes_equal'] = cw == nw       # plain equality; false when any external call is present (plan 840.5)
    sites = ext_call_sites(nt)
    R['ext_call_sites'] = len(sites)
    R['ext_call_sites_match_control'] = sites == set(a - CUT for a in ext_call_sites(ct))
    other, calls = [], []
    for a in range(0, min(len(cw), len(nw)), 4):
        w0, w1 = struct.unpack('>I', cw[a:a + 4])[0], struct.unpack('>I', nw[a:a + 4])[0]
        if a in sites:
            calls.append(w1 >> 30 == 1 and w0 >> 30 == 1 and (w1 - w0) & 0x3fffffff == CUT // 4)
        elif w0 != w1:
            other.append(a)
    R['words_differing_outside_ext_calls'] = other
    R['ext_calls_moved_by_cut'] = len(calls) == len(sites) and all(calls)
    R['text_equal_modulo_ext_calls'] = len(cw) == len(nw) and not other and R['ext_calls_moved_by_cut'] and R['ext_call_sites_match_control']
    # relocations: drop the control entries inside [0, CUT) (with their PAIRs), shift the rest
    keep, i, rels = [], 0, ct['relocs']
    while i < len(rels):
        r = rels[i]
        grp = [r]
        if i + 1 < len(rels) and not rels[i + 1]['scattered'] and rels[i + 1]['type'] == 1:
            grp.append(rels[i + 1])
        assert not (not r['scattered'] and r['type'] == 1), 'PAIR without a primary entry'
        if r['address'] >= CUT:
            keep.extend(grp)
        i += len(grp)
    R['control_relocs'] = len(rels)
    R['control_relocs_dropped'] = len(rels) - len(keep)
    cn = {i: y['name'] for i, y in enumerate(c['symbols'])}
    nn = {i: y['name'] for i, y in enumerate(n['symbols'])}
    R['relocs_equal'] = [rel_key(r, CUT, cn) for r in keep] == [rel_key(r, 0, nn) for r in nt['relocs']]
    R['relocs_new'] = len(nt['relocs'])

    def syms(ob, kind):
        return [y for y in ob['symbols'] if not y['stab'] and y['kind'] == kind]

    ctx = {y['name']: y for y in syms(c, 'SECT')}
    ntx = {y['name']: y for y in syms(n, 'SECT')}
    R['text_symbols'] = sorted(ntx)
    R['text_symbols_ok'] = (sorted(ntx) == sorted(set(ctx) - {'_disksort'}) and '_disksort' in ctx and all(
        (ntx[k]['type'], ntx[k]['ext'], ntx[k]['sect'], ntx[k]['desc'], ntx[k]['value']) ==
        (ctx[k]['type'], ctx[k]['ext'], ctx[k]['sect'], ctx[k]['desc'], ctx[k]['value'] - CUT) for k in ntx))
    cc = sorted((y['name'], y['type'], y['ext'], y['sect'], y['desc'], y['value']) for y in syms(c, 'COMMON'))
    nc = sorted((y['name'], y['type'], y['ext'], y['sect'], y['desc'], y['value']) for y in syms(n, 'COMMON'))
    R['common'] = len(nc)
    R['common_equal'] = cc == nc
    R['undefined'] = sorted(y['name'] for y in syms(n, 'UNDF'))
    R['other_symbol_kinds'] = sorted(set(y['kind'] for y in n['symbols'] if not y['stab']) - {'SECT', 'COMMON', 'UNDF'})
    st = [y for y in n['symbols'] if y['stab']]
    R['stabs'] = dict(control=sum(1 for y in c['symbols'] if y['stab']), new=len(st),
                      disksort_F=sorted(y['name'] for y in st if y['name'].startswith('disksort:')))
    return R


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
    cb, nb = open(CTRL, 'rb').read(), open(p, 'rb').read()
    S = collections.OrderedDict()
    S['control_sha_ok'] = sha(CTRL) == CTRL_SHA and sha(CTRL832) == CTRL_SHA
    S['tools_equal_to_control_run'] = open(os.path.join(rdir, 'tools.actual')).read() == open(CTRL_TOOLS).read()
    S['stderr'] = open(os.path.join(rdir, 'out', '_log', '00.err')).read()
    # plan 840.5: the pre-set rule "stderr 0 B" was wrong (the control compile prints the same two warnings)
    S['stderr_control'] = open(CTRL_ERR).read()
    S['stderr_maps_to_control'] = S['stderr'] != '' and map_stderr(S['stderr']) == S['stderr_control']
    S['l1'] = Q.l1(O, p)
    pl = O.mod.placements_from_image(O.img, p)
    S['placement'] = {k: hex(v) for k, v in pl.items()}
    S.update(shifted_checks(macho_obj.parse(cb), macho_obj.parse(nb), cb, nb))
    S['functions'] = {n: v['status'] for n, v in P.func_report(O, p, None).items()}
    S['expected'] = (S['control_sha_ok'] and S['tools_equal_to_control_run'] and S['stderr_maps_to_control'] and S['l1']['verdict'] == 'OBJECT_MATCH'
                     and not S['l1']['reasons'] and S['placement'] == {'__TEXT,__text': hex(PLACE)}
                     and S['sections'] == [['__TEXT', '__text', 2728 - CUT]] and S['text_equal_modulo_ext_calls'] and S['ext_call_sites'] == 14
                     and S['control_relocs_dropped'] == 0 and S['relocs_equal'] and S['text_symbols_ok'] and len(S['text_symbols']) == 13
                     and S['common'] == 12 and S['common_equal'] and S['undefined'] == UNDEF and not S['other_symbol_kinds']
                     and S['stabs']['disksort_F'] == [])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=840, run=RID, stage=dict(path=STAGE, manifest_sha256=sha(STAGE + '.manifest.json')),
                   edit=dict(open_before_line=55, close_after_line=134, open=OPEN, close=CLOSE),
                   objects=dict(probe=[p, sha(p)], control=[CTRL, sha(CTRL)], control832=[CTRL832, sha(CTRL832)]),
                   control_stderr=[CTRL_ERR, sha(CTRL_ERR)],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_dsort.py', 'm5_sparc_probe.py', 'm5_sparc_probe2.py', 'l1_sparc.py', 'macho_obj.py')},
                   limits='SPARC only (x86 07 form has the function and is the x86 original; m68k uses its plan 457 overlay); '
                          'the control is not recompiled (plan 840.1: same 120 dependencies as m3p832-stage, V832 = V815 object); '
                          'STABS not judged; byte agreement is not proof of the original source',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(S, indent=1))


ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p841-cc', '08_build/runs/tools/m3p841-stage', 'V841__L2_149__ufs_dsort.o'
ADOPT_GATES = '08_build/artifacts/m3p841/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
ADOPT815 = '09_validation/reconstruction/m3-sparc-adopt-20261113.json'
KEY = 'V815__L2_149__ufs_dsort.o'
GATE_NAMES = ['g1', 'm68k', 'm68k822', 'm68k822_manifest', 'm68k824', 'm68k824_manifest', 'm68k830', 'm68k830_manifest', 'm68k832',
              'm68k832_manifest', 'm68k837', 'm68k837_manifest', 'sparc811', 'sparc815', 'sparc822', 'sparc824', 'sparc828', 'sparc830',
              'sparc832', 'sparc834', 'sparc837', 'sparc839', 'x86']


def changes():
    import m5_sparc_uname as U
    return U.CHANGES + ('09_validation/reconstruction/m5-sparc-uname-adopt-20261114.json',)


def cmd_adopt_cmd():
    _, t = P.compile_line(open(P.CMDS['sparc']).read().split('\n'), SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/V815__L2_149__ufs_dsort.o'
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    with open(p, 'w') as f:
        f.write('# plan 841 (D198): the ufs_dsort.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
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
    S['stderr_equal_to_plan840_run'] = (open(os.path.join(rdir, 'out', '_log', '00.err'), 'rb').read() ==
                                        open(os.path.join('08_build/runs', RID, 'out', '_log', '00.err'), 'rb').read())
    S['tools_equal_to_plan840_and_control_runs'] = (open(os.path.join(rdir, 'tools.actual')).read() ==
                                                    open(os.path.join('08_build/runs', RID, 'tools.actual')).read() == open(CTRL_TOOLS).read())
    S['file_identical_to_plan840_probe'] = sha(p) == sha(probe)
    S['l1'] = Q.l1(O, p)
    sm = json.load(open(ADOPT_STAGE + '.manifest.json'))
    S['stage_plan'] = sm['plan']
    S['stage_precheck'] = [x['check'] for x in sm['precheck'] if x['ok']]
    S['stage_precheck_ok'] = len(sm['precheck']) == 3 and all(x['ok'] for x in sm['precheck'])
    S['stage_origin'] = {e[0]: e[1] for e in sm['files']}[SRC]
    G = json.load(open(ADOPT_GATES))
    S['gates_plan'] = G['plan']
    S['gates'] = {k: v['ok'] for k, v in G['gates'].items()}
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l.startswith(OVL_FILE + '\t')]
    S['provenance_ok'] = len(prov) == 1 and len(prov[0]) == 7 and ('file SHA-256 ' + sha(OVL_FILE)) in prov[0][5] and sha(MAIN) in prov[0][2]
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    before, after = NB.recount(json.load(open(ADOPT815))['rows'], [json.load(open(c))['summary']['object_match']['changed'] for c in changes()],
                               KEY, S['l1']['verdict'])
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', S['l1']['verdict']]})
    S['expected'] = (S['stderr_equal_to_plan840_run'] and S['tools_equal_to_plan840_and_control_runs'] and S['file_identical_to_plan840_probe']
                     and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons'] and S['stage_plan'] == 841 and S['stage_precheck_ok']
                     and S['stage_origin'] == OVL_FILE and S['gates_plan'] == 841 and sorted(S['gates']) == GATE_NAMES and all(S['gates'].values())
                     and S['provenance_ok'] and S['modifications_rows'] == 1 and (before, after) == (165, 166))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=841, decision='D198', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={MAIN: sha(MAIN)},
                   objects=dict(adopted=[p, sha(p)], plan840_probe=[probe, sha(probe)]), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   gates=G, inputs={x: sha(x) for x in (ADOPT815,) + changes()},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_dsort.py', 'stage_sparc.py', 'm5_sparc_netbuf.py', 'm5_sparc_uname.py',
                                                                  'm5_sparc_probe.py', 'm5_sparc_probe2.py', 'l1_sparc.py')},
                   limits='SPARC only (the x86 original has the classic disksort; m68k uses its plan 457 overlay); byte agreement is not '
                          'proof of the original source; m68k and x86 not compiled, their stages are shown unchanged by the gates',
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
