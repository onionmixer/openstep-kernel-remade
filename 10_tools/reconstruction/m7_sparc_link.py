#!/usr/bin/env python3
"""m7_sparc_link.py -- plan 1095 (D416): a link of the 408 SPARC objects of m3p1093-cc with the target's ld, test objects standing for the declarations that are not found yet.

  python3 10_tools/reconstruction/m7_sparc_link.py stage DIR          objects and test sources (new directory)
  python3 10_tools/reconstruction/m7_sparc_link.py cmd OUT.cmd        command file of kr_run.py
  python3 10_tools/reconstruction/m7_sparc_link.py compare RUN OUT.json

The link order, the two groups and the names come from the record of plan 1094.  The test objects are a diagnosis: they are not part of 07 and an equal file does not
make the kernel source complete.  Sizes of the declared names are the distances in the original.
compare: header and load commands, bytes of each section, external symbols, string table, the whole file; for the first differing byte of a section its owner object.
"""
import sys, os, re, json, struct, hashlib, shutil, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import macho_obj
import m7_sparc_survey as S

SURVEY = S.VAL + 'm7-sparc-survey-1094-20261223.json'
SURVEY_SHA = 'a91832d9'
BASE = '-arch sparc -static -e _start -segaddr __TEXT 0xf0000000'
TEXT_AL = ' -sectalign __TEXT __text 1000'
DATA_AL = ' -sectalign __DATA __data 10'
# name of the result -> (options, order)
LINKS = collections.OrderedDict([('a', (BASE, 'groups')), ('b', (BASE + TEXT_AL, 'groups')), ('c', (BASE + TEXT_AL + DATA_AL, 'groups')),
                                 ('d', (BASE + TEXT_AL + DATA_AL, 'flat')), ('e', (BASE + TEXT_AL + DATA_AL, 'late'))])
# test object -> (object it stands before or after, side)
WHERE = collections.OrderedDict([('x_fptraprp', ('S4_014__APM', 1)), ('x_spurious', ('S4_011__in_cksum', 1)), ('x_options', ('S4_065__autoconf', 1)), ('x_consdev', ('L2_395__conf', 1)),
                                 ('x_scsi', ('M6__esp', 1)), ('x_nzs', ('S4_024__zs_async', 0)), ('x_type5', ('M6__PCPointer', 0)), ('x_bss', ('M6__PCPointer', 0))])
FLUSH = ('_flush_cnt', '_flush_rate', '_flush_sum')
GROUP = ('libDriver_kern', 'libkobjc')


def survey():
    assert S.sha(SURVEY).startswith(SURVEY_SHA)
    return json.loads(S.rb(SURVEY))


def commons(J):
    """{test object: [(name, size)]}"""
    size = {n: v['to_next'] for n, v in J['names'].items() if v['section'] == '__common'}
    need = [x['name'] for x in J['common']['need_other_mention']]
    out = collections.OrderedDict(x_flush=list(FLUSH), x_fptraprp=['_fptraprp'], x_options=['_options_devinfo'], x_consdev=['_consdev', '_fbdev', '_mousedev', '_rconsdev'],
                                  x_scsi=['_nscsi_devices', '_sd_root'], x_nzs=['_nzs'], x_type5=['_type5kbd_owner'])
    out['x_spurious'] = [n for n in need if n == '_fp_accrued_exceptions' or n.endswith('_spurious')]
    got = [n for v in out.values() for n in v]
    assert sorted(got) == sorted(need) and len(set(got)) == len(got)
    out['x_rest'] = sorted(n for n in size if n not in got)
    size['_type5kbd_owner'] = 8            # declared in TYPE5Keyboard already, with this size
    assert set(size) == set(n for v in out.values() for n in v)
    return collections.OrderedDict((k, [(n, size[n]) for n in v]) for k, v in out.items())


def sources(J):
    out = {k: ''.join('\t.comm %s,%d\n' % x for x in v) for k, v in commons(J).items()}
    out['x_rest'] += '\t.globl _DVMA\n_DVMA = 0xfff00000\n'
    out['x_bss'] = '\t.zerofill __DATA,__bss,x_bss_fill,60,2\n'
    return {k: '! plan 1095, test only: stands for declarations not found yet; not part of the kernel source\n' + v for k, v in out.items()}


def cmd_stage(d):
    J, objs = survey(), S.load()
    os.makedirs(os.path.join(d, 'o'))
    names = {S.base(l.split()[1]): l.split()[1] for l in S.rb(S.RUN + '/run.cmd').decode().split('\n') if l.startswith('EXPECT ')}
    h = hashlib.sha256()
    for k in sorted(objs):
        h.update(k.encode() + b' ' + hashlib.sha256(objs[k].data).hexdigest().encode() + b'\n')
    assert h.hexdigest() == J['objects_sha256']
    for k in objs:
        shutil.copyfile(os.path.join(S.ROOT, S.RUN, 'out', names[k]), os.path.join(d, 'o', k + '.o'))
    for k, t in sources(J).items():
        with open(os.path.join(d, k + '.s'), 'x') as f:
            f.write(t)
    print('objects', len(objs), 'test sources', len(sources(J)))


def order(J, how):
    """arguments of the link: 'groups' two pre-linked objects; 'flat' every object by itself; 'late' groups, all the test declarations at the end"""
    L, out, g = J['order']['link_order'], [], None
    ends = {q['first']: (q['last'], n) for q, n in zip(J['layout']['groups'], GROUP)}
    for k in L:
        if g:
            g = None if k == g else g
            continue
        a, b = [x for x, (o, s) in WHERE.items() if o == k and s == 0], [x for x, (o, s) in WHERE.items() if o == k and s == 1]
        assert not (k in ends and (a or b))
        if k in ends and how != 'flat':
            g = ends[k][0]
            out.append('stage/%s.o' % ends[k][1])
            continue
        if how == 'late':
            a, b = [x for x in a if x == 'x_bss'], []
        out += ['stage/%s.o' % x for x in a]
        out.append('stage/cmu_flush.o' if k == 'L2_146__cmu_syscalls' and how != 'late' else 'src/o/%s.o' % k)
        out += ['stage/%s.o' % x for x in b]
    if how == 'late':
        out += ['stage/x_flush.o'] + ['stage/%s.o' % x for x in WHERE if x != 'x_bss']
    return out + ['stage/x_rest.o']


def commands(J):
    L, C = J['order']['link_order'], []
    for x in sorted(sources(J)):
        C.append('/bin/as -arch sparc -o stage/%s.o src/%s.s' % (x, x))
    C.append('/bin/ld -r -o stage/cmu_flush.o src/o/L2_146__cmu_syscalls.o stage/x_flush.o')
    for q, n in zip(J['layout']['groups'], GROUP):
        C.append('/bin/ld -r -o stage/%s.o %s' % (n, ' '.join('src/o/%s.o' % k for k in L[L.index(q['first']):L.index(q['last']) + 1])))
    for n, (opt, how) in LINKS.items():
        C.append('/bin/ld %s -o stage/%s.sys %s' % (opt, n, ' '.join(order(J, how))))
        C.append('/bin/strip -x -o stage/%s.kernel stage/%s.sys' % (n, n))
    return C


def cmd_cmd(p):
    C = commands(survey())
    with open(p, 'x') as f:
        f.write('# plan 1095: SPARC link probe, test declarations (not part of 07); a link may fail, the state is in _log/status\n')
        f.write(''.join('RUN %s\n' % c for c in C) + 'EXPECT _log/status\n')
    print('commands', len(C), 'longest', max(len(c) for c in C))


def head(b):
    """header and load commands as comparable values"""
    q = struct.unpack('>7I', b[:28])
    out, o = collections.OrderedDict(header=list(q)), 28
    for i in range(q[4]):
        c, z = struct.unpack('>2I', b[o:o + 8])
        if c == 1:
            seg = b[o + 8:o + 24].split(b'\0')[0].decode()
            out['segment ' + seg] = list(struct.unpack('>8I', b[o + 24:o + 56]))
            for k in range(out['segment ' + seg][6]):
                p = o + 56 + 68 * k
                out['section %s,%s' % (seg, b[p:p + 16].split(b'\0')[0].decode())] = list(struct.unpack('>9I', b[p + 32:p + 68]))
        else:
            out['command %d' % c] = list(struct.unpack('>%dI' % ((z - 8) // 4), b[o + 8:o + z]))
        o += z
    out['zero_after_commands'] = not any(b[o:min([s['offset'] for s in macho_obj.parse(b)['sections'] if s['offset']])])
    return out


def compare_file(b, w, owner=None):
    """layers of difference between file b and the original w"""
    B, W, r = macho_obj.parse(b), macho_obj.parse(w), collections.OrderedDict()
    hb, hw = head(b), head(w)
    r['head_differs'] = {k: [hb.get(k), hw.get(k)] for k in list(hw) + [k for k in hb if k not in hw] if hb.get(k) != hw.get(k)}
    sb, sw = [{S.key(s): s for s in x['sections']} for x in (B, W)]
    r['sections'] = collections.OrderedDict()
    for g, s in sw.items():
        t = sb.get(g)
        if t is None:
            r['sections'][g] = dict(missing=True)
            continue
        e = dict(address_ok=t['addr'] == s['addr'], size_ok=t['size'] == s['size'])
        if s['flags'] & 0xff != 1:
            x, y = b[t['offset']:t['offset'] + t['size']], w[s['offset']:s['offset'] + s['size']]
            d = [i for i, (p, q) in enumerate(zip(x, y)) if p != q]
            e['differing_bytes'] = len(d) + abs(len(x) - len(y))
            if d:
                e['first'] = '%#x' % (s['addr'] + d[0])
                if owner:
                    e['owner'] = owner(g, s['addr'] + d[0])
        r['sections'][g] = e
    nb, nw = [{y['name']: (y['type'], y['value'], y['sect'], y['desc']) for y in x['symbols']} for x in (B, W)]
    bad = sorted(n for n in nw if n in nb and nb[n] != nw[n])
    r['symbols'] = dict(new=len(B['symbols']), original=len(W['symbols']), missing=sorted(set(nw) - set(nb))[:20], extra=sorted(set(nb) - set(nw))[:20], differ=len(bad), first=bad[:10],
                        same_order=[y['name'] for y in B['symbols']] == [y['name'] for y in W['symbols']])
    com = [s['index'] for s in W['sections'] if s['sectname'] == '__common'][0]
    r['common_at_original_address'] = sum(1 for n, v in nw.items() if v[2] == com and nb.get(n, (0, 0))[1] == v[1])
    d = [i for i, (p, q) in enumerate(zip(b, w)) if p != q]
    r['file'] = dict(size=[len(b), len(w)], differing_bytes=len(d) + abs(len(b) - len(w)), first_offsets=d[:8], equal=b == w, sha256=hashlib.sha256(b).hexdigest())
    return r


def cmd_compare(run, out):
    J, objs = survey(), S.load()
    P, _ = S.places(objs)
    w = S.rb(S.ORIG)
    d = os.path.join(S.ROOT, '08_build', 'runs', run)
    st = os.path.join(d, 'out')
    if not os.path.isdir(st):               # kr_run.py does not publish a run with a failed command: read stage/, each file as the target hashed it
        st = os.path.join(d, 'stage')
        assert open(os.path.join(d, 'DONE')).read().split()[0] == run and open(os.path.join(d, 'input.actual2')).read() == open(os.path.join(d, 'input.expected')).read()
        for l in open(os.path.join(d, 'output.manifest')).read().split('\n'):
            if l:
                h, z, q = l.split(' ')
                assert hashlib.sha256(open(os.path.join(d, q), 'rb').read()).hexdigest() == h, q
    cmds = [l.split(' ', 1)[1] for l in open(os.path.join(d, 'run.cmd')).read().split('\n') if l.startswith('RUN ')]
    assert cmds == commands(J), 'the run is not the one of this tool'
    status = [int(l.split()[1]) for l in open(os.path.join(st, '_log', 'status')).read().split('\n') if l]
    assert len(status) == len(cmds)

    def owner(g, a):
        q = [(P[k][g], k) for k in P if P[k].get(g) is not None and P[k][g] <= a]
        return max(q)[1] if q else None
    R = collections.OrderedDict(plan=1095, decision='D416', run=run, limits='a diagnosis with test objects for declarations and 60 bytes of __bss that have no source yet; sizes are distances of the original; an equal file is not evidence for the original link command')
    R['commands'] = [dict(tool=c.split()[0], output=c.split(' -o ')[1].split()[0], status=s, stderr=open(os.path.join(st, '_log', '%02d.err' % i), errors='replace').read()[:1500]) for i, (c, s) in enumerate(zip(cmds, status))]
    R['links'] = collections.OrderedDict()
    for n, (opt, how) in LINKS.items():
        p = os.path.join(st, n + '.kernel')
        r = collections.OrderedDict(options=opt, order=how)
        if os.path.exists(p):
            r.update(compare_file(open(p, 'rb').read(), w, owner))
        R['links'][n] = r
    R['inputs'] = {q: S.sha(q) for q in (S.ORIG, SURVEY, '08_build/runs/%s/run.cmd' % run, '08_build/runs/%s/input.expected' % run, '08_build/runs/%s/output.manifest' % run)}
    R['tools'] = {f: S.sha('10_tools/reconstruction/' + f) for f in ('m7_sparc_link.py', 'm7_sparc_survey.py', 'macho_obj.py', 'kr_run.py')}
    with open(out, 'x') as f:
        json.dump(R, f, indent=1)
        f.write('\n')
    print('status', collections.Counter(status), [(c['output'], c['stderr'][:300]) for c in R['commands'] if c['stderr'] or c['status']])
    for n, r in R['links'].items():
        if 'file' not in r:
            print(n, 'no output')
            continue
        print(n, r['order'], r['file'], 'common', r['common_at_original_address'], 'symbols', {k: v for k, v in r['symbols'].items()})
        print('   head', r['head_differs'])
        print('   sections', {g: e for g, e in r['sections'].items() if e.get('missing') or not e['address_ok'] or not e['size_ok'] or e.get('differing_bytes')})


if __name__ == '__main__':
    A = sys.argv[1:]
    F = dict(stage=(cmd_stage, 1), cmd=(cmd_cmd, 1), compare=(cmd_compare, 2))
    if not A or A[0] not in F or len(A) != F[A[0]][1] + 1:
        sys.exit(__doc__)
    F[A[0]][0](*A[1:])
