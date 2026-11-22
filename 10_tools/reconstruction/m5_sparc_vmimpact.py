#!/usr/bin/env python3
"""m5_sparc_vmimpact.py -- plan 831 (M5-SPARC-14, D192): impact of the NeXTMach vm_pager_deallocate body (plan 829 w01) with
boolean_t declarations (vm_pager.h:60, vnode_pager.h:129) and a boolean_t vnode_dealloc definition (vnode_pager.c:1188):
every compile line of the SPARC and m68k command files is run once from a modified copy of the current stage and each
object is compared with the current reference object.  07 unchanged.

  python3 10_tools/reconstruction/m5_sparc_vmimpact.py stage        (08_build/runs/tools/m5p831-{sparc,m68k}-stage)
  python3 10_tools/reconstruction/m5_sparc_vmimpact.py cmd          (08_build/runs/tools/m5p831-{sparc,m68k}-1.cmd)
  python3 10_tools/reconstruction/m5_sparc_vmimpact.py compare RECORD.json
Plan 832 (D193): the four files are in the 183.34 common overlay (m68k vm_pager.c copy too); runs m3p832-cc and m4p832-cc
recompile everything from m3p832-stage and m4p832-stage and are compared with the plan 831 runs.
  python3 10_tools/reconstruction/m5_sparc_vmimpact.py adopt-cmd         (08_build/runs/tools/m3p832-cc.cmd, m4p832-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_vmimpact.py adopt-compare RECORD.json
"""
import sys, os, json, shutil, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_probe2 as Q

TOOLS = '08_build/runs/tools'
ARCHS = ('sparc', 'm68k')
BASE = {'sparc': '08_build/runs/tools/m3p830-stage', 'm68k': '08_build/runs/tools/m4p830-stage'}
CMDS = {'sparc': '08_build/runs/tools/m3p815-cc.cmd', 'm68k': '08_build/artifacts/m7p787/m7p787-cc1.cmd'}
REFRUN = {'sparc': 'm3p815-cc', 'm68k': 'm7p787-cc1'}
REFSTAGE = {'sparc': '08_build/runs/tools/m3p815-stage', 'm68k': '08_build/runs/tools/m4p786-base-stage'}
REPLACED = {'sparc': ['m3p822-cc', 'm3p824-cc', 'm3p828-cc', 'm3p830-cc'], 'm68k': ['m4p822-cc', 'm4p824-cc', 'm4p830-cc']}
VNC = 'src/vm/vnode_pager.c'
EDITS = [e for e in Q.VARIANTS['w01'][1]] + [('block', VNC, 1188, ['void', 'vnode_dealloc(pager)'], ['boolean_t', 'vnode_dealloc(pager)'], None)]
CHANGED = sorted({e[1] for e in EDITS})
W01 = '08_build/runs/m5p829-sparc-w01/out/p829_w01__V815__L2_004__vm_pager.o'
PREFIX = 'P831_'


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def rid(arch):
    return 'm5p831-%s-1' % arch


# ---- pure parts (tested by test_m5_sparc_vmimpact.py) ----
def new_name(x, prefix=PREFIX, old=None):
    """an output name: prefix + x, or (plan 832) x with its leading old prefix replaced by prefix."""
    if old is None:
        return prefix + x
    assert x.startswith(old), (x, old)
    return prefix + x[len(old):]


def rename_cmd(lines, prefix=PREFIX, old=None):
    """the command file with every -o stage/X and EXPECT X renamed (new_name); other tokens unchanged."""
    out, n_o, n_e = [], 0, 0
    for l in lines:
        t = l.split()
        if t and t[0] == 'RUN' and '-o' in t:
            k = t.index('-o')
            assert t.count('-o') == 1 and t[k + 1].startswith('stage/') and '/' not in t[k + 1][len('stage/'):], l
            t[k + 1] = 'stage/' + new_name(t[k + 1][len('stage/'):], prefix, old)
            out.append(' '.join(t))
            n_o += 1
        elif t and t[0] == 'EXPECT':
            assert len(t) == 2 and '/' not in t[1], l
            out.append('EXPECT ' + new_name(t[1], prefix, old))
            n_e += 1
        else:
            out.append(l)
    return out, n_o, n_e


def map_diag(err, files):
    """plan 832: diagnostics with the line numbers of the staged files mapped to the 183.34 (view) files.
    files = {stage path: view_lines list}; a line not kept by view stays as is (and so cannot match)."""
    import re
    out = []
    for l in err.split('\n'):
        m = re.match(r'^src/(src/\S+?):(\d+):(.*)$', l)
        if m and m.group(1) in files:
            vl = files[m.group(1)]
            n = int(m.group(2))
            if n in vl:
                l = 'src/%s:%d:%s' % (m.group(1), vl.index(n) + 1, m.group(3))
        out.append(l)
    return '\n'.join(out)


def source_of(tokens):
    """the stage path of the source of a compile line (the one 'src/src/...' or 'src/...' token ending in .c or .s)."""
    s = [x for x in tokens if x.startswith('src/') and x.endswith(('.c', '.s'))]
    assert len(s) == 1, s
    return s[0][len('src/'):]


# ---- stage / cmd ----
def cmd_stage():
    man = {}
    for arch in ARCHS:
        base = BASE[arch]
        dst = os.path.join(TOOLS, 'm5p831-%s-stage' % arch)
        assert not os.path.exists(dst), dst
        bw = P.walk(base)
        shutil.copytree(base, dst, symlinks=False)
        for path, es in P.edits_by_file(EDITS).items():
            p = os.path.join(dst, path)
            t = open(p, encoding='latin1').read()
            n = P.apply_edits(t, es, arch)
            assert n != t
            with open(p, 'w', encoding='latin1', newline='') as f:
                f.write(n)
        vw = P.walk(dst)
        assert set(vw) == set(bw)
        diff = sorted(k for k in vw if vw[k] != bw[k])
        assert diff == CHANGED, (arch, diff)
        man[arch] = dict(base=base, stage=dst, files=len(vw), changed={k: [bw[k], vw[k]] for k in diff})
    json.dump(man, open(os.path.join(TOOLS, 'm5p831-stage.manifest.json'), 'w'), indent=1, sort_keys=True)
    print(json.dumps({a: sorted(m['changed']) for a, m in man.items()}, indent=1))


def cmd_cmd():
    for arch in ARCHS:
        lines = open(CMDS[arch]).read().split('\n')
        new, n_o, n_e = rename_cmd(lines)
        assert n_o == n_e
        p = os.path.join(TOOLS, rid(arch) + '.cmd')
        with open(p, 'w') as f:
            f.write('# plan 831 (D192): every line of %s with -o stage/X and EXPECT X renamed to %sX only\n' % (CMDS[arch], PREFIX))
            f.write('\n'.join(l for l in new if l.startswith(('RUN ', 'EXPECT '))) + '\n')
        print(p, n_o)


# ---- compare ----
def run_ok(arch):
    rdir = os.path.join('08_build/runs', rid(arch))
    for f in ('DONE', 'output.manifest', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
        assert os.path.exists(os.path.join(rdir, f)), (arch, f)
    assert not os.path.exists(os.path.join(rdir, 'FAILED'))
    assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
    assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == os.path.join(TOOLS, 'm5p831-%s-stage' % arch)
    return rdir


def ref_index(run):
    """source stage path -> (log index, output basename) of the -c lines of a run; -M lines: source -> log index."""
    R = json.load(open(os.path.join('08_build/runs', run, 'prepare.json')))['runs']
    c, m = {}, {}
    for i, t in enumerate(R):
        if '-M' in t:
            m[source_of(t)] = i
        elif '-c' in t:
            s = source_of(t)
            assert s not in c, (run, s)
            c[s] = (i, os.path.basename(t[t.index('-o') + 1]))
    return c, m


def deps_of(text):
    toks = text.replace('\\\n', ' ').split()
    return sorted(x[len('src/'):] for x in toks[1:] if x.startswith('src/'))


def cmd_compare(out):
    O = P.OrigImg('sparc')
    res, S = collections.OrderedDict(), collections.OrderedDict()
    for arch in ARCHS:
        rdir = run_ok(arch)
        runs = json.load(open(os.path.join(rdir, 'prepare.json')))['runs']
        st = [l.split() for l in open(os.path.join(rdir, 'out', '_log', 'status')).read().splitlines()]
        assert len(st) == len(runs) and all(x[1] == '0' for x in st), (arch, [x for x in st if x[1] != '0'][:5])
        # the current stage against the reference stage: only the sources of the replaced runs differ
        cur, ref = P.walk(BASE[arch]), P.walk(REFSTAGE[arch])
        assert set(cur) == set(ref)
        stage_diff = sorted(k for k in cur if cur[k] != ref[k])
        base_c, base_m = ref_index(REFRUN[arch])
        repl = {}
        for r in REPLACED[arch]:
            c, _ = ref_index(r)
            for s, v in c.items():
                assert s not in repl, s
                repl[s] = (r,) + v
        assert stage_diff == sorted(repl), (arch, stage_diff, sorted(repl))
        rows = collections.OrderedDict()
        affected = collections.OrderedDict()
        for i, t in enumerate(runs):
            s = source_of(t)
            err = open(os.path.join(rdir, 'out', '_log', '%02d.err' % i)).read()
            if '-M' in t:
                deps = deps_of(open(os.path.join(rdir, 'out', '_log', '%02d.out' % i)).read())
                hit = sorted(set(deps) & set(CHANGED))
                if hit:
                    affected[s] = hit
                e0 = open(os.path.join('08_build/runs', REFRUN[arch], 'out', '_log', '%02d.err' % base_m[s])).read()
                rows['-M ' + s] = dict(stderr_equal=(err == e0))
                continue
            o = t[t.index('-o') + 1][len('stage/'):]
            assert o.startswith(PREFIX)
            p = os.path.join(rdir, 'out', o)
            if s in repl:
                rr, ri, rb = repl[s]
            else:
                rr, (ri, rb) = REFRUN[arch], base_c[s]
            assert rb == o[len(PREFIX):] or s in repl, (s, rb, o)
            q = os.path.join('08_build/runs', rr, 'out', rb)
            e0 = open(os.path.join('08_build/runs', rr, 'out', '_log', '%02d.err' % ri)).read()
            r = dict(source=s, object=o, reference=q, file_equal=sha(p) == sha(q), canon_equal=P.canon(p) == P.canon(q),
                     sig_equal=P.obj_sig(p) == P.obj_sig(q), stderr_equal=(err == e0), stderr=err if err != e0 else None)
            if arch == 'sparc' and s == 'src/vm/vm_pager.c':
                r['w01'] = dict(object=W01, canon_equal=P.canon(p) == P.canon(W01), sig_equal=P.obj_sig(p) == P.obj_sig(W01))
                r['l1'] = Q.l1(O, p)
            rows[s] = r
        objs = [r for r in rows.values() if 'object' in r]
        vp = rows.get('src/vm/vm_pager.c')
        others = [r for r in objs if not (arch == 'sparc' and r['source'] == 'src/vm/vm_pager.c')]
        A = collections.OrderedDict()
        A['objects'] = len(objs)
        A['equal_to_reference'] = sum(1 for r in others if r['canon_equal'] and r['sig_equal'])
        A['not_equal'] = [r['source'] for r in others if not (r['canon_equal'] and r['sig_equal'])]
        A['file_identical'] = sum(1 for r in objs if r['file_equal'])
        A['equal_but_file_differs'] = sorted(r['source'] for r in others if r['canon_equal'] and r['sig_equal'] and not r['file_equal'])
        A['stderr_differs'] = sorted(k for k, r in rows.items() if not r['stderr_equal'])
        A['stage_diff_vs_reference_stage'] = stage_diff
        if arch == 'sparc':
            A['vm_pager'] = dict(equal_to_w01=vp['w01']['canon_equal'] and vp['w01']['sig_equal'], l1=vp['l1'])
            A['depend_on_changed_files'] = affected
        A['ok'] = (not A['not_equal'] and not A['stderr_differs'] and
                   (arch != 'sparc' or (A['vm_pager']['equal_to_w01'] and vp['l1']['verdict'] == 'OBJECT_MATCH' and not vp['l1']['reasons'])))
        S[arch] = A
        res[arch] = rows
    S['conclusion'] = ('no executable-object impact besides the intended SPARC vm_pager change' if all(S[a]['ok'] for a in ARCHS)
                       else 'impact found: see not_equal / stderr_differs')
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=831, decision='D192', runs={a: rid(a) for a in ARCHS}, stages={a: os.path.join(TOOLS, 'm5p831-%s-stage' % a) for a in ARCHS},
                   stage_manifest=sha(os.path.join(TOOLS, 'm5p831-stage.manifest.json')), edits=[[str(x) for x in e] for e in EDITS],
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_vmimpact.py', 'm5_sparc_probe2.py', 'm5_sparc_probe.py', 'l1_sparc.py',
                                                                  'm3_m68k_diag.py', 'l2_prefix_diff.py')},
                   limits='canon/obj_sig compare executable content without STABS; x86 not compiled (D192); 07 unchanged; '
                          'byte agreement is not proof of the original source',
                   summary=S, rows=res), open(out, 'w'), indent=1)
    print(json.dumps(S, indent=1))


ADOPT = {'sparc': ('m3p832-cc', '08_build/runs/tools/m3p832-stage', 'V832__', 'V815__'),
         'm68k': ('m4p832-cc', '08_build/runs/tools/m4p832-stage', 'M832_', None)}
ADOPT_GATES = '08_build/artifacts/m3p832/gates/gates.json'
ADOPT815 = '09_validation/reconstruction/m3-sparc-adopt-20261113.json'
CHANGES = ('09_validation/reconstruction/m5-sparc-common-20261114.json', '09_validation/reconstruction/m5-sparc-common-824-20261114.json',
           '09_validation/reconstruction/m5-sparc-netbuf-adopt-20261114.json', '09_validation/reconstruction/m5-sparc-ifvenip-adopt-20261114.json')
VP_KEY = 'V815__L2_004__vm_pager.o'


def cmd_adopt_cmd():
    for arch in ARCHS:
        rid_, st, pre, old = ADOPT[arch]
        new, n_o, n_e = rename_cmd(open(CMDS[arch]).read().split('\n'), pre, old)
        assert n_o == n_e
        p = os.path.join(TOOLS, rid_ + '.cmd')
        with open(p, 'w') as f:
            f.write('# plan 832 (D193): every line of %s with -o stage/X and EXPECT X renamed (%s) only\n'
                    % (CMDS[arch], ('%s -> %s' % (old, pre)) if old else ('prefix ' + pre)))
            f.write('\n'.join(l for l in new if l.startswith(('RUN ', 'EXPECT '))) + '\n')
        print(p, n_o)


def cmd_adopt_compare(out):
    import common_18334 as C18
    import m5_sparc_netbuf as NB
    O = P.OrigImg('sparc')
    S, res = collections.OrderedDict(), collections.OrderedDict()
    for arch in ARCHS:
        rid_, st, pre, old = ADOPT[arch]
        rdir = os.path.join('08_build/runs', rid_)
        for f in ('DONE', 'output.manifest', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
            assert os.path.exists(os.path.join(rdir, f)), (rid_, f)
        assert not os.path.exists(os.path.join(rdir, 'FAILED'))
        assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
        assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
        assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == st
        runs = json.load(open(os.path.join(rdir, 'prepare.json')))['runs']
        st_ = [l.split() for l in open(os.path.join(rdir, 'out', '_log', 'status')).read().splitlines()]
        assert len(st_) == len(runs) and all(x[1] == '0' for x in st_), rid_
        r31 = os.path.join('08_build/runs', rid(arch))
        runs31 = json.load(open(os.path.join(r31, 'prepare.json')))['runs']
        assert len(runs31) == len(runs)
        vfiles = {f: C18.view_lines(open(os.path.join(st, f), encoding='latin1').read()) for f in CHANGED}
        rows = collections.OrderedDict()
        for i, (t, t31) in enumerate(zip(runs, runs31)):
            s = source_of(t)
            assert s == source_of(t31) and ('-M' in t) == ('-M' in t31), i
            e, e31 = (open(os.path.join(d, 'out', '_log', '%02d.err' % i)).read() for d in (rdir, r31))
            em = map_diag(e, vfiles)
            row = dict(stderr_raw_equal=(e == e31), stderr_mapped_equal=(em == e31))
            if '-M' not in t:
                o = t[t.index('-o') + 1][len('stage/'):]
                o31 = t31[t31.index('-o') + 1][len('stage/'):]
                p, q = os.path.join(rdir, 'out', o), os.path.join(r31, 'out', o31)
                row.update(object=o, file_equal=sha(p) == sha(q), canon_equal=P.canon(p) == P.canon(q), sig_equal=P.obj_sig(p) == P.obj_sig(q))
                if arch == 'sparc' and s == 'src/vm/vm_pager.c':
                    row['l1'] = Q.l1(O, p)
                    vp = row
            rows[('-M ' if '-M' in t else '') + s] = row
        objs = [r for r in rows.values() if 'object' in r]
        A = collections.OrderedDict()
        A['objects'] = len(objs)
        A['equal_to_plan831'] = sum(1 for r in objs if r['canon_equal'] and r['sig_equal'])
        A['file_identical'] = sum(1 for r in objs if r['file_equal'])
        A['not_equal'] = [k for k, r in rows.items() if 'object' in r and not (r['canon_equal'] and r['sig_equal'])]
        A['stderr_raw_differs'] = [k for k, r in rows.items() if not r['stderr_raw_equal']]
        A['stderr_mapped_differs'] = [k for k, r in rows.items() if not r['stderr_mapped_equal']]
        if arch == 'sparc':
            A['vm_pager_l1'] = vp['l1']
        A['ok'] = (not A['not_equal'] and not A['stderr_mapped_differs'] and
                   (arch != 'sparc' or (vp['l1']['verdict'] == 'OBJECT_MATCH' and not vp['l1']['reasons'])))
        S[arch] = A
        res[arch] = rows
    sm = {a: json.load(open(ADOPT[a][1] + '.manifest.json')) for a in ARCHS}
    S['stage_precheck'] = sm['sparc']['plan'] == 832 and all(x['ok'] for x in sm['sparc']['precheck'])
    S['stage_origins'] = {a: {f: {e[0]: e[1] for e in sm[a]['files']}[f] for f in CHANGED} for a in ARCHS}
    G = json.load(open(ADOPT_GATES))
    S['gates'] = {k: v['ok'] for k, v in G['gates'].items()}
    files = ['07_kernel/v183.34/common/' + f for f in CHANGED] + ['07_kernel/v183.34/m68k/src/vm/vm_pager.c']
    PL = open('07_kernel/PROVENANCE.tsv', encoding='utf-8').read().split('\n')
    S['provenance'] = {f: sum(1 for l in PL if l.startswith(f + '\t') and ('file SHA-256 ' + sha(f)) in l.split('\t')[5]) == 1 for f in files}
    ML = open('07_kernel/MODIFICATIONS.md', encoding='utf-8').read().split('\n')
    S['modifications'] = {f: sum(1 for l in ML if ('`' + f[len('07_kernel/'):] + '`') in l and 'plan 832' in l) for f in files}
    before, after = NB.recount(json.load(open(ADOPT815))['rows'], [json.load(open(c))['summary']['object_match']['changed'] for c in CHANGES],
                               VP_KEY, S['sparc']['vm_pager_l1']['verdict'])
    S['object_match'] = dict(before=before, after=after, changed={VP_KEY: ['NOT_MATCH', S['sparc']['vm_pager_l1']['verdict']]})
    want_orig = {'sparc': {f: '07_kernel/v183.34/common/' + f for f in CHANGED},
                 'm68k': {f: ('07_kernel/v183.34/m68k/' if f == 'src/vm/vm_pager.c' else '07_kernel/v183.34/common/') + f for f in CHANGED}}
    S['expected'] = (S['sparc']['ok'] and S['m68k']['ok'] and S['stage_precheck'] and S['stage_origins'] == want_orig
                     and len(S['gates']) == 16 and all(S['gates'].values()) and all(S['provenance'].values())
                     and all(v == 1 for v in S['modifications'].values()) and (before, after) == (161, 162))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=832, decision='D193', runs={a: v[0] for a, v in ADOPT.items()}, compared_with={a: rid(a) for a in ARCHS},
                   stages={a: dict(path=v[1], manifest_sha256=sha(v[1] + '.manifest.json')) for a, v in ADOPT.items()},
                   overlay={f: sha(f) for f in files}, image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']), gates=G,
                   inputs={x: sha(x) for x in (ADOPT815,) + CHANGES},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_vmimpact.py', 'common_18334.py', 'stage_sparc.py', 'stage_m68k.py',
                                                                  'm5_sparc_probe.py', 'm5_sparc_probe2.py', 'm5_sparc_netbuf.py', 'l1_sparc.py')},
                   limits='canon/obj_sig compare executable content without STABS; x86 builds use the 07 main tree (unchanged), covered by '
                          'the stage gates; byte agreement is not proof of the original source',
                   summary=S, rows={a: {k: v for k, v in r.items()} for a, r in res.items()}), open(out, 'w'), indent=1)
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
