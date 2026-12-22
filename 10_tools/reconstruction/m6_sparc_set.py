#!/usr/bin/env python3
"""m6_sparc_set.py -- plan 1058 (D396): SPARC compile probe of a set of 07 files, read from a spec file (10_tools/reconstruction/m6_sparc_specs/).
The stage is a copy of the base stage with the files of the spec; each unit gets the x86 argv of its row in the build-form table with -arch sparc and
the output name changed (and, only when the spec says so, more -I first), a -M line and a compile line.  The judgement is that of m6_sparc_g2p.judge
(plan 1054) with the source directory and the module name given by the spec, its grade(), and rule F of m6_sparc_g3p (plan 1056.8) as amended (F2, plan 1058.8-1058.9).
A probe only: nothing in 07 is changed or accepted.  SPARC only, compile only.
  python3 10_tools/reconstruction/m6_sparc_set.py stage SPEC | cmd SPEC | compare SPEC RECORD.json
Spec: plan, decision, iteration, base, base_manifest_sha256, files {stage path: [source, sha256]}, replace [stage paths], units [{name, out (object name, default name), row, row_from, start (the exact address inside the first row where the file begins), kind, module,
  first_I, drop (options of the x86 line left out), swap {option of the x86 line: option used}, like [unit whose x86 line is used, source as given to cc] (for a unit without an x86 row), source (the SPARC file of the same name as given to cc), class (the class of the marker check when it is not the name), abs (true: the source is given as @ABS/<path>, the run has the line ABSROOT sparc and the original's absolute module path is the name the compiler sees; plan 1072), deps_with, deps_without, warnings (the exact lines the compile must give, @R for the run directory; default none)}]; kind: objc (class-name marker of the same name) | objccat | objc0 (module without methods) | plain (no module).
"""
import sys, os, json, collections, shutil, csv, re

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m5_sparc_probe as P
import m6_sparc_lkp as K
import m6_sparc_lkadopt as A
import m6_sparc_g2p as G2
import m6_sparc_g3p as G3

ROOT, R, NDRV, sha, rb, TSV, ROWS = K.ROOT, K.R, A.NDRV, K.sha, K.rb, K.TSV, G3.ROWS
KINDS = ('objc', 'objccat', 'objc0', 'plain', 'data', 'asm')         # data: plan 1075 (D404), an object without text; asm: plan 1076 (D405), an assembly file with literals (plan 1085: also data and bss)
ABSLINE = 'ABSROOT sparc'                                             # plan 1072 (D401)
LIMITS = ('a probe stage only, nothing in 07 is changed or accepted; COMMON size, alignment and owner and the contents and owner of zero-fill sections are not verified; '
          'literal sections are checked through the references to them, not byte for byte; rule F does not tell two addresses with equal contents apart')


def load(path):
    s = json.load(open(os.path.join(ROOT, path)))
    assert set(s) == {'plan', 'decision', 'iteration', 'base', 'base_manifest_sha256', 'files', 'replace', 'units'}
    assert os.path.basename(path) == '%d-%s.json' % (s['plan'], s['iteration']) and re.match(r'p\d\d$', s['iteration'])
    n = [u['name'] for u in s['units']]
    assert len(set(n)) == len(n) > 0 and len({out(s, u).lower() for u in s['units']}) == len(n) and all(u['kind'] in KINDS and (u['module'] is None) == (u['kind'] in ('plain', 'data', 'asm')) for u in s['units'])
    return s


def rid(s):
    return 'm6p%d-sparc-%s' % (s['plan'], s['iteration'])


def stage_dir(s):
    return R + 'tools/m6p%d-%s-stage' % (s['plan'], s['iteration'])


def out(s, u):
    return 'P%d%s__%s.o' % (s['plan'], s['iteration'], u.get('out', u['name']))


def manifest(s):
    assert sha(s['base'] + '.manifest.json') == s['base_manifest_sha256']
    f = {e[0]: list(e[:3]) for e in json.load(open(os.path.join(ROOT, s['base'] + '.manifest.json')))['files']}
    n = len(f)
    assert set(s['replace']) == set(s['files']) & set(f), 'replace'
    for k, (src, h) in s['files'].items():
        assert sha(src) == h, src
        f[k] = [k, src, h]
    assert len(f) == n + len(s['files']) - len(s['replace'])
    return dict(plan=s['plan'], iteration=s['iteration'], base=s['base'], base_manifest_sha256=s['base_manifest_sha256'], replaced=sorted(s['replace']),
                added=sorted(set(s['files']) - set(s['replace'])), files=[f[k] for k in sorted(f)])


def stage_check(s):
    m = json.load(open(os.path.join(ROOT, stage_dir(s) + '.manifest.json')))
    w = P.walk(stage_dir(s))
    assert w == {e[0]: e[2] for e in m['files']}
    f = {e[0]: e for e in json.load(open(os.path.join(ROOT, s['base'] + '.manifest.json')))['files']}
    assert sha(s['base'] + '.manifest.json') == s['base_manifest_sha256'] and set(w) == set(f) | set(s['files'])
    assert all(w[k] == (s['files'][k][1] if k in s['files'] else f[k][2]) for k in w)
    return w


def stage(s):
    os.chdir(ROOT)
    st, m = stage_dir(s), manifest(s)
    assert not os.path.exists(st) and not os.path.exists(st + '.manifest.json')
    shutil.copytree(s['base'], st, symlinks=False)
    for k in s['files']:
        q = os.path.join(st, k)
        os.makedirs(os.path.dirname(q), exist_ok=True)
        if k in s['replace']:
            os.remove(q)
        with open(q, 'xb') as f:
            f.write(rb(s['files'][k][0]))
        os.chmod(q, 0o644)
    with open(st + '.manifest.json', 'x') as f:
        json.dump(m, f, indent=1)
    print('stage', st, len(stage_check(s)))


def rows_tsv():
    assert sha(TSV[0]) == TSV[1]
    return {r['object']: r for r in csv.DictReader(open(os.path.join(ROOT, TSV[0])), delimiter='\t')}


def lines(s, table=None):
    """[(directory or None, -M line, compile line, EXPECT line, source as given to cc)] per unit."""
    table = table or rows_tsv()
    res = []
    for u in s['units']:
        n, src = u.get('like', (u['name'], None))                       # a unit without an x86 row: the line of another unit with this unit's source
        r = table['x86-' + n]
        a = r['argv'].replace(' @ABS/', ' src/src/')                    # an absolute module path: the stage file (the spec's text gives the name)
        if src:
            old = re.findall(r' -c (?:\S*/)?%s\.[cm] -o ' % re.escape(n), a)     # with or without a directory
            assert 'x86-' + u['name'] not in table and len(old) == a.count('stage/F__%s.o' % n) == 1, u['name']
            a = a.replace(old[0], ' -c %s -o ' % src).replace('stage/F__%s.o' % n, 'stage/F__%s.o' % u['name'])
        m = re.match(r'(/bin/cc -arch i386 .*) -c (\S+) -o (@R/)?stage/F__%s\.o$' % re.escape(u['name']), a)
        assert m and a.count(' -arch i386 ') == 1 and 'i386' not in a.replace(' -arch i386 ', ' ').replace(m.group(2), ''), u['name']
        cc = u.get('source', m.group(2))                                # the SPARC file of the same name in another directory
        assert os.path.basename(cc) == os.path.basename(m.group(2)), u['name']
        if u.get('abs'):                                                # plan 1072: the absolute path of the original through the link of the real machine
            assert u['abs'] is True and cc.startswith('src/src/') and not r['runin_dir'] and u['module'] == abs_path() + cc[8:], u['name']
            cc = '@ABS/' + cc[8:]
        c = m.group(1).replace(' -arch i386 ', ' -arch sparc ')
        for x in u.get('drop', []):
            assert c.count(' ' + x) == 1, x
            c = c.replace(' ' + x, '')
        for x, y in u.get('swap', {}).items():
            assert (c + ' ').count(' %s ' % x) == 1, x
            c = (c + ' ').replace(' %s ' % x, ' %s ' % y)[:-1]
        for i in reversed(u.get('first_I', [])):
            j = c.index(' -I')
            c = c[:j] + ' -I@R/src/' + i + c[j:]
        d = r['runin_dir'] or None
        h = 'RUNIN %s ' % d if d else 'RUN '
        res.append((d, h + c + ' -M ' + cc, h + c + ' -c %s -o %sstage/%s' % (cc, m.group(3) or '', out(s, u)), 'EXPECT ' + out(s, u), cc))
    return res


def abs_path():
    import kr_run
    return kr_run.ABS_PATHS[ABSLINE.split()[1]]


def flat(s):
    x = lines(s)
    return [l for t in x for l in t[1:3]], [t[3] for t in x]


def cmd(s):
    import kr_run
    os.chdir(ROOT)
    stage_check(s)
    p = R + 'tools/' + rid(s) + '.cmd'
    runs, exps = flat(s)
    top = [ABSLINE] if any(u.get('abs') for u in s['units']) else []
    with open(p, 'x') as f:
        f.write('# plan %d (%s) %s: %s for SPARC, from %s\n' % (s['plan'], s['decision'], s['iteration'], ', '.join(u['name'] for u in s['units']), stage_dir(s)) + '\n'.join(top + runs + exps) + '\n')
    r, e = kr_run.parse_cmdfile(p)
    assert r[:len(top)] == [x.split() for x in top] and len(r) - len(top) == len(runs) == 2 * len(s['units']) and len(e) == len(exps)
    print('wrote', p, len(runs), len(exps))


def deps(run_id, directory, text, absolute=False):
    """(the -M target, stage paths of the dependencies); a name outside the stage starts with '?'.  absolute (plan 1072): the prefix of ABSROOT is the stage's src/."""
    pre = NDRV + R + run_id + '/src/'
    ab = abs_path() if absolute else None
    base = directory[4:] + '/' if directory else None
    w = text.replace('\\\n', ' ').split()
    res = []
    for x in w[1:]:
        if x.startswith(pre):
            res.append(x[len(pre):])
        elif ab and x.startswith(ab):
            res.append('src/' + x[len(ab):])
        elif x.startswith('/') or base is None:
            res.append(x[4:] if x.startswith('src/') else '?' + x)
        else:
            res.append(os.path.normpath(base + x))
    return w[:1], res


def grade(x, methods):
    """(status, reasons, number of open HI22 or None): m6_sparc_g2p.grade; a unit whose only other reasons are unjoined literals of __text is open for rule F."""
    other, fs, l1 = x['checks'], x['functions'], x['l1']['reasons']
    g = lambda l, f, o: G2.grade(x['kind'], l, methods[0], methods[1], f, x['zero_fill'], x['commons'], o)
    status, reasons = g(l1, fs, other)
    n = sum(len(f['refs_unverified']) for f in fs)
    two = ['__TEXT,__text: unverified', '__TEXT,__text: 0 refs differ, %d unverified' % n]
    ok = (status == 'not supported' and n > 0 and not other and all(l1.count(t) == 1 for t in two)
          and all(set(f['refs_unverified']) <= {G3.LIT_REASON} and f['byte_differences'] == 0 and f['refs_differ'] == 0 and f['verdict'] in ('MATCH', 'MATCH_UNVERIFIED')
                  and set(f['data_sections'].values()) <= {'ok', 'literal'} | ({'unverified'} if x['zero_fill'] else set()) for f in fs))
    if ok:      # the same unit without the open literals must pass grade(); a function with only open literals counts as MATCH
        gs = [dict(f, refs_unverified=[], verdict='MATCH' if f['refs_unverified'] and set(f['data_sections'].values()) <= {'ok', 'literal'} else f['verdict']) for f in fs]
        ok = g([t for t in l1 if t not in two], gs, [])[1] == []
    return status, reasons, n if ok else None


def flow(word, a, plain=False, limit=400):
    """rule F2: the readers of the register the sethi at a writes, from its branch delay slot along every path until it is written again or its window is left.
    word(offset) -> instruction.  Returns (sorted offsets, None) or (None, reason).  Unlike m6_sparc_g3p.flow a call does not end a path: %l and %i are kept by the
    callee; a register the callee may write is followed too, and there only a read of a return value (%o0, %o1; not through an address with a LO10: see open_items) is allowed.
    plain: the sethi is an ordinary instruction outside delay slots (rule J), followed from the next one."""
    bicc = lambda w: w >> 30 == 0 and w >> 22 & 7 == 2
    leaves = lambda w: w >> 30 == 1 or w >> 30 == 0 and w >> 22 & 7 in (2, 6, 7) or w >> 30 == 2 and w >> 19 & 63 in (0x38, 0x39, 0x3a)

    def after(p, w):
        """(offsets reached with the delay slot executed, offset reached without it or None) of the Bicc w at p."""
        d, c, an = w & 0x3fffff, w >> 25 & 15, w >> 29 & 1
        t = p + 4 * (d - ((d >> 21) << 22))
        if c in (0, 8):
            z = t if c else p + 8
            return ([], z) if an else ([z], None)
        return ([t], p + 8) if an else ([t, p + 8], None)
    h = word(a)
    rd = h >> 25 & 31
    if (leaves(word(a - 4)) if plain else not bicc(word(a - 4))) or h >> 30 != 0 or h >> 22 & 7 != 4 or rd == 0:
        return None, 'not a sethi in a branch delay slot'
    if not plain and leaves(word(a - 8)):
        return None, 'the branch is itself in a delay slot'
    if rd in (5, 6, 7, 14, 15, 30, 31):
        return None, 'register not followed'
    kept = rd >= 16
    todo, seen, use, late = [(p, False) for p in ([a + 4] if plain else after(a - 4, word(a - 4))[0])], set(), set(), set()
    if not todo:
        return None, 'the delay slot is never executed'
    while todo:
        p, called = todo.pop()
        if (p, called) in seen:
            continue
        seen.add((p, called))
        if len(seen) > limit:
            return None, 'limit'
        w, q, nxt = word(p), p, [p + 4]
        if w == 0x81c7e008:                                     # ret; its slot must be a restore: the window with %o and %l is left
            s = word(p + 4)
            if s >> 30 != 2 or s >> 19 & 63 != 0x3d or not 8 <= rd <= 23:
                return None, 'return not followed at %#x' % p
            if rd == s >> 14 & 31 or not s >> 13 & 1 and rd == s & 31:
                (late if called else use).add(p + 4)
            continue
        if bicc(w):
            nxt, skip = after(p, w)
            if skip is not None:
                todo.append((skip, called))
            if not nxt:
                continue
            q = p + 4
        elif w >> 30 == 1:
            if word(p + 8) >> 22 == 0:
                return None, 'call with a structure result at %#x' % p
            q, nxt = p + 4, [p + 8]
        if q != p and leaves(word(q)):
            return None, 'control transfer in a delay slot at %#x' % q
        r = G3.regs(word(q))
        if r is None:
            return None, 'instruction not decoded at %#x' % q
        if rd in r[0]:
            (late if called else use).add(q)
        if r[1] == rd:
            continue
        todo += [(x, called or w >> 30 == 1 and not kept) for x in nxt]
    if late and rd not in (8, 9):
        return None, 'read after a call at %#x' % min(late)
    return (sorted(use), sorted(late)) if use else (None, 'no consumer')


def flow_copies(word, h, target, limit=4000):
    """rule K (plan 1059.8): walk every path from the entry (the save) of the function of h with the set of registers that hold the value of the sethi at h, through mov copies.
    Returns (sorted offsets of its readers that are no copies, None) or (None, reason); on every path that comes to target its address register must hold the value."""
    bicc = lambda w: w >> 30 == 0 and w >> 22 & 7 == 2
    leaves = lambda w: w >> 30 == 1 or w >> 30 == 0 and w >> 22 & 7 in (2, 6, 7) or w >> 30 == 2 and w >> 19 & 63 in (0x38, 0x39, 0x3a)
    save = lambda w: w >> 30 == 2 and w >> 19 & 63 == 0x3c
    H = word(h)
    if H >> 30 != 0 or H >> 22 & 7 != 4 or leaves(word(h - 4)):
        return None, 'not a sethi outside delay slots'
    entry = h
    while not save(word(entry)):
        entry -= 4
    a = entry + 4
    todo, seen, use, met = [(a, frozenset())], set(), set(), False
    while todo:
        p, held = todo.pop()
        if (p, held) in seen:
            continue
        seen.add((p, held))
        if len(seen) > limit:
            return None, 'limit'
        w, q, nxt = word(p), p, [p + 4]
        if w == 0x81c7e008:                                     # ret; restore
            s = word(p + 4)
            if s >> 30 != 2 or s >> 19 & 63 != 0x3d or any(r > 23 for r in held) or s >> 14 & 31 in held or not s >> 13 & 1 and s & 31 in held:
                return None, 'return not followed at %#x' % p
            continue
        if bicc(w):
            d, c, an = w & 0x3fffff, w >> 25 & 15, w >> 29 & 1
            t = p + 4 * (d - ((d >> 21) << 22))
            if c in (0, 8):
                z = t if c else p + 8
                if an:
                    todo.append((z, held))
                    continue
                nxt = [z]
            elif an:
                todo.append((p + 8, held))
                nxt = [t]
            else:
                nxt = [t, p + 8]
            q = p + 4
        elif w >> 30 == 1:
            if word(p + 8) >> 22 == 0:
                return None, 'call with a structure result at %#x' % p
            q, nxt = p + 4, [p + 8]
        if q != p and leaves(word(q)):
            return None, 'control transfer in a delay slot at %#x' % q
        i = word(q)
        r = G3.regs(i)
        if r is None or save(i):
            return None, 'instruction not decoded at %#x' % q
        if q == target:
            met = True
            if i >> 14 & 31 not in held:
                return None, 'another value comes to the reader'
        new = r[1]
        if i >> 30 == 2 and i >> 19 & 63 == 2 and i >> 14 & 31 == 0 and not i >> 13 & 1 and i & 31 in held:
            after = held | {new}
        else:
            if held & r[0]:
                if not any(address_reader(i, x) and not (held & r[0]) - {x} for x in held):
                    return None, 'a reader does not add its LO10 to the register'
                use.add(q)
            after = held - {new} | ({new} if q == h else frozenset())
        if any(not 16 <= x <= 29 for x in after):
            return None, 'value in a register not followed'
        todo += [(x, after) for x in nxt]
    return (sorted(use), None) if met else (None, 'the reader is not reached')


def address_reader(w, rd):
    """w reads rd only as the register its LO10 is added to."""
    if w >> 30 == 3:
        return w >> 14 & 31 == rd and w >> 13 & 1 == 1 and not (w >> 21 & 1 and not w >> 24 & 1 and w >> 25 & 31 == rd)
    return w >> 30 == 2 and w >> 14 & 31 == rd and w >> 13 & 1 == 1


def open_items(img, path, placements, wrong=None, copies=None):
    """rule F2 for every unjoined literal HI22 of __text: (list of results, unjoined LO10 offsets); the end of m6_sparc_g3p.open_items with flow() above.
    wrong: a list that receives the L1 pairs with another content (rule J, plan 1059.7-1059.8), each with its HI22 judged by rule F2 from the next instruction.
    copies: a list that receives one result of rule K per unjoined LO10 it verifies; these offsets are left out of the second value."""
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
    lo, hi = {}, {}
    for i, r, pr in RL.entries(s['relocs']):
        e = L.evaluate(img, ob, data, delta, s, i, r, pr)
        if e['t'] == 'HI22' and e['lit']:
            hi[e['a']] = dict(lit=e['lit'], scattered=bool(r['scattered']))
        if e['t'] == 'LO10':
            lo[e['a']] = dict(lit=e['lit'], scattered=bool(r['scattered']))
    joins, unj, lo_unj = B.literal_items(types.SimpleNamespace(img=img), path, placements)

    def word(a):
        if a < 0 or a % 4 or a + 4 > s['size']:
            raise ValueError('outside __text: %#x' % a)
        return int.from_bytes(data[s['offset'] + a:s['offset'] + a + 4], 'big')
    res = []
    bad = [j for j in joins if j['content'] != 'equal'] if wrong is not None else []
    his = {j['hi']['a']: dict(a=j['hi']['a'], lit=j['hi']['lit'], scattered=j['hi']['scattered'], field=j['hi_field']) for j in bad}
    for x in unj + [his[k] for k in sorted(his)]:
        plain = x['a'] in his
        c, late = flow(word, x['a'], plain)
        rd = word(x['a']) >> 25 & 31
        if c is None:
            ok, why, U = False, late, None
        elif any(z in lo for z in late):
            ok, why, U = False, 'LO10 read after a call', None
        elif not all(address_reader(word(z), rd) for z in c):
            ok, why, U = False, 'a reader does not add its LO10 to the register', None
        elif any(z in lo and not lo[z]['lit'] for z in c):
            ok, why, U = False, 'a reader is a LO10 of something else', None
        else:
            ok, why, U = G3.rule_f(x, c, lo, lambda a: int.from_bytes(img.read(base + a, 4), 'big') & RL.MASK['LO10'], lambda u: L.lit_check(img, ob, data, x['lit'][0], x['lit'][1], u)[0])
        e = dict(hi=hex(x['a']), lit=x['lit'], image_field=hex(x['field']), consumers=[hex(a) for a in c or []], U=hex(U) if U is not None else None, ok=ok, why=why)
        if plain:
            his[x['a']] = e
        else:
            res.append(e)
    if copies is not None:
        for L10 in list(lo_unj):
            for h in sorted(a for a, z in hi.items() if z['lit'] == lo[L10]['lit'] and not z['scattered']):
                c, why = flow_copies(word, h, L10)
                if c is None or L10 not in c:
                    continue
                x = dict(a=h, lit=list(hi[h]['lit']), scattered=False, field=int.from_bytes(img.read(base + h, 4), 'big') & RL.MASK['HI22'])
                if any(z in lo and not lo[z]['lit'] for z in c):
                    continue
                ok, why, U = G3.rule_f(x, c, lo, lambda a: int.from_bytes(img.read(base + a, 4), 'big') & RL.MASK['LO10'], lambda u: L.lit_check(img, ob, data, x['lit'][0], x['lit'][1], u)[0])
                if ok:
                    copies.append(dict(lo=hex(L10), hi=hex(h), lit=x['lit'], consumers=[hex(a) for a in c], U=hex(U)))
                    lo_unj = [a for a in lo_unj if a != L10]
                    break
    if wrong is not None:
        wrong += [dict(lo=hex(j['lo']['a']), lo_lit=j['lo']['lit'], lo_scattered=j['lo']['scattered'], hi=his[j['hi']['a']]) for j in bad]
    return res, lo_unj


def rule_j(functions, l1, items, lo_unj, wrong):
    """rule J (plan 1059.7-1059.8): (functions, L1 reasons) without the L1 differences that come only from a wrong pairing, or None.  Every differing reference of __text is
    the LO10 or HI22 of a pair whose two relocations carry different (section, value); its LO10 is a consumer of an unjoined HI22 that rule F2 verified; its HI22 passes rule F2 itself."""
    d = sorted(a for f in functions for a in f['ref_diff_offsets'])
    at = sorted({int(w['lo'], 16) for w in wrong} | {int(w['hi']['hi'], 16) for w in wrong})
    if not d or d != at or lo_unj or any(f['byte_differences'] for f in functions):
        return None
    good = {c for t in items if t['ok'] for c in t['consumers']}
    if not all(w['lo_lit'] != w['hi']['lit'] and not w['lo_scattered'] and w['lo'] in good and w['hi']['ok'] and w['lo'] not in w['hi']['consumers'] for w in wrong):
        return None
    k = sum(len(f['refs_unverified']) for f in functions)
    a, b = '__TEXT,__text: fail', '__TEXT,__text: %d refs differ, %d unverified' % (len(d), k)
    if l1.count(a) != 1 or l1.count(b) != 1 or not k:
        return None
    return ([dict(f, refs_differ=0, ref_diff_offsets=[], verdict='MATCH_UNVERIFIED' if f['refs_unverified'] or 'unverified' in f['data_sections'].values() else 'MATCH') if f['ref_diff_offsets'] else f for f in functions],
            ['__TEXT,__text: unverified' if t == a else '__TEXT,__text: 0 refs differ, %d unverified' % k if t == b else t for t in l1])


def row_range(rows, u):
    """(lower bound of the start, upper bound of the end, upper bound of the start); row_from: an earlier row the file begins in; the rows between must follow each other;
    open_rows: inner rows whose start is only known as a range and that the file covers whole;
    start: the exact address (hex) inside that first row where the file begins."""
    first = u.get('row_from', u['row'])
    k = [r for r in rows if first <= r <= u['row']]
    assert k[0] == first and k[-1] == u['row'] and all(rows[a][1] == rows[b][2] and (rows[b][0] == rows[b][2] or b in u.get('open_rows', []) and rows[a][0] < rows[b][0] < rows[b][2]) for a, b in zip(k, k[1:])), 'rows'
    if 'start' in u:
        x = int(u['start'], 16)
        assert rows[first][0] < x < rows[first][1] and x % 4 == 0, 'start'
        return x, rows[u['row']][1], x
    return rows[first][0], rows[u['row']][1], rows[first][2]


def judge(img, o, g, recs, rows, man, run_id, u, obj, n, line):
    """unit u: object file name obj of run run_id, its -M and compile lines n and n + 1."""
    if u['kind'] == 'data':
        return judge_data(img, o, g, man, run_id, u, obj, n, line)
    import macho_obj
    import l1_sparc as L
    import objc_sparc_place as Q
    p = R + run_id + '/out/' + obj
    ob = macho_obj.parse(rb(p))
    key = lambda s: '%s,%s' % (s['segname'], s['sectname'])
    log = lambda k, e: rb(R + run_id + '/out/_log/%02d.%s' % (k, e))
    v, bad = collections.OrderedDict(kind=u['kind'], object_sha256=sha(p)), []
    if (ob['cputype'], ob['endian'], ob['filetype']) != (14, 'big', 1):
        bad.append('header')
    v['stderr'] = [log(k, 'err').decode('latin1').replace(NDRV + R + run_id + '/', '@R/') for k in (n, n + 1)]
    if v['stderr'][0] or v['stderr'][1] != ''.join(x + '\n' for x in u.get('warnings', [])) or log(n + 1, 'out'):
        bad.append('stderr')
    tgt, dp = deps(run_id, line[0], log(n, 'out').decode('latin1'), u.get('abs'))
    v['deps'] = dp
    if u.get('abs'):
        v['deps_twice'] = sorted(x for x in set(dp) if dp.count(x) > 1)      # one file read under two names
    src = os.path.normpath((line[0][4:] + '/' if line[0] else '') + line[4]) if line[0] else re.sub(r'^(@R/)?src/', '', line[4]) if not u.get('abs') else 'src/' + line[4][len('@ABS/'):]
    if tgt != [os.path.basename(src)[:-2] + '.o:'] or not dp or dp[0] != src or not all(x in man for x in dp):
        bad.append('deps')
    bad += ['deps: without ' + x for x in u.get('deps_with', []) if x not in dp] + ['deps: with ' + x for x in u.get('deps_without', []) if x in dp]
    if u['kind'] in ('plain', 'asm'):
        sp = L.placements_from_image(img, p)
        r = L.compare(img, p, sp, by_symbol=set(sp))
        v['module'] = None
        if u['kind'] == 'plain' and any(s['segname'] == '__OBJC' and s['size'] for s in ob['sections']):
            bad.append('unexpected ObjC section')
    else:
        r = Q.compare(img, p, recs)
        v['module'], v['objc'] = r['objc']['module'], dict(pairs=r['objc']['records']['pairs'], sections=r['objc']['records']['sections'], methods=r['objc']['methods']['methods'],
                                                         by_symbol=r['objc']['by_symbol'])
        if v['module'] != u['module']:
            bad.append('module')
    pl = r['placements']
    v['placements'] = {k: ('%#010x' % x if x is not None else None) for k, x in pl.items()}
    v['sizes'] = {key(s): s['size'] for s in ob['sections'] if s['size']}
    v['l1'] = dict(verdict=r['object_verdict'], reasons=r['object_reasons'])
    names = {s['index']: key(s) for s in ob['sections']}
    v['functions'] = [dict({k: f[k] for k in ('names', 'verdict', 'image_range', 'byte_differences', 'diff_offsets', 'refs_differ', 'ref_diff_offsets', 'refs_unverified')},
                           data_sections={names.get(k, str(k)): x for k, x in f['data_sections'].items()}) for f in r['functions']]
    start, end, last = row_range(rows, u)                          # the row table's lower bound of the start, upper bound of the end, upper bound of the start
    v['row'] = [u.get('row_from', u['row']) + '..' + u['row'] if 'row_from' in u else u['row'], '%#010x' % start, '%#010x' % end]
    if not start <= (pl.get('__TEXT,__text') or 0) <= last or pl['__TEXT,__text'] + v['sizes'].get('__TEXT,__text', 0) > end:
        bad.append('text not at the row')
    for s in ob['sections']:
        x = pl.get(key(s))
        if s['size'] and x is not None:
            t = [q for q in o['sections'] if key(q) == key(s)]
            if len(t) != 1 or not (t[0]['addr'] <= x and x + s['size'] <= t[0]['addr'] + t[0]['size']):
                bad.append('outside the original section: ' + key(s))
    if u['kind'] == 'asm':
        bad += asm_checks(img, ob, rb(p), g, pl, start, end, last, u)
    ys = [y for y in ob['symbols'] if not y['stab'] and y['ext']]
    for y in ys:
        q = g.get(y['name'], [])
        if len(q) != 1:
            bad.append('name not once in the original: ' + y['name'])
        elif y['kind'] == 'SECT':
            s = ob['sections'][y['sect'] - 1]
            x = pl.get(key(s))
            if q[0]['kind'] != 'SECT' or (x is not None and q[0]['value'] != x + y['value'] - s['addr']):
                bad.append('external at another place: ' + y['name'])
        elif y['kind'] == 'ABS' and (y['value'], q[0]['kind'], q[0]['value'], q[0]['ext']) != (0, 'ABS', 0, True):
            bad.append('absolute symbol: ' + y['name'])
    if u['kind'] == 'objc' and '.objc_class_name_' + u.get('class', u['name']) not in [y['name'] for y in ys if y['kind'] == 'ABS']:
        bad.append('class-name marker')
    v['undefined'] = sorted(y['name'] for y in ys if y['kind'] == 'UNDF')
    v['commons'] = {y['name']: y['value'] for y in ys if y['kind'] == 'COMMON'}
    v['zero_fill'] = [key(s) for s in ob['sections'] if s['size'] and (s['flags'] & 0xff) == 1]
    v['checks'] = bad
    om = sum(1 for y in ob['symbols'] if not y['stab'] and Q.C.METH_RE.match(y['name']) and y['kind'] == 'SECT')
    im = len(recs['modules'][v['module']]['methods']) if v['module'] in recs['modules'] else None
    v['methods'] = [im, om]
    v['status'], v['reasons'], k = grade(v, (im, om))
    v['first_status'], v['first_reasons'], v['rule_f'], v['rule_j'], v['rule_k'] = v['status'], list(v['reasons']), None, None, None
    if u['kind'] == 'asm':                                         # no rule F, J or K: OBJECT_MATCH or nothing
        return v
    at = {a: x for a, x in pl.items() if x is not None}
    if k is None and pl.get('__TEXT,__text') is not None and any(f['ref_diff_offsets'] for f in v['functions']):
        wrong = []
        items, lo = open_items(img, p, at, wrong, [])
        z = rule_j(v['functions'], v['l1']['reasons'], items, lo, wrong)
        if z:
            v['rule_j'] = wrong
            v['status'], v['reasons'], k = grade(dict(v, functions=z[0], l1=dict(v['l1'], reasons=z[1])), (im, om))
    if k is not None:
        v['rule_k'] = []
        v['rule_f'], lo = open_items(img, p, at, copies=v['rule_k'])
        if len(v['rule_f']) + len(v['rule_k']) == k and not lo and all(t['ok'] for t in v['rule_f']):
            v['reasons'] = []
            v['status'] = 'text+data supported (rule F), bss unverified' if v['zero_fill'] else 'L1_RESOLVED_MATCH' + (', COMMON allocation unverified' if v['commons'] else '')
    return v


ASM_LIT = {'__OBJC,__message_refs': 5, '__OBJC,__meth_var_names': 2, '__TEXT,__cstring': 2}      # section type: literal pointers, C strings


def asm_checks(img, ob, b, g, pl, start, end, last, u={}):
    """plan 1076 (D405): the reasons against an assembly unit that l1_sparc does not see: __text fills its row exactly and has every external name of it; besides
    __text only the literal sections of ASM_LIT; every pointer slot has one plain 32-bit relocation; every pointer and nonempty string is referred to.
    plan 1085 (D413): u['data'] and u['bss'] = [first, end) of the open range of the original that the section __DATA,__data or __DATA,__bss of the unit fills: it starts
    at the first address of its alignment, under 8 bytes are left before and after it (zeros in __data; none after __bss), it has every external name of the range, and its relocations are
    plain 32-bit ones."""
    import l1_sparc as L
    import sparc_reloc as RL
    own = {k: u[n] for k, n in (('__DATA,__data', 'data'), ('__DATA,__bss', 'bss')) if n in u}
    bad, ss = [], {L.key(s): s for s in ob['sections'] if s['size']}
    t = ss.get('__TEXT,__text')
    if t is None or set(ss) - {'__TEXT,__text'} - set(ASM_LIT) - set(own) or set(own) - set(ss) or any(ss[k]['flags'] & 0xff != n for k, n in ASM_LIT.items() if k in ss):
        return ['asm: sections']
    x = pl.get('__TEXT,__text')
    if x is None or start != last or (x, x + t['size']) != (start, end):
        bad.append('asm: text does not fill the row')
    names = {n: q[0]['value'] for n, q in g.items() if q[0]['kind'] == 'SECT' and start <= q[0]['value'] < end}
    if x is None or names != {y['name']: x + y['value'] - t['addr'] for y in ob['symbols'] if not y['stab'] and y['ext'] and y['kind'] == 'SECT' and y['sect'] not in [ss[k]['index'] for k in own]}:
        bad.append('asm: names of the row')
    for k, (lo, hi) in ((k, [int(z, 16) for z in h]) for k, h in own.items()):
        s, a = ss[k], pl.get(k)
        al, zero = 1 << s['align'], s['flags'] & 0xff == 1
        if a is None or zero != (k == '__DATA,__bss') or a != (lo + al - 1) // al * al or not (0 <= a - lo < 8 and 0 <= hi - a - s['size'] < (1 if zero else 8)):
            bad.append('asm: not the open range ' + k)
            continue
        if not zero and any((img.read(lo, a - lo) or b'') + (img.read(a + s['size'], hi - a - s['size']) or b'')):
            bad.append('asm: not zero around ' + k)
        if {n: q[0]['value'] for n, q in g.items() if q[0]['kind'] == 'SECT' and lo <= q[0]['value'] < hi} != {y['name']: a + y['value'] - s['addr'] for y in ob['symbols'] if not y['stab'] and y['ext'] and y['kind'] == 'SECT' and y['sect'] == s['index']}:
            bad.append('asm: names of ' + k)
        if any(z['scattered'] or z['pcrel'] or z['type'] != 0 or z['length'] != 2 for z in s['relocs']):
            bad.append('asm: relocation kind of ' + k)
    used, delta = {k: set() for k in ss}, {s['index']: 0 for s in ob['sections']}
    for i, r, pr in RL.entries(t['relocs']):
        e = L.evaluate(img, ob, b, delta, t, i, r, pr)
        if e['lit']:
            q = ob['sections'][e['lit'][0] - 1]
            used[L.key(q)].add(e['lit'][1] - q['addr'])
    m = ss.get('__OBJC,__message_refs')
    if m:
        if sorted(r['address'] for r in m['relocs']) != list(range(0, m['size'], 4)) or any(r['scattered'] or r['extern'] or r['pcrel'] or r['type'] != 0 or r['length'] != 2 for r in m['relocs']):
            bad.append('asm: pointer slots')
        else:
            for r in m['relocs']:
                q = ob['sections'][r['symbolnum'] - 1]
                a = m['offset'] + r['address']
                used.setdefault(L.key(q), set()).add(int.from_bytes(b[a:a + 4], 'big') - q['addr'])
        if used['__OBJC,__message_refs'] != set(range(0, m['size'], 4)):
            bad.append('asm: pointer without a reference')
    for k in ('__OBJC,__meth_var_names', '__TEXT,__cstring'):
        if k in ss:
            tx = b[ss[k]['offset']:ss[k]['offset'] + ss[k]['size']]
            if used[k] != {i for i in range(len(tx)) if tx[i] and (i == 0 or tx[i - 1] == 0)} or tx[-1:] != b'\0' or ss[k]['relocs']:
                bad.append('asm: strings without a reference ' + k)
    return bad


def judge_data(img, o, g, man, run_id, u, obj, n, line):
    """plan 1075 (D404): a unit without text: one section of data (u['section']), at most one of C strings.  u['hole'] = [first, end) of the original that no
    other object covers; u['place_by']: 'symbol', or 'content' for an object that defines no external name and has no relocation: its bytes stand once in the
    original section; or 'copy' (plan 1078): u['copy_of'] = [first, end) of the original section of an accepted object, and this object is that section once more,
    with the same size and bytes, which stand in the original there and once in the hole, nowhere else.  The place must be the start of the hole rounded up to the alignment of the section, with zeros before and after (under 8 bytes each)."""
    import macho_obj
    import l1_sparc as L
    p = R + run_id + '/out/' + obj
    b = rb(p)
    ob = macho_obj.parse(b)
    key = lambda s: '%s,%s' % (s['segname'], s['sectname'])
    log = lambda k, e: rb(R + run_id + '/out/_log/%02d.%s' % (k, e))
    v, bad = collections.OrderedDict(kind=u['kind'], object_sha256=sha(p)), []
    if (ob['cputype'], ob['endian'], ob['filetype']) != (14, 'big', 1):
        bad.append('header')
    v['stderr'] = [log(k, 'err').decode('latin1').replace(NDRV + R + run_id + '/', '@R/') for k in (n, n + 1)]
    if v['stderr'][0] or v['stderr'][1] != ''.join(x + '\n' for x in u.get('warnings', [])) or log(n + 1, 'out'):
        bad.append('stderr')
    tgt, dp = deps(run_id, line[0], log(n, 'out').decode('latin1'), u.get('abs'))
    v['deps'] = dp
    src = os.path.normpath(line[0][4:] + '/' + line[4]) if line[0] else re.sub(r'^(@R/)?src/', '', line[4])      # plan 1078: also a RUN line
    if tgt != [os.path.basename(src)[:-2] + '.o:'] or not dp or dp[0] != src or not all(x in man for x in dp):
        bad.append('deps')
    ss = [s for s in ob['sections'] if s['size']]
    v['sizes'] = {key(s): s['size'] for s in ss}
    ds = [s for s in ss if key(s) == u['section']]
    lo, hi = (int(x, 16) for x in u['hole'])
    v.update(module=None, hole=u['hole'], place_by=u['place_by'], zero_fill=[], functions=[], placements={}, l1=None)
    ys = [y for y in ob['symbols'] if not y['stab']]
    ext = [y for y in ys if y['ext']]
    v['undefined'] = sorted(y['name'] for y in ext if y['kind'] == 'UNDF')
    v['commons'] = {y['name']: y['value'] for y in ext if y['kind'] == 'COMMON'}
    v['defined'] = sorted(y['name'] for y in ext if y['kind'] == 'SECT')
    v['static'] = sorted(y['name'] for y in ys if not y['ext'] and y['kind'] == 'SECT')
    if len(ds) != 1 or set(v['sizes']) - {u['section'], '__TEXT,__cstring'}:
        bad.append('sections')
    else:
        d = ds[0]
        t = [q for q in o['sections'] if key(q) == u['section']][0]
        at = lambda a, z: img.read(a, z) or b''
        own = b[d['offset']:d['offset'] + d['size']]
        if u['place_by'] == 'symbol':
            by = L.placements_from_image(img, p)
        else:
            whole, q, by = at(t['addr'], t['size']), -1, []
            while (q := whole.find(own, q + 1)) >= 0:
                by.append(t['addr'] + q)
            if u['place_by'] == 'copy':
                a, z = (int(x, 16) for x in u['copy_of'])
                v['copy_of'], v['content_at'] = u['copy_of'], ['%#010x' % x for x in by]
                if z - a != d['size'] or at(a, z - a) != own or not (z <= lo or hi <= a) or a not in by or len(by) != 2:
                    bad.append('not the copy')
                by = [x for x in by if lo <= x and x + d['size'] <= hi]
            if v['defined'] or d['relocs'] or not any(own) or len(by) != 1:
                bad.append('content: %d places' % len(by))
            by = {u['section']: by[0]} if len(by) == 1 else {}
        r = L.compare(img, p, by, by_symbol=set(by) if u['place_by'] == 'symbol' else ())
        x = by.get(u['section'])
        v['placements'] = {u['section']: '%#010x' % x if x is not None else None}
        v['l1'] = dict(verdict=r['object_verdict'], reasons=r['object_reasons'], section={k: e for k, e in r['sections'][u['section']].items() if k != 'index'})
        if r['object_verdict'] != 'OBJECT_MATCH':
            bad.append('l1: ' + '; '.join(r['object_reasons']))
        if x is None:
            bad.append('no place')
        else:
            al, end = 1 << d['align'], x + d['size']
            v['alignment'], v['before'], v['after'] = al, x - lo, hi - end
            if x != (lo + al - 1) // al * al or not (0 <= x - lo < 8 and 0 <= hi - end < 8) or any(at(lo, x - lo) + at(end, hi - end)) or not (t['addr'] <= x and end <= t['addr'] + t['size']):
                bad.append('not the hole')
            inside = {n_: q[0]['value'] for n_, q in g.items() if q[0]['kind'] == 'SECT' and lo <= q[0]['value'] < hi}
            if inside != {y['name']: x + y['value'] - d['addr'] for y in ext if y['kind'] == 'SECT'} or any(y['kind'] == 'SECT' and y['sect'] != d['index'] for y in ext):
                bad.append('names of the hole')
        if any(q['scattered'] or q['type'] != 0 or q['length'] != 2 for q in d['relocs']) or any(s['relocs'] for s in ss if s is not d):
            bad.append('relocation kind')
        c = [s for s in ss if key(s) == '__TEXT,__cstring']
        if c:                                                        # every string of the object is pointed to by its data (l1_sparc checks the contents of those only)
            c, w = c[0], set()
            for q in d['relocs']:
                if not q['extern'] and q['symbolnum'] == c['index']:
                    w.add(int.from_bytes(own[q['address']:q['address'] + 4], 'big') - c['addr'])
            tx = b[c['offset']:c['offset'] + c['size']]
            if w != {i for i in range(len(tx)) if tx[i] and (i == 0 or tx[i - 1] == 0)} or tx[-1:] != b'\0':      # the compiler pads each string with zeros
                bad.append('strings without a pointer')
            v['strings'] = len(w)
    for y in ext:
        if len(g.get(y['name'], [])) != 1:
            bad.append('name not once in the original: ' + y['name'])
        elif y['kind'] not in ('SECT', 'COMMON', 'UNDF'):
            bad.append('symbol kind: ' + y['name'])
    v['checks'] = bad
    v['status'] = 'not supported' if bad else 'OBJECT_MATCH' + {'symbol': '', 'content': ' (place by content)', 'copy': ' (copy, place by the open range)'}[u['place_by']] + (', COMMON allocation unverified' if v['commons'] else '')
    v['reasons'] = bad
    return v


def context():
    """(image, its parsed header, symbols, ObjC records, rows)"""
    import macho_obj
    import l1_sparc as L
    import objc_sparc_place as Q
    import m5_sparc_dfp as DF
    os.chdir(ROOT)
    assert sha(P.IMG['sparc']) == P.IMG_SHA['sparc'] and sha(ROWS[0]) == ROWS[1]
    img = L.Image(P.IMG['sparc'])
    o = macho_obj.parse(rb(P.IMG['sparc']))
    rows = {w[0]: (int(w[5], 16), int(w[8], 16), int(w[6], 16)) for w in (l.split('\t') for l in open(ROWS[0]).read().split('\n')[1:]) if len(w) > 8 and w[0].startswith('sparc-') and w[5].startswith('0x') and w[8].startswith('0x')}
    return img, o, DF.orig_symbols(o), Q.image_records(img), rows


def abs_integrity(s, run, run_id=None, stage=None):
    """plan 1072: a run with ABSROOT has one more input, the marker src/src/.krabs (its content is the run ID); the rest is the stage, and both command files
    have the one line ABSROOT sparc before the commands."""
    run_id, stage = run_id or rid(s), stage or stage_dir(s)               # plan 1073: also for the run of m6_sparc_adopt.py
    d = R + run_id + '/'
    ent = {l.split(' ')[2]: l.split(' ')[0] for l in open(d + 'input.expected').read().split('\n') if l}
    mark = ent.pop('src/src/.krabs', None)
    import hashlib
    run['inputs_are_stage'] = {k[4:]: h for k, h in ent.items() if k.startswith('src/')} == P.walk(stage)
    run['absroot_marker'] = mark == hashlib.sha256((run_id + '\n').encode()).hexdigest() == sha(d + 'src/src/.krabs')
    ls = [[l for l in open(p).read().split('\n') if l and not l.startswith('#')] for p in (R + 'tools/' + run_id + '.cmd', d + 'run.cmd')]
    run['absroot_line'] = ls[0] == ls[1] and ls[0][0] == ABSLINE and sum(l.startswith('ABSROOT') for l in ls[0]) == 1


def compare(s, path, outp):
    os.chdir(ROOT)
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    man = stage_check(s)
    img, o, g, recs, rows = context()
    run, names = A.integrity(rid(s), stage_dir(s))
    runs, exps = flat(s)
    run['derived_commands'] = K.run_lines(rid(s)) == runs and ['EXPECT ' + x for x in names] == exps
    if any(u.get('abs') for u in s['units']):
        abs_integrity(s, run)
    L_ = lines(s)
    units = collections.OrderedDict((u['name'], judge(img, o, g, recs, rows, man, rid(s), u, out(s, u), 2 * n, L_[n])) for n, u in enumerate(s['units']))
    d = R + rid(s) + '/'
    files = [path, P.IMG['sparc'], s['base'] + '.manifest.json', stage_dir(s) + '.manifest.json', R + 'tools/' + rid(s) + '.cmd', d + 'run.cmd', d + 'output.manifest', TSV[0], ROWS[0]]
    rec = dict(plan=s['plan'], decision=s['decision'], iteration=s['iteration'], run=rid(s), stage=stage_dir(s), inputs={x: sha(x) for x in files}, files=s['files'],
               tools={t: sha(os.path.join(HERE, t)) for t in ('m6_sparc_set.py', 'm6_sparc_g3p.py', 'm6_sparc_g2p.py', 'm6_sparc_lkp.py', 'm6_sparc_lkadopt.py', 'm5_sparc_l1resolve.py', 'objc_sparc_place.py',
                                                             'objc_meta_sparc.py', 'l1_sparc.py', 'l1_compare.py', 'macho_obj.py', 'sparc_reloc.py', 'm5_sparc_probe.py', 'm5_sparc_dfp.py',
                                                             'm5_sparc_vuadopt.py', 'm4_sparc_ksadopt.py')},
               limits=LIMITS, integrity=run, units=units, status={u: x['status'] for u, x in units.items()})
    with open(outp, 'x') as f:
        f.write(json.dumps(rec, indent=1, sort_keys=True) + '\n')
    for u, x in units.items():
        print('%-20s %s | %s' % (u, x['status'], x['reasons'][:14]))
    print('integrity', all(run.values()))
    return all(run.values()) and all(x['status'] != 'not supported' for x in units.values())


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] in ('stage', 'cmd'):
        {'stage': stage, 'cmd': cmd}[a[0]](load(a[1]))
    elif len(a) == 3 and a[0] == 'compare':
        sys.exit(0 if compare(load(a[1]), a[1], a[2]) else 1)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
