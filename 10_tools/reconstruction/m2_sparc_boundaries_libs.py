#!/usr/bin/env python3
"""m2_sparc_boundaries_libs.py -- plan 802 (M2-SPARC-7): re-judge undecided plan 799 __text boundaries whose window is
one plan 801 comparison interval byte-equal to System.sparc.

  python3 10_tools/reconstruction/m2_sparc_boundaries_libs.py TABLE.tsv RECORD.json

A boundary A/B undecided in plan 799 is decided at B's first seed only when all of plan 802.2 step 1 hold:
(a) the only reason is suspect rows and the window has no unnamed entry; (b) A's last seed interval is exactly
[A last seed, B first seed) and EQUAL to System.sparc's same-name interval; (c) the image successor names and
System's successor external names are disjoint; (d) every suspect row is an unconfirmed row; (e) every direct transfer
into those rows starts at an unconfirmed row; (f) no file word and no loose sethi/or|add construction gives a row
address; (g) B's interval is EQUAL as well and the image bytes [first suspect row, B first seed) differ from the same
length just before System's B.  (a)-(f) without (g) is recorded as a candidate only.  A decision is a conditional
inference (plan 802.3), not object provenance.  Read-only apart from the outputs.
"""
import sys, os, json, csv, hashlib, struct, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
from m2_sparc_boundaries import ROW
from m2_sparc_libs import classify, intervals, call_target, branch_target, is_call, raw_dylib, stub_name, \
    IMG, IMG_SHA, SYS, SYS_SHA, INDIRECT_LOCAL, INDIRECT_ABS

LISTING = '08_build/artifacts/m2p797/otool/image.txt'
LISTING_SHA = 'f8a6ce7c6ce4585ac10c8ba63c496fc473bbf306575c5f7f8df62573d057bc68'
R797 = '09_validation/reconstruction/m2-sparc-boundaries-20261113.json'
R797_SHA = 'a57950676192db8615ae76d18f2379d964f7419831b202801180b055f73cf04c'
T799 = '06_reconstruction/sparc-text-boundaries-order.tsv'
T799_SHA = 'a95eceed31056859918e9f4e000364948b43622baba490e24694194f5f7c72d6'
R801 = '09_validation/reconstruction/m2-sparc-libs-20261113.json'
R801_SHA = 'c41e7da9968d90008a2dd23ba61d06311c9008f252bde68f8534c0959a0aaef8'
SUSPECT = 'suspect rows in window'
HORIZON = 16
NOTE = '# plan 802: plan 799 boundaries; rule_802 decides a boundary only by the System.sparc byte-equality rule (conditional inference, not object provenance)'
CONDS = ('a', 'b', 'c', 'd', 'e', 'f', 'g')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m2_sparc_boundaries_libs.py) ----
def judge(facts):
    """facts: {condition: bool} for a-g -> ('decided' | 'candidate' | 'no', failed conditions)."""
    failed = [c for c in CONDS if not facts.get(c)]
    if not failed:
        return 'decided', failed
    if failed == ['g']:
        return 'candidate', failed
    return 'no', failed


def transfer_target(w, pc):
    return call_target(w, pc) if is_call(w) else branch_target(w, pc)


def sources_ok(srcs, unconf):
    """every source of a transfer into the rows is itself an unconfirmed row."""
    return all(s in unconf for s in srcs)


def loose_sethi_hits(word_at, start, end, targets, horizon=HORIZON):
    """sethi rd (rd != g0) followed within horizon rows by or/add rd,simm13 (any destination) whose value is a target."""
    hits = []
    for a in range(start, end, 4):
        w = word_at(a)
        if w >> 30 or (w >> 22) & 7 != 4:
            continue
        rd = (w >> 25) & 31
        if not rd:
            continue
        hi = (w & 0x3fffff) << 10
        for k in range(1, horizon + 1):
            b = a + 4 * k
            if b >= end:
                break
            x = word_at(b)
            op3 = (x >> 19) & 0x3f
            if x >> 30 != 2 or op3 not in (0x00, 0x02) or not (x >> 13) & 1 or (x >> 14) & 31 != rd:
                continue
            imm = x & 0x1fff
            if op3 == 0:
                v = (hi + (imm - 0x2000 if imm & 0x1000 else imm)) & 0xffffffff
            else:
                v = hi | (imm if not imm & 0x1000 else (imm - 0x2000) & 0xffffffff)
            if v in targets:
                hits.append((a, b, v))
    return hits


def prefix_differs(tail, sread, s_b, s_lo):
    """tail bytes vs the same length just before System's B; unknown (outside the section) counts as not differing."""
    if s_b - len(tail) < s_lo:
        return False
    return sread(s_b - len(tail), len(tail)) != tail


def main(tsv_out, json_out):
    for p, h in ((IMG, IMG_SHA), (SYS, SYS_SHA), (LISTING, LISTING_SHA), (R797, R797_SHA), (T799, T799_SHA), (R801, R801_SHA)):
        assert sha(p) == h, p
    idd = open(IMG, 'rb').read()
    io = macho_obj.parse(idd)
    sd = open(SYS, 'rb').read()
    so = macho_obj.parse(sd)
    it = [s for s in io['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
    st = [s for s in so['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
    t0, tend = it['addr'], it['addr'] + it['size']

    def iread(a, n):
        assert t0 <= a and a + n <= tend
        return idd[it['offset'] + a - t0:it['offset'] + a - t0 + n]

    def sread(a, n):
        assert st['addr'] <= a and a + n <= st['addr'] + st['size']
        return sd[st['offset'] + a - st['addr']:st['offset'] + a - st['addr'] + n]

    def word_at(a):
        return struct.unpack('>I', iread(a, 4))[0]

    # listing rows (for .long)
    rows = {}
    for l in open(LISTING, encoding='latin1').read().split('\n'):
        m = ROW.match(l)                                    # the plan 797 row pattern
        if m and t0 <= int(m.group(1), 16) < tend:
            rows[int(m.group(1), 16)] = m.group(2)
    assert sorted(rows) == list(range(t0, tend, 4)), 'listing does not cover __text'

    r97 = json.load(open(R797))
    unconf = {int(x, 16) for x in r97['unconfirmed_rows']}
    usave = {int(x, 16) for x in r97['unconfirmed_save']}
    tabw = {int(t['start'], 16) + 4 * k for t in r97['tables'] for k in range(t['words'])}
    rejw = {int(t['start'], 16) + 4 * k for t in r97['summary']['rejected_tables'] for k in range(t['words'])}
    longrows = {a for a, m in rows.items() if m == '.long' and a not in tabw}
    assert len(longrows) == r97['summary']['longrows_outside_tables']
    bad_all = unconf | usave | rejw | longrows

    # symbols and intervals
    isy = [y for y in io['symbols'] if y['kind'] == 'SECT' and not y['stab'] and y['sect'] == it['index']]
    iname_at = collections.defaultdict(set)
    for y in isy:
        iname_at[y['value']].add(y['name'])
    iint = intervals(iname_at, tend)
    ssy = [y for y in so['symbols'] if y['kind'] == 'SECT' and not y['stab'] and y['sect'] == st['index']]
    saddr = {y['name']: y['value'] for y in ssy if y['ext']}
    sext_at = collections.defaultdict(set)
    sname_at = collections.defaultdict(set)
    for y in ssy:
        sname_at[y['value']].add(y['name'])
        if y['ext']:
            sext_at[y['value']].add(y['name'])
    sint = intervals(sext_at, st['addr'] + st['size'])
    secs, ind, dys = raw_dylib(sd)
    stub = [s for s in secs if s['sectname'] == '__picsymbol_stub'][0]
    symname = {y['index']: y['name'] for y in so['symbols']}

    def names_s(t):
        if stub['addr'] <= t < stub['addr'] + stub['size']:
            n = stub_name(t, stub, ind, symname)
            return {n} if n else set()
        return sname_at.get(t, set())

    def equal_name(v):
        """(name, System address, System length, class) of the first image name at v with a System counterpart."""
        for n in sorted(iname_at[v]):
            if n in saddr:
                sv = saddr[n]
                c, why, _ = classify(iread(v, iint[v]), sread(sv, sint[sv]), v, sv, lambda t: iname_at.get(t, set()), names_s)
                return n, sv, sint[sv], c
        return None

    r801 = {x['name']: x['cls'] for x in json.load(open(R801))['comparison']}

    # all direct transfers in __text (annulled slots included)
    into = collections.defaultdict(list)
    for a in range(t0, tend, 4):
        t = transfer_target(word_at(a), a)
        if t is not None:
            into[t].append(a)
    filewords = collections.defaultdict(int)
    for o in range(0, len(idd) - 3, 4):
        filewords[struct.unpack('>I', idd[o:o + 4])[0]] += 1
    jmpl_indirect = 0
    for a in range(t0, tend, 4):
        w = word_at(a)
        if w >> 30 == 2 and (w >> 19) & 0x3f == 0x38:
            rs1, i, imm = (w >> 14) & 31, (w >> 13) & 1, w & 0x1fff
            if not (i and rs1 in (15, 31) and imm in (8, 12)):
                jmpl_indirect += 1

    hdr = None
    table = []
    with open(T799) as f:
        lines = [l for l in f if not l.startswith('#')]
    rd = csv.DictReader(lines, delimiter='\t')
    hdr = rd.fieldnames
    table = list(rd)
    assert len(table) == 491 and sum(r['decided'] == '1' for r in table) == 465

    judged, regress = [], []
    for r in table:
        lo, hi = int(r['a_last_seed'], 16), int(r['b_first_seed'], 16)
        a_eq = equal_name(lo) if iint.get(lo, 0) and lo + iint[lo] == hi else None
        if r['decided'] == '1':
            if a_eq and a_eq[3] == 'EQUAL' and not (iname_at[hi] & sext_at[a_eq[1] + a_eq[2]]):
                regress.append(dict(a=r['a_run'], b=r['b_run'], name=a_eq[0], at_b_first=r['lower'] == r['upper'] == r['b_first_seed']))
            continue
        sus = sorted(a for a in bad_all if lo < a < hi)
        un = sorted(a for a in sus if a in unconf)
        srcs = sorted({s for a in un for s in into.get(a, [])})
        targets = set(un)
        whits = sum(filewords.get(a, 0) for a in un)
        shits = loose_sethi_hits(word_at, t0, tend, targets) if targets else []
        b_eq = equal_name(hi)
        facts = dict(
            a=r['reasons'] == SUSPECT and r['unnamed'] == '0',
            b=bool(a_eq) and a_eq[3] == 'EQUAL',
            c=bool(a_eq) and not (iname_at[hi] & sext_at[a_eq[1] + a_eq[2]]),
            d=bool(sus) and sus == un,
            e=sources_ok(srcs, unconf),
            f=whits == 0 and not shits,
            g=bool(b_eq) and b_eq[3] == 'EQUAL' and bool(un) and prefix_differs(iread(un[0], hi - un[0]), sread, saddr[b_eq[0]], st['addr']))
        state, failed = judge(facts)
        if a_eq:
            assert r801.get(a_eq[0]) == a_eq[3], (a_eq, r801.get(a_eq[0]))
        if b_eq:
            assert r801.get(b_eq[0]) == b_eq[3], (b_eq, r801.get(b_eq[0]))
        judged.append(dict(a=r['a_run'], b=r['b_run'], a_key=r['a_key'], b_key=r['b_key'], state=state, failed=failed, facts=facts,
                           a_interval=a_eq and dict(name=a_eq[0], system='%#x' % a_eq[1], bytes=a_eq[2], cls=a_eq[3],
                                                    system_successor=sorted(sext_at[a_eq[1] + a_eq[2]])),
                           b_interval=b_eq and dict(name=b_eq[0], cls=b_eq[3]), image_successor=sorted(iname_at[hi]),
                           suspect_rows=len(sus), unconfirmed_rows=len(un), sources=len(srcs), word_hits=whits,
                           sethi_hits=[['%#x' % x for x in h] for h in shits], old=[r['lower'], r['upper']]))
    new = {(j['a'], j['b']) for j in judged if j['state'] == 'decided'}
    cand = {(j['a'], j['b']) for j in judged if j['state'] == 'candidate'}
    out = []
    for r in table:
        o = dict(r)
        o['decided_799'] = r['decided']
        k = (r['a_run'], r['b_run'])
        if k in new:
            o['decided'], o['lower'], o['upper'] = '1', r['b_first_seed'], r['b_first_seed']
            o['rule_802'] = 'decided (suspect-row exception)'
            assert int(r['a_last_seed'], 16) < int(o['upper'], 16) <= int(r['b_first_seed'], 16)
        elif k in cand:
            o['rule_802'] = 'candidate (g failed)'
        else:
            o['rule_802'] = ''
        out.append(o)
    for r, o in zip(table, out):
        if r['decided'] == '1':
            assert (o['decided'], o['lower'], o['upper']) == ('1', r['lower'], r['upper'])
    assert all(x['at_b_first'] for x in regress)
    nd = sum(o['decided'] == '1' for o in out)
    summary = dict(boundaries=len(out), decided_799=465, decided=nd, decided_percent=round(100 * nd / len(out), 2),
                   new=sorted('%s/%s' % k for k in new), candidates=sorted('%s/%s' % k for k in cand),
                   states=dict(collections.Counter(j['state'] for j in judged)), regression=len(regress),
                   regression_at_b_first=sum(x['at_b_first'] for x in regress), longrows=len(longrows),
                   jmpl_register_indirect=jmpl_indirect)
    tools = {os.path.relpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), x)): sha(os.path.join(os.path.dirname(os.path.abspath(__file__)), x))
             for x in ('m2_sparc_boundaries_libs.py', 'm2_sparc_libs.py', 'macho_obj.py', 'm2_m68k_text_map.py')}
    rec = dict(plan=802, note=NOTE[2:], summary=summary, inputs={p: sha(p) for p in (IMG, SYS, LISTING, R797, T799, R801)},
               tools=tools, judged=judged, regression=regress)
    with open(json_out, 'w') as f:
        f.write(json.dumps(rec, indent=1, sort_keys=True) + '\n')
    with open(tsv_out, 'w') as f:
        f.write(NOTE + '\n')
        w = csv.DictWriter(f, fieldnames=hdr + ['decided_799', 'rule_802'], delimiter='\t', lineterminator='\n')
        w.writeheader()
        for o in out:
            w.writerow(o)
    print(json.dumps(summary, indent=1, sort_keys=True))


if __name__ == '__main__':
    main(*sys.argv[1:])
