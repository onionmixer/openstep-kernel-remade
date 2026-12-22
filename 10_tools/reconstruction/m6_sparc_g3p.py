#!/usr/bin/env python3
"""m6_sparc_g3p.py -- plan 1056 (SPARC-M6-6, D394): SPARC probe of the libDriver files Kernel/IOTokenRing.m (sparc-426) and
Kernel/SCSIDiskThread.m (sparc-431) at -O3 (D393).  The 07 texts and the 13 headers they need (the 07 files the x86 runs s6l4-g2aa and s6l4-g5a used) are
staged on a copy of m3p1055-stage, with the SDK text of kernserv/queue.h in a directory of its own (public_sdk).  Three units: IOTokenRing;
SCSIDiskThread pub (public_sdk searched first, as the x86 stage g5a has the SDK text); SCSIDiskThread prv (the kernel text of the stage, a diagnosis).
The judgement is that of m6_sparc_g2p.py, in a copy of that module with this plan's units; a unit whose only open point is
literal HI22 copies in branch delay slots that L1 cannot join is followed by the register flow (rule F, plan 1056.8) and is then L1_RESOLVED_MATCH (D189).  Nothing in 07 is changed.  SPARC only, compile only.
  python3 10_tools/reconstruction/m6_sparc_g3p.py stage NN | cmd NN | compare NN RECORD.json
"""
import sys, os, json, collections, shutil, csv, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m5_sparc_probe as P
import m6_sparc_lkp as K
import m6_sparc_lkadopt as A

ROOT, R, sha, rb, it, TSV, RUNIN = K.ROOT, K.R, K.sha, K.rb, K.it, K.TSV, K.RUNIN
BASE = R + 'tools/m3p1055-stage'
BASE_SHA = 'afb19bfab7f256306209af50acacf9e5d5bcce4058dd5d7003679f8b3c743163'
ROWS = ('06_reconstruction/sparc-objects.tsv', '7aa8214b7a0a25bf64b5b9932215566210ef8dac76b04fc206b6dfc94703ed61')
UNITS = collections.OrderedDict((('IOTokenRing', ('sparc-426', 'objc')), ('SCSIDiskThread', ('sparc-431', 'objccat'))))
LINES = (('IOTokenRing', ''), ('SCSIDiskThread', 'pub'), ('SCSIDiskThread', 'prv'))
REL = {u: 'src/driverkit/libDriver/Kernel/%s.m' % u for u in UNITS}
HDR, QUEUE = 'components/driverkit-1/driverkit/', 'public_sdk/kernserv/queue.h'
ADDED = {REL[u]: '07_kernel/' + REL[u] for u in UNITS}
ADDED.update({HDR + h: '07_kernel/nextdev/driverkit/' + h for h in ('interruptMsg.h', 'IOTokenRing.h', 'IODisk.h', 'scsiTypes.h', 'kernelDiskMethods.h', 'align.h')})
ADDED.update({HDR + h: '07_kernel/nextdev_private/driverkit/' + h for h in ('SCSIDiskPrivate.h', 'SCSIDisk.h', 'SCSIDiskTypes.h', 'SCSIDiskThread.h', 'SCSIStructInlines.h', 'volCheck.h')})
ADDED['src/bsd/dev/scsireg.h'] = '07_kernel/nextdev/bsd/dev/scsireg.h'
ADDED[QUEUE] = '07_kernel/nextdev/kernserv/queue.h'
X86 = (('s6l4-g2aa', 'f81599b8afb144936ec3fadc8eb3e14d92da1e8d672225ac2b9667e58c44f1b2'), ('s6l4-g5a', '6fc36b804c79d5129bc8e66542c9bb45471efd8a6f8bb52df209d4aef9d01cf2'))


def stage_dir(nn):
    return R + 'tools/m6p1056-%s-stage' % it(nn)


def rid(nn):
    return 'm6p1056-sparc-%s' % it(nn)


def out(nn, u, v):
    return 'P1056%s__%s%s.o' % (it(nn), u, '_' + v if v else '')


def added_sha():
    """the added files with the SHA-256 the x86 runs had at the same path (QUEUE: at src/kernserv/queue.h of g5a)."""
    ent = {}
    for run, h in reversed(X86):
        p = R + run + '/input.expected'
        assert sha(p) == h, p
        ent.update({l.split(' ', 2)[2]: l.split(' ', 2)[0] for l in open(os.path.join(ROOT, p)).read().split('\n') if l})
    g5 = {l.split(' ', 2)[2]: l.split(' ', 2)[0] for l in open(os.path.join(ROOT, R + 's6l4-g5a/input.expected')).read().split('\n') if l}
    d = {k: (g5['src/src/kernserv/queue.h'] if k == QUEUE else ent['src/' + k]) for k in ADDED}
    assert len(d) == 16 and all(sha(ADDED[k]) == h for k, h in d.items())
    return d


def manifest(nn):
    assert sha(BASE + '.manifest.json') == BASE_SHA
    f = {e[0]: list(e) for e in json.load(open(os.path.join(ROOT, BASE + '.manifest.json')))['files']}
    for k, h in added_sha().items():
        assert k not in f, k
        f[k] = [k, ADDED[k], h]
    assert len(f) == 984
    return dict(plan=1056, iteration=it(nn), base=BASE, base_manifest_sha256=BASE_SHA, replaced=[], added=sorted(ADDED), files=[f[k] for k in sorted(f)])


def stage_check(nn):
    m = manifest(nn)
    assert json.load(open(stage_dir(nn) + '.manifest.json')) == m
    w = P.walk(stage_dir(nn))
    assert w == {e[0]: e[2] for e in m['files']}
    return w


def stage(nn):
    os.chdir(ROOT)
    st, m = stage_dir(nn), manifest(nn)
    assert not os.path.exists(st) and not os.path.exists(st + '.manifest.json')
    shutil.copytree(BASE, st, symlinks=False)
    for k in sorted(ADDED):
        q = os.path.join(st, k)
        os.makedirs(os.path.dirname(q), exist_ok=True)
        with open(q, 'xb') as f:
            f.write(rb(ADDED[k]))
        os.chmod(q, 0o644)
    with open(st + '.manifest.json', 'x') as f:
        json.dump(m, f, indent=1)
    print('stage', st, len(stage_check(nn)))


def lines(nn):
    """RUNIN -M and compile lines: the x86 argv with -arch sparc and the output name changed; pub has one more -I, before the others."""
    assert sha(TSV[0]) == TSV[1]
    rows = {r['object']: r for r in csv.DictReader(open(os.path.join(ROOT, TSV[0])), delimiter='\t')}
    runs, exps = [], []
    for u, v in LINES:
        r = rows['x86-' + u]
        a, tail = r['argv'], ' -c Kernel/%s.m -o @R/stage/F__%s.o' % (u, u)
        assert r['runin_dir'] == RUNIN and r['source'] == ADDED[REL[u]] and r['grade'] == 'A', u
        assert a.startswith('/bin/cc -arch i386 ') and a.count(' -arch i386 ') == 1 and a.endswith(tail) and a.count(' -O3 ') == 1 and '-fwritable-strings' not in a, u
        c = a[:-len(tail)].replace(' -arch i386 ', ' -arch sparc ')
        if v == 'pub':
            c = c.replace(' -I@R/src/generated ', ' -I@R/src/public_sdk -I@R/src/generated ', 1)
            assert c.index('-I') == c.index('-I@R/src/public_sdk')
        runs.append('RUNIN %s %s -M Kernel/%s.m' % (RUNIN, c, u))
        runs.append('RUNIN %s %s -c Kernel/%s.m -o @R/stage/%s' % (RUNIN, c, u, out(nn, u, v)))
        exps.append('EXPECT ' + out(nn, u, v))
    return runs, exps


def cmd(nn):
    import kr_run
    os.chdir(ROOT)
    stage_check(nn)
    p = R + 'tools/' + rid(nn) + '.cmd'
    runs, exps = lines(nn)
    with open(p, 'x') as f:
        f.write('# plan 1056 (D394) %s: IOTokenRing.m and SCSIDiskThread.m for SPARC at -O3, from %s\n' % (it(nn), stage_dir(nn)) + '\n'.join(runs + exps) + '\n')
    r, e = kr_run.parse_cmdfile(p)
    assert len(r) == len(runs) == 6 and len(e) == len(exps) == 3
    print('wrote', p, len(runs), len(exps))


def judge_module(nn, v):
    """a copy of m6_sparc_g2p of its own with the units, paths and names of this plan."""
    s = importlib.util.spec_from_file_location('m6_sparc_g2p_1056' + v, os.path.join(HERE, 'm6_sparc_g2p.py'))
    J = importlib.util.module_from_spec(s)
    s.loader.exec_module(J)
    J.UNITS, J.REL, J.ADDED, J.HDR, J.rid = UNITS, REL, ADDED, HDR, rid
    J.out = lambda nn_, u: out(nn_, u, v)
    return J


LIT_REASON = 'literal without a joined HI22/LO10'
ALU_WRITES = set(range(0x00, 0x27 + 1)) - {0x09, 0x0d, 0x19, 0x1d}          # add .. mulscc, sll, srl, sra: read rs1 (rs2), write rd
LOADS, STORES = {0x00, 0x01, 0x02, 0x09, 0x0a}, {0x04, 0x05, 0x06}          # ld ldub lduh ldsb ldsh; st stb sth


def regs(w):
    """(registers read, register written or None) of a SPARC V8 integer instruction; None for any other instruction."""
    op, rd, op3, rs1, i, rs2 = w >> 30, w >> 25 & 31, w >> 19 & 63, w >> 14 & 31, w >> 13 & 1, w & 31
    if op == 0 and w >> 22 & 7 == 4:
        return set(), rd
    if (op == 2 and op3 in ALU_WRITES) or (op == 3 and op3 in LOADS):
        return {rs1} | (set() if i else {rs2}), rd
    if op == 3 and op3 in STORES:
        return {rs1, rd} | (set() if i else {rs2}), None
    return None


def flow(word, a, limit=400):
    """follow the register the sethi at a writes, from its branch delay slot along every path until it is written again.
    word(offset) -> instruction.  Returns (sorted offsets of the instructions that read it, None) or (None, reason)."""
    def bicc(w):
        return w >> 30 == 0 and w >> 22 & 7 == 2

    def target(p, w):
        d = w & 0x3fffff
        return p + 4 * (d - ((d >> 21) << 22))

    def after(p, w):
        """(offsets reached with the delay slot executed, offset reached without it or None) of the Bicc w at p."""
        c, an = w >> 25 & 15, w >> 29 & 1
        if c == 8:
            return ([], target(p, w)) if an else ([target(p, w)], None)
        if c == 0:
            return ([], p + 8) if an else ([p + 8], None)
        return ([target(p, w)], p + 8) if an else ([target(p, w), p + 8], None)
    rd = word(a) >> 25 & 31
    if not bicc(word(a - 4)) or regs(word(a)) != (set(), rd) or rd == 0:
        return None, 'not a sethi in a branch delay slot'
    if bicc(word(a - 8)) or word(a - 8) >> 30 == 1:
        return None, 'the branch is itself in a delay slot'
    todo, seen, use = [(p, False) for p in after(a - 4, word(a - 4))[0]], set(), set()
    if not todo:
        return None, 'the delay slot is never executed'
    while todo:
        p, used = todo.pop()
        if (p, used) in seen:
            continue
        seen.add((p, used))
        if len(seen) > limit:
            return None, 'limit'
        w = word(p)
        nxt = [p + 4]
        q = p
        skip = None
        if bicc(w) or w >> 30 == 1:
            q = p + 4
            if bicc(w):
                nxt, skip = after(p, w)
            else:
                nxt = None
            w = word(q)
            if skip is not None:
                todo.append((skip, used))
            if nxt == []:
                continue
        r = regs(w)
        if r is None:
            return None, 'instruction not decoded at %#x' % q
        if rd in r[0]:
            use.add(q)
            used = True
        if r[1] == rd:
            continue
        if nxt is None:
            if not used:
                return None, 'call at %#x before a consumer' % p
            continue
        todo += [(x, used) for x in nxt]
    return (sorted(use), None) if use else (None, 'no consumer')


def rule_f(x, consumers, lo, field, check):
    """x = dict(a, lit, scattered, field); consumers = offsets; lo = {offset: dict(lit, scattered)}; field(offset) = image LO10 field;
    check(U) = 'equal' or another word.  Returns (ok, reason, U)."""
    if x['scattered']:
        return False, 'scattered HI22', None
    if not consumers:
        return False, 'no consumer', None
    for c in consumers:
        if c not in lo or list(lo[c]['lit']) != list(x['lit']) or lo[c]['scattered']:
            return False, 'the consumer at %#x is not a LO10 of the same target and value' % c, None
    U = {(x['field'] << 10) | field(c) for c in consumers}
    if len(U) != 1:
        return False, 'the consumers give different addresses', None
    u = U.pop()
    return (True, 'consumers', u) if check(u) == 'equal' else (False, 'content differs', u)


def eligible(x):
    """the number of open HI22 when the only reasons of the unit are unjoined literals of __text, else None."""
    f = [f for f in x['functions'] if f['verdict'] != 'MATCH']
    n = sum(len(g['refs_unverified']) for g in x['functions'])
    ok = (n > 0 and not x['zero_fill'] and x['l1']['reasons'] == ['__TEXT,__text: unverified', '__TEXT,__text: 0 refs differ, %d unverified' % n]
          and x['reasons'] == ['l1: ' + t for t in x['l1']['reasons']] + ['function: %s MATCH_UNVERIFIED' % '/'.join(g['names']) for g in f]
          and all(g['verdict'] in ('MATCH', 'MATCH_UNVERIFIED') and g['byte_differences'] == 0 and g['refs_differ'] == 0 and set(g['refs_unverified']) <= {LIT_REASON}
                  and bool(g['refs_unverified']) == (g['verdict'] != 'MATCH') and set(g['data_sections'].values()) <= {'ok', 'literal'} for g in x['functions']))
    return n if ok else None


def open_items(img, path, placements):
    """rule F for every unjoined literal HI22 of __text: (list of results, unjoined LO10 offsets)."""
    import types
    import macho_obj
    import sparc_reloc as RL
    import l1_sparc as L
    import m5_sparc_l1resolve as B
    data = rb(path)
    ob = macho_obj.parse(data)
    s = [y for y in ob['sections'] if L.key(y) == '__TEXT,__text'][0]
    delta = {y['index']: placements[L.key(y)] - y['addr'] for y in ob['sections'] if placements.get(L.key(y)) is not None}
    base = s['addr'] + delta[s['index']]
    lo = {}
    for i, r, pr in RL.entries(s['relocs']):
        e = L.evaluate(img, ob, data, delta, s, i, r, pr)
        if e['t'] == 'LO10' and e['lit']:
            lo[e['a']] = dict(lit=e['lit'], scattered=bool(r['scattered']))
    joins, unj, lo_unj = B.literal_items(types.SimpleNamespace(img=img), path, placements)

    def word(a):
        if a < 0 or a % 4 or a + 4 > s['size']:
            raise ValueError('outside __text: %#x' % a)
        return int.from_bytes(data[s['offset'] + a:s['offset'] + a + 4], 'big')
    out_ = []
    for x in unj:
        c, why = flow(word, x['a'])
        ok, why, U = rule_f(x, c, lo, lambda a: int.from_bytes(img.read(base + a, 4), 'big') & RL.MASK['LO10'], lambda u: L.lit_check(img, ob, data, x['lit'][0], x['lit'][1], u)[0]) if c else (False, why, None)
        out_.append(dict(hi=hex(x['a']), lit=x['lit'], image_field=hex(x['field']), consumers=[hex(a) for a in c or []], U=hex(U) if U is not None else None, ok=ok, why=why))
    return out_, lo_unj


def resolve(img, x, path):
    """the L1_RESOLVED step; the first status and reasons stay in the record."""
    x['first_status'], x['first_reasons'] = x['status'], list(x['reasons'])
    n = eligible(x)
    if x['status'] != 'not supported' or n is None:
        return
    pl = {k: int(a, 16) for k, a in x['placements'].items() if a}
    x['rule_f'], lo = open_items(img, path, pl)
    if len(x['rule_f']) == n and not lo and all(t['ok'] for t in x['rule_f']):
        x['status'], x['reasons'] = 'L1_RESOLVED_MATCH' + (', COMMON allocation unverified' if x['commons'] else ''), []


def compare(nn, outp):
    import macho_obj
    import l1_sparc as L
    import objc_sparc_place as Q
    import m5_sparc_dfp as DF
    os.chdir(ROOT)
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    assert sha(P.IMG['sparc']) == P.IMG_SHA['sparc'] and sha(ROWS[0]) == ROWS[1]
    man = stage_check(nn)
    rows = {w[0]: (int(w[5], 16), int(w[8], 16)) for w in (l.split('\t') for l in open(ROWS[0]).read().split('\n')) if w[0] in [x[0] for x in UNITS.values()]}
    run, names = A.integrity(rid(nn), stage_dir(nn))
    runs, exps = lines(nn)
    run['derived_commands'] = K.run_lines(rid(nn)) == runs and ['EXPECT ' + x for x in names] == exps
    img = L.Image(P.IMG['sparc'])
    o = macho_obj.parse(rb(P.IMG['sparc']))
    g, recs = DF.orig_symbols(o), Q.image_records(img)
    units = collections.OrderedDict()
    for n, (u, v) in enumerate(LINES):
        x = judge_module(nn, v).judge(img, o, g, man, nn, n, u, recs, rows)
        x['queue_h'] = [d for d in x['deps'] if d.endswith('/queue.h')]
        want = {'': None, 'pub': QUEUE, 'prv': 'src/kernserv/queue.h'}[v]
        if want and [d for d in x['queue_h'] if 'kernserv' in d] != [want]:
            x['reasons'].append('kernserv/queue.h')
            x['status'] = 'not supported'
        resolve(img, x, R + rid(nn) + '/out/' + out(nn, u, v))
        units[u + ('_' + v if v else '')] = x
    d = R + rid(nn) + '/'
    files = [P.IMG['sparc'], BASE + '.manifest.json', stage_dir(nn) + '.manifest.json', R + 'tools/' + rid(nn) + '.cmd', d + 'run.cmd', d + 'output.manifest', TSV[0], ROWS[0]] + [R + x + '/input.expected' for x, _ in X86]
    rec = dict(plan=1056, decision='D394', iteration=it(nn), level='-O3', run=rid(nn), stage=stage_dir(nn), inputs={x: sha(x) for x in files}, added={k: [ADDED[k], h] for k, h in added_sha().items()},
               tools={t: sha(os.path.join(HERE, t)) for t in ('m6_sparc_g3p.py', 'm6_sparc_g2p.py', 'm6_sparc_lkp.py', 'm6_sparc_lkadopt.py', 'm5_sparc_l1resolve.py', 'objc_sparc_place.py', 'objc_meta_sparc.py', 'l1_sparc.py',
                                                             'l1_compare.py', 'macho_obj.py', 'sparc_reloc.py', 'm5_sparc_probe.py', 'm5_sparc_dfp.py', 'm5_sparc_vuadopt.py', 'm4_sparc_ksadopt.py')},
               limits='a probe stage only, nothing in 07 is changed or accepted; COMMON size, alignment and owner are not verified; literal sections are checked through the references to them, not byte for byte; rule F does not tell two addresses with equal contents apart',
               integrity=run, units=units, status={u: x['status'] for u, x in units.items()})
    with open(outp, 'x') as f:
        f.write(json.dumps(rec, indent=1, sort_keys=True) + '\n')
    for u, x in units.items():
        print('%-20s %s | %s' % (u, x['status'], x['reasons'][:14]))
    print('integrity', all(run.values()), dict(run))
    return all(run.values()) and all(units[u]['status'] != 'not supported' for u in ('IOTokenRing', 'SCSIDiskThread_pub'))


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] in ('stage', 'cmd'):
        {'stage': stage, 'cmd': cmd}[a[0]](a[1])
    elif len(a) == 3 and a[0] == 'compare':
        sys.exit(0 if compare(a[1], a[2]) else 1)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
