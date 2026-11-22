#!/usr/bin/env python3
"""m5_sparc_common.py -- plan 822 (M5-SPARC-5, D186): compile the seven sources of the 183.34 common overlay for SPARC
and m68k from the plan 822 stages and compare.  Plan 824 (D187): --plan 824 does the same for tty.c (runs m3p824-cc,
m4p824-cc) and recounts OBJECT_MATCH from the plan 822 result; the corrected function status of plan 823 is asserted.

  python3 10_tools/reconstruction/m5_sparc_common.py [--plan 824] cmd                 (08_build/runs/tools/m3p8NN-cc.cmd, m4p8NN-cc.cmd)
  python3 10_tools/reconstruction/m5_sparc_common.py [--plan 824] compare RECORD.json

SPARC: each new object must equal the plan 821 SPARC variant object (canon; obj_sig without the stabs count); its L1
verdict and target functions are recorded and OBJECT_MATCH is recounted over the 221 rows of the plan 815 record with
these seven rows replaced.  m68k: each new object must equal the m7p787-cc1 object the same way.  No link.
"""
import sys, os, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common_18334 as C18
import m5_sparc_probe as P

PLAN = 822
CONF = {822: dict(runs={'sparc': 'm3p822-cc', 'm68k': 'm4p822-cc'},
                  stages={'sparc': '08_build/runs/tools/m3p822-stage', 'm68k': '08_build/runs/tools/m4p822-stage'},
                  prefix={'sparc': ('V815__', 'V822__'), 'm68k': ('M5_', 'M822_')}, decision='D186',
                  gates='08_build/artifacts/m3p822/gates/gates.json'),
        824: dict(runs={'sparc': 'm3p824-cc', 'm68k': 'm4p824-cc'},
                  stages={'sparc': '08_build/runs/tools/m3p824-stage', 'm68k': '08_build/runs/tools/m4p824-stage'},
                  prefix={'sparc': ('V815__', 'V824__'), 'm68k': ('M5_', 'M824_')}, decision='D187',
                  gates='08_build/artifacts/m3p824/gates/gates.json')}
RUNS, STAGES, PREFIX = CONF[822]['runs'], CONF[822]['stages'], CONF[822]['prefix']
ADOPT = '09_validation/reconstruction/m3-sparc-adopt-20261113.json'
COMMON822 = '09_validation/reconstruction/m5-sparc-common-20261114.json'   # plan 824: the plan 822 object verdicts
VID = {'V1': 'v01', 'V3': 'v03', 'V4': 'v04', 'V5': 'v05', 'V6': 'v06', 'V8a': 'v09', 'V9.4': 'v15', 'V2': 'v02'}


def set_plan(n):
    global PLAN, RUNS, STAGES, PREFIX
    PLAN = n
    RUNS, STAGES, PREFIX = CONF[n]['runs'], CONF[n]['stages'], CONF[n]['prefix']


def sources():
    return C18.files_of(PLAN)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def rename(tokens, arch):
    old, new = PREFIX[arch]
    t = list(tokens)
    k = t.index('-o')
    o = t[k + 1]
    assert o.startswith('stage/' + old), o
    t[k + 1] = 'stage/' + new + o[len('stage/' + old):]
    return t


def cmd_cmd():
    for arch in ('sparc', 'm68k'):
        lines = open(P.CMDS[arch]).read().split('\n')
        runs, exp = [], []
        for rel in sources():
            _, t = P.compile_line(lines, rel)
            n = rename(t, arch)
            runs.append(' '.join(n))
            exp.append('EXPECT ' + n[n.index('-o') + 1][len('stage/'):])
        p = os.path.join('08_build/runs/tools', RUNS[arch] + '.cmd')
        with open(p, 'w') as f:
            f.write('# plan %d (%s): the %d 183.34 common source(s) (%s); lines of %s with the output prefix %s -> %s only\n'
                    % (PLAN, CONF[PLAN]['decision'], len(sources()), arch, P.CMDS[arch], PREFIX[arch][0], PREFIX[arch][1]) if PLAN != 822 else
                    '# plan 822 (D186): the seven 183.34 common sources (%s); lines of %s with the output prefix %s -> %s only\n'
                    % (arch, P.CMDS[arch], PREFIX[arch][0], PREFIX[arch][1]))
            f.write('\n'.join(runs + exp) + '\n')
        print(p, len(runs))


def run_ok(rid, stage):
    rdir = os.path.join('08_build/runs', rid)
    for f in ('DONE', 'output.manifest', 'input.expected', 'input.actual', 'tools.expected', 'tools.actual', 'prepare.json'):
        assert os.path.exists(os.path.join(rdir, f)), (rid, f)
    assert not os.path.exists(os.path.join(rdir, 'FAILED'))
    assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
    assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == os.path.normpath(stage)
    st = [l.split() for l in open(os.path.join(rdir, 'out', '_log', 'status')).read().splitlines()]
    assert len(st) == len(sources()) and all(x[1] == '0' for x in st), st
    return rdir


def ref_stderr(arch, rel):
    """stderr of the reference compile of rel (SPARC: plan 821 control run; m68k: plan 821 control run)."""
    rid = P.rid(arch, 'v00')
    i = P.SOURCES.index(rel)
    return open(os.path.join('08_build/runs', rid, 'out', '_log', '%02d.err' % i)).read()


def unshift(err, rel, stage_text):
    """diagnostics of the staged file with line numbers mapped back to the file without its plan 822 lines (the
    marked lines only move later lines; a diagnostic on a marked line is kept as is and so never matches)."""
    import re
    lines = stage_text.split('\n')
    marked = [i + 1 for i, l in enumerate(lines) if C18.plans_in(l)]   # plan 824: every 183.34 marker
    out = []
    for l in err.split('\n'):
        m = re.match(r'^(src/src/' + re.escape(rel[len('src/'):]) + r'):(\d+):(.*)$', l)
        if m and int(m.group(2)) not in marked:
            n = int(m.group(2)) - sum(1 for x in marked if x < int(m.group(2)))
            l = '%s:%d:%s' % (m.group(1), n, m.group(3))
        out.append(l)
    return '\n'.join(out)


def cmd_compare(out):
    O = P.OrigImg('sparc')
    rows = collections.OrderedDict()
    for arch in ('sparc', 'm68k'):
        rdir = run_ok(RUNS[arch], STAGES[arch])
        lines = open(P.CMDS[arch]).read().split('\n')
        for k, rel in enumerate(sources()):
            variant = C18.COMMON[rel][0]
            _, t = P.compile_line(lines, rel)
            n = rename(t, arch)
            p = os.path.join(rdir, 'out', n[n.index('-o') + 1][len('stage/'):])
            if arch == 'sparc':
                vid = VID[variant]
                ref = os.path.join('08_build/runs', P.rid('sparc', vid), 'out', P.outname(vid, t))
            else:
                ref = os.path.join(P.REFRUN['m68k'], os.path.basename(t[t.index('-o') + 1]))
            err = open(os.path.join(rdir, 'out', '_log', '%02d.err' % k)).read()
            err = unshift(err, rel, open(os.path.join(STAGES[arch], rel), encoding='latin1').read())   # plan 822.8
            r = dict(arch=arch, source=rel, variant=variant, object=os.path.basename(p), sha256=sha(p), reference=ref,
                     reference_sha256=sha(ref), canon_equal=(P.canon(p) == P.canon(ref)), sig_equal=(P.obj_sig(p) == P.obj_sig(ref)),
                     stderr_lines_equal=(set(err.split('\n')) == set(ref_stderr(arch, rel).split('\n'))),
                     stderr_note='line numbers mapped back over the plan 822 lines')
            if arch == 'sparc':
                import l1_sparc as L
                d = L.compare(O.img, p, L.placements_from_image(O.img, p), None, set(L.placements_from_image(O.img, p)))
                r['object_verdict'] = d['object_verdict']
                r['object_reasons'] = d['object_reasons']
                fr = P.func_report(O, p, set(P.TARGETS[rel]))
                r['targets'] = {nm: dict(status=fr[nm]['status'], byte_differences=fr[nm]['byte_differences'],
                                         refs_differ=fr[nm]['refs_differ'], refs_unverified=fr[nm]['refs_unverified']) for nm in P.TARGETS[rel]}
                if PLAN >= 824:                               # plan 824: the plan 823 partial correction on the new object
                    import m5_sparc_fnfix as FX
                    cr = FX.object_report(O, FX.image_text_addrs(O), p)
                    r['corrected_targets'] = {nm: dict(status=cr[nm]['status'], refs_differ=cr[nm]['refs_differ'],
                                                       refs_unverified=cr[nm]['refs_unverified'], data_sections=cr[nm]['data_sections'])
                                              for nm in P.TARGETS[rel]}
            rows['%s:%s' % (arch, rel)] = r
    # OBJECT_MATCH over the 221 rows of the plan 815 record with the seven SPARC rows replaced
    A = json.load(open(ADOPT))
    by = {x['output']: x['verdict'] for x in A['rows']}
    assert len(by) == 221
    if PLAN >= 824:                                         # plan 824: start from the plan 822 result
        for k, (b0, a0) in json.load(open(COMMON822))['summary']['object_match']['changed'].items():
            by[k] = a0
        assert sum(1 for v in by.values() if v == 'OBJECT_MATCH') == 159
    before = sum(1 for v in by.values() if v == 'OBJECT_MATCH')
    new = dict(by)
    changed = {}
    for r in rows.values():
        if r['arch'] != 'sparc':
            continue
        key = r['object'].replace(PREFIX['sparc'][1], 'V815__', 1)
        assert key in by, key
        changed[key] = [by[key], r['object_verdict']]
        new[key] = r['object_verdict']
    after = sum(1 for v in new.values() if v == 'OBJECT_MATCH')
    S = collections.OrderedDict()
    S['objects'] = len(rows)
    S['sparc_equal_to_plan821_variant'] = sum(1 for r in rows.values() if r['arch'] == 'sparc' and r['canon_equal'] and r['sig_equal'])
    S['m68k_equal_to_m7p787'] = sum(1 for r in rows.values() if r['arch'] == 'm68k' and r['canon_equal'] and r['sig_equal'])
    S['stderr_equal'] = sum(1 for r in rows.values() if r['stderr_lines_equal'])
    S['sparc_targets'] = {nm: t['status'] for r in rows.values() if r['arch'] == 'sparc' for nm, t in r['targets'].items()}
    S['object_match'] = dict(before=before, after=after, changed=changed)
    if PLAN >= 824:
        S['sparc_corrected_targets'] = {nm: t['status'] for r in rows.values() if r['arch'] == 'sparc' for nm, t in r['corrected_targets'].items()}
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=PLAN, decision=CONF[PLAN]['decision'], runs=RUNS, stages={a: dict(path=s, manifest_sha256=sha(s + '.manifest.json')) for a, s in STAGES.items()},
                   overlay={os.path.join('07_kernel/v183.34/common', rel): sha(os.path.join('07_kernel/v183.34/common', rel)) for rel in sources()},
                   m68k_overlay={os.path.join('07_kernel/v183.34/m68k', rel): sha(os.path.join('07_kernel/v183.34/m68k', rel)) for rel in C18.M68K if rel in sources()},
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_common.py', 'common_18334.py', 'stage_sparc.py', 'stage_m68k.py',
                                                                  'm5_sparc_probe.py', 'l1_sparc.py') + (('m5_sparc_fnfix.py',) if PLAN >= 824 else ())},
                   gates=json.load(open(CONF[PLAN]['gates'])),
                   limits='no link: equal m68k objects (sections, relocations, external symbols) make an unchanged stripped kernel likely, '
                          'not measured (obj_sig omits symbol type/desc); byte agreement is not proof of the original source',
                   summary=S, rows=rows), open(out, 'w'), indent=1)
    print(json.dumps(S, indent=1))
    n = len(sources())
    assert S['sparc_equal_to_plan821_variant'] == n and S['m68k_equal_to_m7p787'] == n
    if PLAN >= 824:                                         # plan 824.4: every acceptance item
        assert S['stderr_equal'] == 2 * n and all(v == 'same' for v in S['sparc_corrected_targets'].values())
        assert all(x['ok'] for x in json.load(open(CONF[PLAN]['gates']))['gates'].values())


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--plan']:
        assert int(a[1]) in CONF, a[1]
        set_plan(int(a[1]))
        a = a[2:]
    if a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    else:
        sys.exit(__doc__)
