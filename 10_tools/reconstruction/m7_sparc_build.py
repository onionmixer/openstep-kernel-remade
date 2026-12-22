#!/usr/bin/env python3
"""m7_sparc_build.py -- plan 1097 (D418): the SPARC kernel built from 07 in one run: the 408 compile commands, two pre-links, the link and strip.

  python3 10_tools/reconstruction/m7_sparc_build.py cmd BASE.cmd OLDPREFIX NEWPREFIX OUT.cmd
  python3 10_tools/reconstruction/m7_sparc_build.py compare RUN PREFIX OUT.json

cmd: the lines of BASE.cmd (m3p1093-cc) with the new prefix, then the link of plan 1096, arrangement B; the link order is that of the plan 1094 record.
compare: every command ended with 0; each object against the object of m3p1093-cc and, for the 14 changed ones, of the plan 1096 run; the linked file
against the original kernel.
"""
import sys, os, re, json, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m7_sparc_survey as S
import m7_sparc_link as K
import m7_sparc_decl as D

PROBE = 'm7p1096-ln5'


def link_commands(J, pre):
    at = lambda k: 'stage/%s%s.o' % (pre, k)
    O, out, g, C = J['order']['link_order'], [], None, []
    ends = {q['first']: (q['last'], n) for q, n in zip(J['layout']['groups'], K.GROUP)}
    for q, n in zip(J['layout']['groups'], K.GROUP):
        C.append('/bin/ld -r -o stage/%s.o %s' % (n, ' '.join(at(k) for k in O[O.index(q['first']):O.index(q['last']) + 1])))
    for k in O:
        if g:
            g = None if k == g else g
        elif k in ends:
            g = ends[k][0]
            out.append('stage/%s.o' % ends[k][1])
        else:
            out.append(at(k))
    return C + ['/bin/ld %s -o stage/k.sys %s' % (D.OPT['B'], ' '.join(out)), '/bin/strip -x -o stage/k.kernel stage/k.sys']


def lines(base, old, new):
    L = [l for l in S.rb(base).decode().split('\n') if l and not l.startswith('#')]
    assert L[0] == 'ABSROOT sparc' and all(l.split()[0] in ('ABSROOT', 'RUN', 'RUNIN', 'EXPECT') for l in L)
    L = [l.replace('stage/' + old, 'stage/' + new).replace('EXPECT ' + old, 'EXPECT ' + new) for l in L]
    assert not any(old in l for l in L)
    run, exp = [l for l in L if l.startswith(('RUN ', 'RUNIN '))], [l for l in L if l.startswith('EXPECT ')]
    J = K.survey()
    assert all(l.startswith('EXPECT ' + new) for l in exp), 'prefix'
    assert sorted(l.split()[1][len(new):-2] for l in exp) == sorted(J['order']['link_order'])
    return [L[0]] + run + ['RUN ' + c for c in link_commands(J, new)] + exp + ['EXPECT %s' % x for x in ('libDriver_kern.o', 'libkobjc.o', 'k.sys', 'k.kernel')]


def cmd_cmd(base, old, new, out):
    L = lines(base, old, new)
    with open(out, 'x') as f:
        f.write('# plan 1097 (D418): the lines of %s (prefix renamed), then the link of the plan 1096 arrangement B\n' % os.path.basename(base) + '\n'.join(L) + '\n')
    print('commands', sum(l.startswith('RUN') for l in L), 'expected files', sum(l.startswith('EXPECT ') for l in L), 'longest', max(len(l) for l in L))


def same(a, b):
    return D.content(a) == D.content(b) and D.ext(a) == D.ext(b)


def cmd_compare(run, pre, out):
    d = '08_build/runs/%s/' % run
    cm = [l for l in S.rb(d + 'run.cmd').decode().split('\n') if l.startswith('RUN')]
    st = [l.split() for l in S.rb(d + 'out/_log/status').decode().split('\n') if l]
    want = [l for l in lines(D.CMD, D.PRE, pre) if l.startswith('RUN')]
    R = collections.OrderedDict(plan=1097, decision='D418', run=run, limits='equality of the file proves neither the original text nor the original commands; places, types and meaning of the declarations of plan 1096 are not proved')
    R['commands'] = dict(number=len(cm), as_the_tool_writes=cm == want, status_rows=len(st), in_order=[int(x[0]) for x in st] == list(range(len(cm))), nonzero=[x for x in st if x[1] != '0'])
    J, ch = K.survey(), D.changed('B')
    keys = J['order']['link_order']
    linked = [os.path.basename(x)[len(pre):-2] for c in cm if c.startswith('RUN /bin/ld') for x in c.split() if x.startswith('stage/' + pre)]
    R['objects_linked_once'] = sorted(linked) == sorted(keys) and len(keys) == 408
    r = collections.OrderedDict(same_as_base=0, changed_same_as_probe=0, other=[])
    for k in keys:
        b = S.rb(d + 'out/%s%s.o' % (pre, k))
        if k in ch:
            ok = same(b, S.rb('08_build/runs/%s/out/%s.o' % (PROBE, k)))
            r['changed_same_as_probe'] += ok
        else:
            ok = same(b, S.rb(S.RUN + '/out/' + D.PRE + k + '.o'))
            r['same_as_base'] += ok
        if not ok:
            r['other'].append(k)
    R['objects'] = r
    R['kernel'] = K.compare_file(S.rb(d + 'out/k.kernel'), S.rb(S.ORIG))
    R['accepted'] = bool(R['commands']['as_the_tool_writes'] and R['commands']['in_order'] and not R['commands']['nonzero'] and len(cm) == len(st) and R['objects_linked_once'] and not r['other'] and R['kernel']['file']['equal'])
    R['inputs'] = {q: S.sha(q) for q in (S.ORIG, K.SURVEY, D.CMD, '08_build/runs/tools/m3p1097-stage.manifest.json', d + 'run.cmd', d + 'input.expected', d + 'output.manifest', '08_build/runs/%s/output.manifest' % PROBE)}
    R['tools'] = {f: S.sha('10_tools/reconstruction/' + f) for f in ('m7_sparc_build.py', 'm7_sparc_decl.py', 'm7_sparc_link.py', 'm7_sparc_survey.py', 'macho_obj.py', 'stage_sparc.py', 'kr_run.py')}
    with open(out, 'x') as f:
        json.dump(R, f, indent=1)
        f.write('\n')
    print('accepted', R['accepted'], R['commands'], dict(r), R['kernel']['file'])


if __name__ == '__main__':
    A = sys.argv[1:]
    F = dict(cmd=(cmd_cmd, 4), compare=(cmd_compare, 3))
    if not A or A[0] not in F or len(A) != F[A[0]][1] + 1:
        sys.exit(__doc__)
    F[A[0]][0](*A[1:])
