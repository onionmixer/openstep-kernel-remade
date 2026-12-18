#!/usr/bin/env python3
"""m4_sparc_ntadopt.py -- plan 1020 (D358): the record of the notice edits and of dihelp.s.  Run m3p1020-cc2 (the first ID stopped in its preparation, nothing was compiled) = the 280 objects of m3p1018-cc from
m3p1020-stage (output prefix renamed, dihelp.s for dihelp.c).  Accepted only when: 268 objects are file-identical to m3p1018-cc with equal logs;
the 11 objects of the files with notices have the same code view (sections, bytes, relocations, non-debug symbols; m4_sparc_ckd.obj_view) and
logs that differ in line numbers only; the dihelp object passes m4_sparc_dihs.check; the 9 x86 and 5 m68k objects have the code view of the
objects compiled from the texts before plan 1020; stage, gates, run integrity, texts and document rows hold.  Compile only, no link, no boot.
The M4 ledger numbers do not change.
  python3 10_tools/reconstruction/m4_sparc_ntadopt.py compare RECORD.json
"""
import sys, os, re, json, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import m5_sparc_probe as P
import m5_sparc_vuadopt as VA
import m4_sparc_ksadopt as KSA
import m4_sparc_ckd as CKD
import m4_sparc_dihs as DS
import notice1020 as N
import pre1020_tree as T
import stage_sparc as SS

R = '08_build/runs/'
RUN, BASE, STAGE = 'm3p1020-cc2', 'm3p1018-cc', R + 'tools/m3p1020-stage'
PX, PB = 'V1020__', 'V1018__'
GATES, GATES1018 = '08_build/artifacts/m3p1020/gates/gates.json', '08_build/artifacts/m3p1018/gates/gates.json'
FP = ['08_build/artifacts/m4p1020/%s-tools-%s.txt' % (a, b) for a, b in (('small', 'pre'), ('small', 'post'), ('full', 'pre'), ('full2', 'pre'), ('full2', 'post'))]
X86 = [('s6ln-g1a', 'm4p1020-x86-n1', 8), ('s6ln-g1a', 'm4p1020-x86-n2', 1)]       # unix_startup.c is judged in n2 (its comment was corrected)
M68K = [('m4p1020-m68k-a0', 'm4p1020-m68k-n1', 5)]
REC = '09_validation/reconstruction/notices-1020-20261218.json'
REC1018 = '09_validation/reconstruction/m4-sparc-tr-adopt-20261218.json'
sha = DS.F.sha


def rb(p):
    return open(p, 'rb').read()


def view(p):
    d = rb(p)
    return CKD.obj_view(macho_obj.parse(d), d)[0]


def norm(b):
    """a compiler message with the line numbers removed."""
    return re.sub(rb':\d+:', b':N:', b)


def runs_of(rid):
    return [l for l in open(R + rid + '/run.cmd').read().split('\n') if l.startswith('RUN ')]


def integrity(rid, stage):
    """the collected run: ended, inputs unchanged and equal to the stage, tools as expected, all statuses 0, outputs as listed."""
    d = R + rid + '/'
    exp = open(d + 'input.expected').read()
    ent = {l.split(' ')[2]: l.split(' ')[0] for l in exp.split('\n') if l}
    names = [l.split()[1] for l in open(d + 'run.cmd').read().split('\n') if l.startswith('EXPECT ')]
    st = [l.split() for l in open(d + 'out/_log/status').read().splitlines()]
    n = len(runs_of(rid))
    c = collections.OrderedDict()
    c['ended'] = not os.path.exists(d + 'FAILED') and open(d + 'DONE').read().split() == [rid, str(n)]
    c['inputs'] = open(d + 'input.actual').read() == exp == open(d + 'input.actual2').read()
    c['inputs_are_stage'] = {k[4:]: h for k, h in ent.items() if k.startswith('src/')} == P.walk(stage)
    c['tools'] = open(d + 'tools.actual').read() == open(d + 'tools.expected').read() == open(KSA.TOOLS_REF).read()
    c['status'] = len(st) == n and all(x[1] == '0' for x in st)
    c['outputs'] = VA.output_manifest_ok(R + rid, names)
    c['commands'] = [l for l in open(R + 'tools/' + rid + '.cmd').read().split('\n') if l.startswith('RUN ')] == runs_of(rid)
    return c, names


def pairs(base, new, want, skip=()):
    """(object, code view equal) for the objects of the run new against base; both source texts pinned through pre1020.json."""
    tab = json.load(open(T.TABLE))['files']
    out = []
    for l in runs_of(new):
        if ' -c ' not in l:
            continue
        w = l.split()
        o, src = os.path.basename(w[-1]), w[w.index('-c') + 1][4:]
        if o in skip:
            continue
        a, b = sha(R + base + '/src/' + src), sha(R + new + '/src/' + src)
        ent = [p for p, e in tab.items() if e['pre_sha256'] == a and e['post_sha256'] == b and '07_kernel' in p and p.endswith(src[4:])]
        bl = [x for x in runs_of(base) if x.endswith('/' + o) and ' -c ' in x]
        out.append(dict(object=o, source=sorted(ent), same_command=len(bl) == 1 and bl[0] == l, code_equal=view(R + base + '/out/' + o) == view(R + new + '/out/' + o)))
    return out, len(out) == want and all(x['source'] and x['same_command'] and x['code_equal'] for x in out)


def cmd_compare(outp):
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    S['fingerprints_ok'] = len({rb(p) for p in FP}) == 1 and rb(FP[0]) == rb('08_build/artifacts/m3p1018/tools-post.txt')
    tab = json.load(open(T.TABLE))
    S['texts_ok'] = (len(tab['files']) == 23 and all(sha(p) == e['post_sha256'] and N.PRE[p] == e['pre_sha256'][:8] and f(T.restore_text(rb(p), e).decode('latin1')).encode('latin1') == rb(p)
                                                     for p, f in N.plan() for e in [tab['files'][p]])
                     and open(T.DIHELP_S).read() == DS.generate(*DS.original(O)) and not os.path.exists(T.DIHELP_C))
    S['tokens_ok'] = all(SS.tokens(T.restore_text(rb(p), e).decode('latin1')) == SS.tokens(rb(p).decode('latin1')) for p, e in tab['files'].items())
    m = json.load(open(STAGE + '.manifest.json'))
    S['stage_ok'] = (m['plan'] == 1020 and len(m['files']) == 932 and len(m['precheck']) == 35 and all(x['ok'] for x in m['precheck'])
                     and P.walk(STAGE) == {e[0]: e[2] for e in m['files']} and all(sha(e[1]) == e[2] for e in m['files'] if e[1].startswith('07_kernel/v183.34/sparc/')))
    g, g18 = json.load(open(GATES)), json.load(open(GATES1018))
    S['gates_ok'] = g['plan'] == 1020 and set(g['gates']) == set(g18['gates']) | {'sparc1018'} and len(g['gates']) == 89 and all(v['ok'] for v in g['gates'].values())
    S['run'], names = integrity(RUN, STAGE)
    a, b = runs_of(BASE), runs_of(RUN)
    S['commands_ok'] = len(a) == len(b) == 558 and [x.replace(PB, PX).replace('libc/dihelp.c', 'libc/dihelp.s') for x in a] == b and len(names) == 280
    changed = {'src/' + k for k in SS.NOTICE1020}
    cnt = collections.Counter()
    bad, rows = [], []
    for i, l in enumerate(b):
        w = l.split()
        src = w[w.index('-c') + 1] if '-c' in w else w[-1]
        la, lb = VA.log(R + BASE + '/out/_log', i), VA.log(R + RUN + '/out/_log', i)
        kind = 'dihelp' if src == 'src/' + DS.REL else 'notice' if src in changed else 'same'
        if kind == 'same' and la != lb or kind == 'notice' and [norm(x) for x in la] != [norm(x) for x in lb] or kind == 'dihelp' and lb[0] != b'':
            bad.append([i, 'log', src])
        if '-c' not in w:
            continue
        cnt[kind] += 1
        o = os.path.basename(w[-1])
        x, y = R + BASE + '/out/' + o.replace(PX, PB), R + RUN + '/out/' + o
        if kind == 'same' and rb(x) != rb(y):
            bad.append([i, 'object', src])
        if kind == 'notice':
            rows.append(dict(object=o, source=src, code_equal=view(x) == view(y), file_equal=rb(x) == rb(y)))
        if kind == 'dihelp':
            S['dihelp'] = DS.check(O, y)
    S['cohort'] = dict(counts=dict(cnt), bad=bad, notice=rows)
    S['cohort_ok'] = dict(cnt) == dict(same=268, notice=11, dihelp=1) and not bad and all(x['code_equal'] for x in rows)
    S['other'] = collections.OrderedDict()
    ok = True
    for base, new, want in X86 + M68K:
        r, k = pairs(base, new, want, ('L2_183__unix_startup.o',) if new.endswith('x86-n1') else ())
        c, _ = integrity(new, R + 'tools/' + new + '-stage')
        S['other'][new] = dict(base=base, objects=r, run=c, ok=k and all(c.values()))
        ok = ok and S['other'][new]['ok']
    S['other_ok'] = ok and sorted(x['source'][0] for v in list(S['other'].values())[:2] for x in v['objects']) == sorted(p for p in N.PRE if p.startswith('07_kernel/src/'))
    pv, md = open(T.PROV, encoding='utf-8').read(), open(T.MODS, encoding='utf-8').read()
    pr = {l.split('\t')[0]: l.split('\t') for l in pv.split('\n') if T.TAG in l}
    S['documents_ok'] = (set(pr) == set(tab['files']) | {T.DIHELP_S} and all(len(c) == 7 and c[5].endswith('file SHA-256 ' + sha(p)) and REC in c[6] for p, c in pr.items())
                         and T.DIHELP_C not in {l.split('\t')[0] for l in pv.split('\n')} and len([l for l in md.split('\n') if T.TAG in l]) == 24
                         and any(l.startswith('| D358 | 사용자 확정 |') for l in open('02_plan/DECISIONS.md', encoding='utf-8')))
    keys = [k for k in S if k.endswith('_ok')]
    S['accepted'] = bool(all(S[k] is True for k in keys) and all(S['run'].values()) and S['dihelp']['ok'])
    L = json.load(open(REC1018))['summary']['m4_ledger']
    S['m4_ledger'] = dict(accepted=L['accepted'], by_grade=L['by_grade'], note='unchanged by plan 1020')
    files = sorted(tab['files']) + [T.DIHELP_S, T.TABLE.replace(os.getcwd() + '/', ''), STAGE + '.manifest.json', GATES, REC1018] + FP
    files += [R + r + '/' + f for r in (BASE, RUN, 's6ln-g1a', 'm4p1020-x86-n1', 'm4p1020-x86-n2', 'm4p1020-m68k-a0', 'm4p1020-m68k-n1') for f in ('run.cmd', 'output.manifest')]
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=1020, decisions=['D358'], run=RUN, inputs={x: sha(x) for x in files},
                   tools={x: sha(os.path.join(here, x)) for x in ('m4_sparc_ntadopt.py', 'notice1020.py', 'pre1020_tree.py', 'm4_sparc_dihs.py', 'm4_sparc_fronttail.py',
                                                                  'm4_sparc_ckd.py', 'stage_sparc.py', 'macho_obj.py', 'l1_sparc.py', 'l1_compare.py')},
                   limits='compile only, no link and no boot; comments and provenance only, plus dihelp.s for dihelp.c; equal text is measured, not who copied it; '
                          'the 274 authored rows outside the SPARC overlay are not measured; license judgement is the user\'s (D017)', summary=S), open(outp, 'w'), indent=1)
    print(json.dumps({k: S[k] for k in keys + ['accepted', 'cohort']}, indent=1))
    print('run', all(S['run'].values()), 'dihelp', S['dihelp']['ok'], {k: v['ok'] for k, v in S['other'].items()})
    return S['accepted']


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] != 'compare':
        sys.exit(__doc__)
    sys.exit(0 if cmd_compare(sys.argv[2]) else 1)
