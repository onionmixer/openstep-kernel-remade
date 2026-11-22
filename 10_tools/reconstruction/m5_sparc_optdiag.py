#!/usr/bin/env python3
"""m5_sparc_optdiag.py -- plan 844 (M5-SPARC-27, D199): diagnostic-only SPARC compiles of kern_exit.c and ipc_kmsg.c with
option forms o0..o7 (scheduling, caller-saves, -g, expensive optimizations, CSE follow-jumps), every form with -v.  It
measures the sensitivity of the two residual SPARC differences (plans 842, 843) to these options; it does not change the
D183 options, 07 or any stage, and its results are not adoption evidence.

  python3 10_tools/reconstruction/m5_sparc_optdiag.py cmd [RUN_ID]      (08_build/runs/tools/RUN_ID.cmd, default m5p844-sparc-1)
  python3 10_tools/reconstruction/m5_sparc_optdiag.py compare RECORD.json [RUN_ID]
"""
import sys, os, json, hashlib, collections, struct

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_probe as P
import m5_sparc_probe2 as Q

STAGE = '08_build/runs/tools/m3p841-stage'
SRCS = collections.OrderedDict([('src/bsd/kern/kern_exit.c', dict(func='_waitpgrp', ref='08_build/runs/m3p832-cc/out/V832__L2_154__kern_exit.o')),
                                ('src/ipc/ipc_kmsg.c', dict(func='_ipc_kmsg_copyin', ref='08_build/runs/m3p832-cc/out/V832__L2_192__ipc_kmsg.o'))])
TRIPLE = ['-g', '-O2', '-fno-omit-frame-pointer']
FORMS = collections.OrderedDict([
    ('o0', ('control (+ -v)', [], False)),
    ('o1', ('-fno-schedule-insns', ['-fno-schedule-insns'], False)),
    ('o2', ('-fno-schedule-insns2', ['-fno-schedule-insns2'], False)),
    ('o3', ('-fno-schedule-insns -fno-schedule-insns2', ['-fno-schedule-insns', '-fno-schedule-insns2'], False)),
    ('o4', ('-fno-caller-saves', ['-fno-caller-saves'], False)),
    ('o5', ('without -g', [], True)),
    ('o6', ('-fno-expensive-optimizations', ['-fno-expensive-optimizations'], False)),
    ('o7', ('-fno-cse-follow-jumps', ['-fno-cse-follow-jumps'], False)),
])
FLAGS = {'-fno-schedule-insns', '-fno-schedule-insns2', '-fno-caller-saves', '-fno-expensive-optimizations', '-fno-cse-follow-jumps'}


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def form_tokens(tokens, form):
    """the compile tokens with the option triple changed for one form: -v and the form's flags after the triple; o5 drops
    -g.  The triple must occur exactly once."""
    name, add, drop_g = FORMS[form]
    t = list(tokens)
    at = [i for i in range(len(t)) if t[i:i + 3] == TRIPLE]
    assert len(at) == 1, at
    i = at[0]
    new = (TRIPLE[1:] if drop_g else TRIPLE) + ['-v'] + add
    return t[:i] + new + t[i + 3:]


def outname(form, tokens):
    return 'D844_%s__%s' % (form, os.path.basename(tokens[tokens.index('-o') + 1]))


def lines():
    """[(src, form, tokens, outname)] in command order."""
    cl = open(P.CMDS['sparc']).read().split('\n')
    out = []
    for src in SRCS:
        _, t = P.compile_line(cl, src)
        t = t[1:]                                             # without RUN
        for f in FORMS:
            u = form_tokens(t, f)
            on = outname(f, t)
            u[u.index('-o') + 1] = 'stage/' + on
            out.append((src, f, u, on))
    return out


def cmd_cmd(rid):
    p = os.path.join('08_build/runs/tools', rid + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 844 (D199): diagnostic SPARC compiles of %s with option forms %s (lines of %s; only the option triple changed, -v added)\n'
                % (', '.join(SRCS), ' '.join(FORMS), P.CMDS['sparc']))
        for src, form, u, on in lines():
            f.write('RUN %s\n' % ' '.join(u))
        for src, form, u, on in lines():
            f.write('EXPECT %s\n' % on)
    print(p)


def cc1_line(err):
    """the cc1obj invocation line of a -v stderr (None when absent)."""
    c = [l for l in err.split('\n') if '/cc1obj ' in l]
    return c[0] if len(c) == 1 else None


def nonreloc_diffs(O, p, func):
    """(object function size, original extent, [offsets of words differing from the original outside relocated words]),
    the function placed at its original address."""
    import macho_obj
    d = open(p, 'rb').read()
    ob = macho_obj.parse(d)
    ts = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
    fs = P.functions(p)[2]
    lo, hi = [(l, h) for n, l, h in fs if func in n][0]
    a = O.single(func)
    relw = set(r['address'] - r['address'] % 4 for r in ts['relocs'] if not r['scattered'] and r['type'] != 1)
    out = []
    for k in range(0, min(hi - lo, O.extent(a) or 0), 4):
        if lo + k in relw:
            continue
        if d[ts['offset'] + lo + k:ts['offset'] + lo + k + 4] != O.img.read(a + k, 4):
            out.append(k)
    return hi - lo, O.extent(a), out


def cmd_compare(out, rid):
    O = P.OrigImg('sparc')
    rdir = os.path.join('08_build/runs', rid)
    for f in ('DONE', 'output.manifest', 'input.actual', 'input.expected', 'tools.actual', 'tools.expected', 'prepare.json'):
        assert os.path.exists(os.path.join(rdir, f)), f
    assert not os.path.exists(os.path.join(rdir, 'FAILED'))
    assert os.path.isdir(os.path.join(rdir, 'out')), 'run not collected'
    assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read()
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read()
    assert os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == STAGE
    st = [l.split() for l in open(os.path.join(rdir, 'out', '_log', 'status')).read().split('\n') if l.strip()]
    L = lines()
    assert len(st) == len(L)
    rows = collections.OrderedDict()
    ctrl = {}
    for k, (src, form, u, on) in enumerate(L):
        p = os.path.join(rdir, 'out', on)
        err = open(os.path.join(rdir, 'out', '_log', '%02d.err' % k)).read()
        cc1 = cc1_line(err)
        r = dict(src=src, form=form, form_name=FORMS[form][0], command=' '.join(u), log=k, status=st[k], object=p,
                 sha256=sha(p) if os.path.exists(p) else None, cc1obj_line=cc1,
                 flags_passed=bool(cc1) and all(x in cc1.split() for x in FORMS[form][1]) and (('-g' in cc1.split()) != FORMS[form][2]))
        if r['sha256']:
            r['l1'] = Q.l1(O, p)
            func = SRCS[src]['func']
            fr = P.func_report(O, p, None)
            r['functions'] = {n: dict(status=v['status'], size=v['size'], extent=v['extent'], bytes=v['byte_differences'], refs=v['refs_differ'])
                              for n, v in fr.items()}
            size, ext, dw = nonreloc_diffs(O, p, func)
            r['target'] = dict(function=func, size=size, extent=ext, nonreloc_words_differing=[hex(x) for x in dw])
            if form == 'o0':
                ref = SRCS[src]['ref']
                r['reference'] = dict(path=ref, sha256=sha(ref), canon_equal=P.canon(p) == P.canon(ref), sig_equal=P.obj_sig(p) == P.obj_sig(ref),
                                      l1_equal=Q.l1(O, ref) == r['l1'])
                ctrl[src] = p
        rows['%s %s' % (src, form)] = r
    S = collections.OrderedDict()
    S['all_exit_0'] = all(r['status'][1:] == ['0'] for r in rows.values())
    S['controls_ok'] = {src: all(rows['%s o0' % src]['reference'][x] for x in ('canon_equal', 'sig_equal', 'l1_equal')) for src in SRCS}
    S['flags_passed'] = {k: r['flags_passed'] for k, r in rows.items()}
    S['forms'] = collections.OrderedDict()
    for k, r in rows.items():
        c = ctrl[r['src']]
        x = dict(canon_equal_o0=P.canon(r['object']) == P.canon(c), sig_equal_o0=P.obj_sig(r['object']) == P.obj_sig(c),
                 l1=r['l1']['verdict'], l1_reasons=r['l1']['reasons'], not_match=r['l1']['not_match_functions'],
                 target=r['target'])
        x['functions_changed_vs_o0'] = sorted(n for n in r['functions'] if r['functions'][n] != rows['%s o0' % r['src']]['functions'].get(n))
        S['forms'][k] = x
    S['target_matches'] = sorted(k for k, x in S['forms'].items() if not x['target']['nonreloc_words_differing'] and x['target']['size'] == x['target']['extent']
                                 and all(n[1] == 'MATCH' for n in x['not_match'] if SRCS[rows[k]['src']]['func'] in n[0]))
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=844, decision='D199', run=rid, stage=dict(path=STAGE, manifest_sha256=sha(STAGE + '.manifest.json')),
                   sources={s: sha(os.path.join(STAGE, s)) for s in SRCS}, references={s: [v['ref'], sha(v['ref'])] for s, v in SRCS.items()},
                   image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_optdiag.py', 'm5_sparc_probe.py', 'm5_sparc_probe2.py', 'l1_sparc.py', 'macho_obj.py')},
                   limits='diagnostic only (D199): option sensitivity of two inputs; it does not show the options of the original build; '
                          'D183 options unchanged; unchanged output cannot tell an inactive pass from an active one with the same result',
                   summary=S, rows=rows), open(out, 'w'), indent=1)
    print(json.dumps({k: v for k, v in S.items() if k != 'forms'}, indent=1))
    for k, x in S['forms'].items():
        print(k, x['l1'], 'same as o0' if x['canon_equal_o0'] and x['sig_equal_o0'] else 'changed', x['target']['size'], len(x['target']['nonreloc_words_differing']), x['functions_changed_vs_o0'])


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['cmd'] and len(a) <= 2:
        cmd_cmd(a[1] if len(a) == 2 else 'm5p844-sparc-1')
    elif a[:1] == ['compare'] and len(a) in (2, 3):
        cmd_compare(a[1], a[2] if len(a) == 3 else 'm5p844-sparc-1')
    else:
        sys.exit(__doc__)
