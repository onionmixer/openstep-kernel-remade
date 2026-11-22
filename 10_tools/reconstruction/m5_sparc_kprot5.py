#!/usr/bin/env python3
"""m5_sparc_kprot5.py -- plan 918 (M5-SPARC-101): three-architecture probe of the kern_prot.c candidate forms of plans 877 (r01),
916 (s03) and 917 (u01, u02), each written without architecture arms, compiled for SPARC, m68k and x86 to see whether x86 and m68k
stay as their controls (the same-source assumption).  The plan 835 machinery of m5_sparc_probe3.py is used unchanged: CONF[918] is
added at run time and set_plan(918) is called.  The texts come from m5_sparc_kprot2.R01, m5_sparc_kprot3.body and m5_sparc_kprot4.body
(not changed).  07 is not changed.
  python3 10_tools/reconstruction/m5_sparc_kprot5.py stage | cmd | controls | compare RECORD.json
compare runs probe3's compare into RECORD.probe3.json and writes RECORD.json with finalize: stderr against the line-mapped control
text, fingerprints, the same-source compatibility per variant, and SPARC equality with the earlier probe objects.
"""
import sys, os, json, hashlib, collections, copy, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_probe3 as R
import m5_sparc_kprot2 as K2
import m5_sparc_kprot3 as K3
import m5_sparc_kprot4 as K4

PLAN = 918
SRC = 'src/bsd/kern/kern_prot.c'
MAIN = '07_kernel/' + SRC
MAIN_SHA = '2218dd463e398ecb6298b77270324d50274de19f1df11cfb690a9a6bcdfb4472'
WARN_LINE = 511
WARN_TEXT = '\tkfree(cr, sizeof(*cr));'
_main = open(MAIN, encoding='latin1').read().split('\n')
_U, _G = _main[266:291], _main[299:324]
VARIANTS918 = collections.OrderedDict([
    ('k00', ('control', [])),
    ('k01', ('plan 877 r01 (suser() true first)', [('block', SRC, 278, K2.STMT_OLD[278], K2.R01[278], None), ('block', SRC, 311, K2.STMT_OLD[311], K2.R01[311], None)])),
    ('k02', ('plan 916 s03', [('block', SRC, 267, _U, K3.body('u', 's03', _U), None), ('block', SRC, 300, _G, K3.body('g', 's03', _G), None)])),
    ('k03', ('plan 917 u01', [('block', SRC, 267, _U, K4.body('u', 'u01', _U), None), ('block', SRC, 300, _G, K4.body('g', 'u01', _G), None)])),
    ('k04', ('plan 917 u02', [('block', SRC, 267, _U, K4.body('u', 'u02', _U), None), ('block', SRC, 300, _G, K4.body('g', 'u02', _G), None)])),
])
EARLIER = {'k01': '08_build/runs/m5p877-sparc-1/out/P877__L2_153__kern_prot.o', 'k02': '08_build/runs/m5p916-sparc-s03/out/P916s03__L2_153__kern_prot.o',
           'k03': '08_build/runs/m5p917-sparc-u01/out/P917u01__L2_153__kern_prot.o', 'k04': '08_build/runs/m5p917-sparc-u02/out/P917u02__L2_153__kern_prot.o'}
CONF918 = dict(src=SRC, variants=VARIANTS918, run='m5p918', out='p918', ctrl='k00',
               base={'sparc': '08_build/runs/tools/m3p915-stage', 'm68k': '08_build/runs/tools/m4p848-stage', 'x86': '08_build/runs/s6ln-g1a/src'},
               ref={'sparc': '08_build/runs/m3p832-cc/out/V832__L2_153__kern_prot.o'})
FP_BASE = '08_build/artifacts/m5p917/tools-post.txt'
FP918 = ('08_build/artifacts/m5p918/tools-pre.txt', '08_build/artifacts/m5p918/tools-post.txt')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def install():
    """add CONF[918] to probe3 (once, the same object) and make it the active plan; returns the previous plan."""
    prev = R.PLAN
    assert R.CONF.get(PLAN, CONF918) is CONF918, 'another CONF[918]'
    R.CONF[PLAN] = CONF918
    R.set_plan(PLAN)
    return prev


def variant_text(main_text, vid, arch='sparc'):
    edits = VARIANTS918[vid][1]
    return P.apply_edits(main_text, edits, arch) if edits else main_text


def warn_line(vid, arch='sparc'):
    """the line of the kfree warning in the variant text (from the text itself; one line only)."""
    n = variant_text(open(MAIN, encoding='latin1').read(), vid, arch).split('\n')
    k = [i + 1 for i, l in enumerate(n) if l == WARN_TEXT]
    assert len(k) == 1, k
    return k[0]


def expected_stderr(ctrl_stderr, line):
    assert re.findall(r'kern_prot\.c:(\d+):', ctrl_stderr) == [str(WARN_LINE)] and ctrl_stderr.count('warning:') == 1 and 'error' not in ctrl_stderr, ctrl_stderr
    return ctrl_stderr.replace('kern_prot.c:%d:' % WARN_LINE, 'kern_prot.c:%d:' % line)


def compatibility(gates_ok, x86, m68k):
    """plan 918.4: the same-source compatibility of one variant."""
    if not gates_ok:
        return 'invalid'
    if x86 in ('preserved', 'kept') and m68k == 'preserved':
        return 'compatible'
    if x86 == 'conflict' or m68k == 'changed':
        return 'incompatible'
    return 'inconclusive'


def finalize(rec, fingerprints_ok, earlier=EARLIER):
    """plan 918.4: stderr against the line-mapped control text on every architecture, fingerprints, compatibility, SPARC equality
    with the earlier probe object; probe3's values are kept."""
    out = copy.deepcopy(rec)
    for vid, v in out['variants'].items():
        Rs = v['results']
        for a in R.ARCHS:
            Rs[a]['warn_line'] = warn_line(vid, a)
            Rs[a]['stderr_as_expected'] = Rs[a]['stderr'] == expected_stderr(out['controls'][a]['stderr'], Rs[a]['warn_line'])
        gates = fingerprints_ok and all(Rs[a]['stderr_as_expected'] for a in R.ARCHS) and all(c['ok'] for c in out['controls'].values())
        v['compatibility'] = compatibility(gates, Rs['x86']['verdict'], Rs['m68k']['verdict'])
        e = earlier.get(vid)
        Rs['sparc']['earlier_probe'] = e
        Rs['sparc']['equal_to_earlier_probe'] = bool(e) and P.canon(Rs['sparc']['object']) == P.canon(e) and P.obj_sig(Rs['sparc']['object']) == P.obj_sig(e)
        sv = out['summary']['variants'][vid]
        sv['compatibility'] = v['compatibility']
        sv['sparc_equal_to_earlier_probe'] = Rs['sparc']['equal_to_earlier_probe']
        sv['stderr_as_expected'] = {a: Rs[a]['stderr_as_expected'] for a in R.ARCHS}
    out['summary']['fingerprints_ok'] = fingerprints_ok
    out['summary']['compatible'] = [vid for vid, v in out['variants'].items() if v['compatibility'] == 'compatible']
    return out


# ---- file parts ----
def cmd_files():
    return [os.path.join(R.TOOLS, R.rid(a, v) + '.cmd') for a in R.ARCHS for v in VARIANTS918]


def cmd_stage():
    install()
    assert not os.path.exists(R.manifest()), R.manifest()
    assert sha(MAIN) == MAIN_SHA
    for a in R.ARCHS:
        assert sha(os.path.join(R.base_of(a), SRC)) == MAIN_SHA, a
    R.cmd_stage()
    for a in R.ARCHS:
        for v in VARIANTS918:
            t = open(os.path.join(R.topdir(a), v, 'src', SRC), encoding='latin1').read()
            assert t == variant_text(open(MAIN, encoding='latin1').read(), v, a), (a, v)


def cmd_cmd():
    install()
    for p in cmd_files():
        assert not os.path.exists(p), p
    R.cmd_cmd()
    for a in R.ARCHS:
        _, t = P.compile_line(open(R.CMDS[a]).read().split('\n'), SRC)
        for v in VARIANTS918:
            run = [l for l in open(os.path.join(R.TOOLS, R.rid(a, v) + '.cmd')).read().split('\n') if l.startswith('RUN ')]
            u = list(t)
            u[u.index('-o') + 1] = 'stage/' + R.outname(v, t)
            assert run == [' '.join(u)], (a, v)


def cmd_controls():
    install()
    R.cmd_controls()


def cmd_compare(out):
    install()
    raw = out[:-len('.json')] + '.probe3.json'
    assert out.endswith('.json') and not os.path.exists(out) and not os.path.exists(raw), out
    R.cmd_compare(raw)
    fp = [open(x).read() for x in FP918]
    fingerprints_ok = fp[0] == fp[1] == open(FP_BASE).read()
    rec = finalize(json.load(open(raw)), fingerprints_ok)
    here = os.path.dirname(os.path.abspath(__file__))
    rec['plan918'] = dict(probe3_record_sha256=sha(raw), main_file=[MAIN, sha(MAIN)], fingerprints={x: sha(x) for x in FP918 + (FP_BASE,)},
                          earlier={v: [p, sha(p)] for v, p in EARLIER.items()},
                          tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_kprot5.py', 'm5_sparc_kprot4.py', 'm5_sparc_kprot3.py', 'm5_sparc_kprot2.py',
                                                                         'm5_sparc_probe3.py', 'm5_sparc_probe2.py', 'm5_sparc_probe.py')},
                          assumption='same source for SPARC, m68k and x86 (07 kern_prot.c has no architecture conditionals; all three originals are '
                                     'mk-183.34); compatible = x86 preserved/kept and m68k preserved, incompatible = x86 conflict or m68k changed')
    json.dump(rec, open(out, 'w'), indent=1)
    print(json.dumps(dict(fingerprints_ok=fingerprints_ok, compatible=rec['summary']['compatible'],
                          variants={v: dict(sparc=x['sparc'], x86=x['x86'], m68k=x['m68k'], compatibility=x['compatibility'],
                                            sparc_equal_to_earlier_probe=x['sparc_equal_to_earlier_probe'], stderr=x['stderr_as_expected'])
                                    for v, x in rec['summary']['variants'].items()}), indent=1))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif a == ['controls']:
        cmd_controls()
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    else:
        sys.exit(__doc__)
