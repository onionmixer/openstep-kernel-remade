#!/usr/bin/env python3
"""m5_sparc_netbuf.py -- plan 827 (M5-SPARC-10): SPARC probe of nb_free_wrapper calling m_freem (07 netbuf.c:99 calls
m_free; the SPARC original calls _m_freem, the m68k and x86 mk-183.34 originals call _m_free).  07 unchanged.

  python3 10_tools/reconstruction/m5_sparc_netbuf.py stage      (08_build/runs/tools/m5p827-stage)
  python3 10_tools/reconstruction/m5_sparc_netbuf.py cmd        (08_build/runs/tools/m5p827-sparc-{0,1}.cmd)
  python3 10_tools/reconstruction/m5_sparc_netbuf.py compare RECORD.json
Plan 828 (D190): the change is in 07_kernel/v183.34/sparc/src/bsd/net/netbuf.c (stage_sparc.py --plan 828 stage
08_build/runs/tools/m3p828-stage); run m3p828-cc compiles it once.
  python3 10_tools/reconstruction/m5_sparc_netbuf.py adopt-cmd          (08_build/runs/tools/m3p828-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_netbuf.py adopt-compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import m5_sparc_probe as P

BASE = '08_build/runs/tools/m3p824-stage'
STAGE = '08_build/runs/tools/m5p827-stage'
S815 = '08_build/runs/tools/m3p815-stage'
SRC = 'src/bsd/net/netbuf.c'
LINE, OLD, NEW = 99, '\tm_free(m);', '\tm_freem(m);'
CTRL = '08_build/runs/m3p815-cc/out/V815__L2_088__netbuf.o'
DEPS = '08_build/runs/m3p815-cc/out/_log/27.out'
RUNS = {'control': ('m5p827-sparc-0', BASE, 'P827C__L2_088__netbuf.o'), 'variant': ('m5p827-sparc-1', STAGE, 'P827__L2_088__netbuf.o')}


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_netbuf.py) ----
def edit(text):
    lines = text.split('\n')
    assert lines[LINE - 1] == OLD and sum(1 for l in lines if l == OLD) == 1, lines[LINE - 1]
    lines[LINE - 1] = NEW
    return '\n'.join(lines)


def deps_of(text):
    """stage paths of a -M rule (the run's src/ prefix removed)."""
    toks = text.replace('\\\n', ' ').split()
    assert toks[0].endswith(':'), toks[:1]
    return sorted(t[len('src/'):] for t in toks[1:] if t.startswith('src/'))


def reloc_names(ob, sect):
    """relocations of a section with external targets as names: (address, target, type, length, pcrel, extern, scattered, value)."""
    nm = {i: y['name'] for i, y in enumerate(ob['symbols'])}
    out = []
    for r in sect['relocs']:
        if r['scattered']:
            out.append((r['address'], None, r['type'], r['length'], r['pcrel'], False, True, r['value']))
        else:
            out.append((r['address'], nm[r['symbolnum']] if r['extern'] else r['symbolnum'], r['type'], r['length'], r['pcrel'],
                        r['extern'], False, None))
    return out


def diff_relocs(a, b):
    """positions where two relocation lists differ: [(index, a, b)]."""
    assert len(a) == len(b)
    return [(i, x, y) for i, (x, y) in enumerate(zip(a, b)) if x != y]


# ---- file parts ----
def cmd_stage():
    assert not os.path.exists(STAGE)
    shutil.copytree(BASE, STAGE, symlinks=False)
    p = os.path.join(STAGE, SRC)
    t = open(p, encoding='latin1').read()
    with open(p, 'w', encoding='latin1', newline='') as f:
        f.write(edit(t))
    diff = []
    for r, ds, fs in os.walk(BASE):
        for fn in fs:
            q = os.path.relpath(os.path.join(r, fn), BASE)
            if sha(os.path.join(BASE, q)) != sha(os.path.join(STAGE, q)):
                diff.append(q)
    assert diff == [SRC], diff
    deps = deps_of(open(DEPS).read()) + ['generated/meta_features.h']
    same = {q: sha(os.path.join(S815, q)) == sha(os.path.join(BASE, q)) for q in deps}
    assert all(same.values()), [q for q, v in same.items() if not v]
    json.dump(dict(plan=827, base=BASE, stage=STAGE, changed=diff, line=LINE, old=OLD, new=NEW,
                   deps=len(deps), deps_equal_815_824=all(same.values())), open(STAGE + '.manifest.json', 'w'), indent=1)
    print('stage', STAGE, 'changed', diff, 'deps equal', len(deps))


def cmd_cmd():
    lines = open(P.CMDS['sparc']).read().split('\n')
    _, t = P.compile_line(lines, SRC)
    for k, (rid, st, out) in RUNS.items():
        u = list(t)
        u[u.index('-o') + 1] = 'stage/' + out
        p = os.path.join('08_build/runs/tools', rid + '.cmd')
        with open(p, 'w') as f:
            f.write('# plan 827 %s: the netbuf.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (k, P.CMDS['sparc'], ' '.join(u), out))
        print(p)


ADOPT_RUN, ADOPT_STAGE, ADOPT_OUT = 'm3p828-cc', '08_build/runs/tools/m3p828-stage', 'V828__L2_088__netbuf.o'
ADOPT_GATES = '08_build/artifacts/m3p828/gates/gates.json'
OVL_FILE = '07_kernel/v183.34/sparc/' + SRC
ADOPT815 = '09_validation/reconstruction/m3-sparc-adopt-20261113.json'
COMMON_RECS = ('09_validation/reconstruction/m5-sparc-common-20261114.json', '09_validation/reconstruction/m5-sparc-common-824-20261114.json')
KEY = 'V815__L2_088__netbuf.o'


def recount(rows, changes, key, verdict):
    """(before, after): OBJECT_MATCH over the rows with the recorded changes applied, then key set to verdict."""
    by = {x['output']: x['verdict'] for x in rows}
    assert len(by) == len(rows)
    for ch in changes:
        for k, (b0, a0) in ch.items():
            assert k in by
            by[k] = a0
    before = sum(1 for v in by.values() if v == 'OBJECT_MATCH')
    assert key in by
    by[key] = verdict
    return before, sum(1 for v in by.values() if v == 'OBJECT_MATCH')


def cmd_adopt_cmd():
    lines = open(P.CMDS['sparc']).read().split('\n')
    _, t = P.compile_line(lines, SRC)
    u = list(t)
    assert u[u.index('-o') + 1] == 'stage/V815__L2_088__netbuf.o'
    u[u.index('-o') + 1] = 'stage/' + ADOPT_OUT
    p = os.path.join('08_build/runs/tools', ADOPT_RUN + '.cmd')
    with open(p, 'w') as f:
        f.write('# plan 828 (D190): the netbuf.c line of %s with only -o changed\n%s\nEXPECT %s\n' % (P.CMDS['sparc'], ' '.join(u), ADOPT_OUT))
    print(p)


def cmd_adopt_compare(out):
    import l1_sparc as L
    O = P.OrigImg('sparc')
    rdir = run_ok(ADOPT_RUN, ADOPT_STAGE)
    obj = os.path.join(rdir, 'out', ADOPT_OUT)
    var = os.path.join('08_build/runs', RUNS['variant'][0], 'out', RUNS['variant'][2])
    S = collections.OrderedDict()
    S['stderr_empty'] = open(os.path.join(rdir, 'out', '_log', '00.err')).read() == ''
    S['file_identical_to_plan827_variant'] = sha(obj) == sha(var)
    pl = L.placements_from_image(O.img, obj)
    c = L.compare(O.img, obj, pl, None, set(pl))
    S['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    sm = json.load(open(ADOPT_STAGE + '.manifest.json'))
    S['stage_precheck'] = all(x['ok'] for x in sm['precheck']) and sm['plan'] == 828
    S['stage_netbuf_origin'] = {e[0]: e[1] for e in sm['files']}[SRC]
    G = json.load(open(ADOPT_GATES))
    S['gates'] = {k: v['ok'] for k, v in G['gates'].items()}
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n') if l.startswith(OVL_FILE + '\t')]
    S['provenance_rows'] = len(prov)
    S['provenance_sha_matches'] = len(prov) == 1 and ('file SHA-256 ' + sha(OVL_FILE)) in prov[0][5]
    S['modifications_rows'] = sum(1 for l in open('07_kernel/MODIFICATIONS.md', encoding='utf-8') if ('`v183.34/sparc/' + SRC + '`') in l)
    before, after = recount(json.load(open(ADOPT815))['rows'], [json.load(open(r))['summary']['object_match']['changed'] for r in COMMON_RECS],
                            KEY, c['object_verdict'])
    S['object_match'] = dict(before=before, after=after, changed={KEY: ['NOT_MATCH', c['object_verdict']]})
    S['expected'] = (S['stderr_empty'] and S['file_identical_to_plan827_variant'] and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons']
                     and S['stage_precheck'] and S['stage_netbuf_origin'] == OVL_FILE and all(S['gates'].values()) and len(S['gates']) == 11
                     and S['provenance_sha_matches'] and S['modifications_rows'] == 1 and (before, after) == (159, 160))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=828, decision='D190', run=ADOPT_RUN, stage=dict(path=ADOPT_STAGE, manifest_sha256=sha(ADOPT_STAGE + '.manifest.json')),
                   overlay={OVL_FILE: sha(OVL_FILE)}, main_file={'07_kernel/' + SRC: sha('07_kernel/' + SRC)},
                   objects={'adopted': [obj, sha(obj)], 'plan827_variant': [var, sha(var)]},
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), gates=G,
                   inputs={x: sha(x) for x in (ADOPT815,) + COMMON_RECS},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_netbuf.py', 'stage_sparc.py', 'l1_sparc.py', 'macho_obj.py', 'm5_sparc_probe.py')},
                   limits='SPARC only (m68k and x86 mk-183.34 call _m_free); m68k and x86 not compiled, their stages are shown unchanged by the gates; '
                          'byte agreement is not proof of the original source',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(S, indent=1))
    assert S['expected']


def run_ok(rid, stage):
    rdir = os.path.join('08_build/runs', rid)
    for f in ('DONE', 'output.manifest', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
        assert os.path.exists(os.path.join(rdir, f)), (rid, f)
    assert not os.path.exists(os.path.join(rdir, 'FAILED'))
    assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
    assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == os.path.normpath(stage)
    st = [l.split() for l in open(os.path.join(rdir, 'out', '_log', 'status')).read().splitlines()]
    assert st == [['00', '0']], st
    return rdir


def cmd_compare(out):
    import l1_sparc as L
    O = P.OrigImg('sparc')
    ctl_dir, var_dir = run_ok(*RUNS['control'][:2]), run_ok(*RUNS['variant'][:2])
    ctl = os.path.join(ctl_dir, 'out', RUNS['control'][2])
    var = os.path.join(var_dir, 'out', RUNS['variant'][2])
    a, b = macho_obj.parse(open(CTRL, 'rb').read()), macho_obj.parse(open(var, 'rb').read())
    da, db = open(CTRL, 'rb').read(), open(var, 'rb').read()
    S = collections.OrderedDict()
    S['control_replay_file_identical'] = sha(ctl) == sha(CTRL)
    S['stderr_empty'] = {k: open(os.path.join(d_, 'out', '_log', '00.err')).read() == '' for k, d_ in (('control', ctl_dir), ('variant', var_dir))}
    secs = lambda o, d_: [(s['segname'], s['sectname'], s['addr'], s['size'], s['align'], s['flags'],
                           d_[s['offset']:s['offset'] + s['size']].hex() if s['offset'] else None) for s in o['sections']]
    S['sections_equal'] = secs(a, da) == secs(b, db)
    rd = []
    for sa, sb in zip(a['sections'], b['sections']):
        rd += [dict(section=sa['sectname'], index=i, control=list(x), variant=list(y)) for i, x, y in diff_relocs(reloc_names(a, sa), reloc_names(b, sb))]
    S['relocation_differences'] = rd
    key = lambda y: (y['name'], y['kind'], y.get('sect'), y.get('value'), y.get('type'), y.get('desc'))
    na = sorted(key(y) for y in a['symbols'] if not y['stab'])
    nb = sorted(key(y) for y in b['symbols'] if not y['stab'])
    S['symbols_only_control'] = [list(x) for x in na if x not in nb]
    S['symbols_only_variant'] = [list(x) for x in nb if x not in na]
    S['symbol_counts'] = dict(control=len(a['symbols']), variant=len(b['symbols']),
                              undefined=[sum(1 for y in o['symbols'] if not y['stab'] and y['kind'] == 'UNDF') for o in (a, b)])
    st = lambda o: [key(y) for y in o['symbols'] if y['stab']]
    S['stabs_equal'] = st(a) == st(b)
    pl = L.placements_from_image(O.img, var)
    c = L.compare(O.img, var, pl, None, set(pl))
    S['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
    S['expected'] = (S['control_replay_file_identical'] and S['sections_equal'] and len(rd) == 1 and rd[0]['control'][1] == '_m_free'
                     and rd[0]['variant'][1] == '_m_freem' and rd[0]['control'][0] == 208 and S['symbols_only_variant'] == []
                     and [x[0] for x in S['symbols_only_control']] == ['_m_free'] and S['stabs_equal']
                     and S['l1']['verdict'] == 'OBJECT_MATCH' and not S['l1']['reasons'] and all(S['stderr_empty'].values()))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=827, runs={k: v[0] for k, v in RUNS.items()}, stage=dict(path=STAGE, manifest_sha256=sha(STAGE + '.manifest.json')),
                   objects={'control_reference': [CTRL, sha(CTRL)], 'control_replay': [ctl, sha(ctl)], 'variant': [var, sha(var)]},
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_netbuf.py', 'l1_sparc.py', 'macho_obj.py', 'm5_sparc_probe.py')},
                   limits='SPARC only; the m68k and x86 mk-183.34 originals call _m_free, so an unconditional change conflicts with them; '
                          'the cause of the architecture difference is not determined by the bytes',
                   summary=S), open(out, 'w'), indent=1)
    print(json.dumps(S, indent=1))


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
