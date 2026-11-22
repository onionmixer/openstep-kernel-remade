#!/usr/bin/env python3
"""m3_sparc_config_review.py -- plan 816 (M3-SPARC-8): the 53 x86 configuration rows inherited by the SPARC build, listed
against the SPARC original and the compiled SPARC objects.  Read-only apart from the record; no value is changed.

  python3 10_tools/reconstruction/m3_sparc_config_review.py RECORD.json

Inputs (fixed): 06_reconstruction/config_options.tsv, config_options-sparc.tsv; the x86 and SPARC symbol tables; the plan
815 stage 08_build/runs/tools/m3p815-stage, its run m3p815-cc (-c sources, -M dependency logs) and record
09_validation/reconstruction/m3-sparc-adopt-20261113.json (object verdicts).
For each row: exact '_name' evidence symbols and '_prefix*' patterns (counted by prefix) in both symbol tables, other prose
kept as text; the macro's uses in the stage (comments stripped, continuation lines joined, machdep/{i386,ppc,hppa,m68k} and
*/i386/ left out): numeric uses inside #if/#elif, defined()/#ifdef/#ifndef tests, #define/#undef (redefinitions), other;
compiled objects with a direct use in their own source, and header consumers (-M) of headers holding a use; the derived
MACH_SLOCKS of kern/lock.h for NCPUS, MACH_LDEBUG and DRIVERKIT; verdicts; a classification (not a value decision).
"""
import sys, os, re, csv, json, hashlib, collections

TABLE, SPARC = '06_reconstruction/config_options.tsv', '06_reconstruction/config_options-sparc.tsv'
SYMS = {'x86': '03_original/x86/inventory/symbols.tsv', 'sparc': '03_original/sparc/inventory/symbols.tsv'}
STAGE, RUN = '08_build/runs/tools/m3p815-stage', 'm3p815-cc'
REC = '09_validation/reconstruction/m3-sparc-adopt-20261113.json'
SKIP = re.compile(r'(^|/)machdep/(i386|ppc|hppa|m68k)(/|$)|(^|/)i386(/|$)')
SYM = re.compile(r'(?<![\w.])(_[A-Za-z][A-Za-z0-9_]{2,})(\*?)')
SLOCKS = {'NCPUS', 'MACH_LDEBUG', 'DRIVERKIT'}          # kern/lock.h:66 MACH_SLOCKS


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m3_sparc_config_review.py) ----
def evidence_symbols(text):
    """(exact names, prefix patterns) named in an evidence text; '_name*' is a prefix pattern."""
    ex, pf = set(), set()
    for name, star in SYM.findall(text):
        (pf if star else ex).add(name)
    return sorted(ex), sorted(pf)


def strip_join(text):
    """comments removed (line count kept) and continued lines joined; returns [(first line number, text)]."""
    t = re.sub(r'/\*.*?\*/', lambda m: '\n' * m.group(0).count('\n'), text, flags=re.S)
    t = re.sub(r'//[^\n]*', '', t)
    out, buf, start = [], '', None
    for i, l in enumerate(t.split('\n')):
        if start is None:
            start = i + 1
        if l.endswith('\\'):
            buf += l[:-1] + ' '
            continue
        out.append((start, buf + l))
        buf, start = '', None
    return out


def classify_use(line, mac):
    s = line.strip()
    if re.match(r'#\s*(define|undef)\s+%s\b' % re.escape(mac), s):
        return 'define'
    if re.match(r'#\s*(endif|else)\b', s):
        return 'label'
    if re.match(r'#\s*(import|include)\b', s):
        return 'include'
    if re.match(r'#\s*(ifdef|ifndef)\b', s):
        return 'defined_test'
    if re.match(r'#\s*(if|elif)\b', s):
        rest = re.sub(r'defined\s*\(?\s*%s\s*\)?' % re.escape(mac), '', s)
        if not re.search(r'\b%s\b' % re.escape(mac), rest):
            return 'defined_test'
        m = re.escape(mac)
        if re.search(r'\b%s\b\s*(==|!=|<=|>=|<|>|[-+*/%%])|(==|!=|<=|>=|<|>|[-+*/%%])\s*\b%s\b' % (m, m), rest):
            return 'value_compare'
        return 'value_use'
    return 'other'


def category(row):
    if row['override']:
        return 'override'
    if row['x86_status'] == 'undetermined':
        return 'not emitted (undetermined)'
    if row['evidence_differs']:
        return 'evidence differs, not overridden'
    base = 'same symbol presence' if row['evidence_exact'] or row['evidence_prefix'] else 'no symbol evidence'
    d = [v for _, v in row['direct_objects']]
    if not d:
        return base + ': no direct test object'
    if all(v == 'OBJECT_MATCH' for v in d):
        return base + ': direct test objects all OBJECT_MATCH'
    return base + ': direct test objects partly or all NOT_MATCH'


# ---- file parts ----
def main(out):
    names = {k: {r['name'] for r in csv.DictReader(open(p), delimiter='\t')} for k, p in SYMS.items()}
    rows = list(csv.DictReader(open(TABLE), delimiter='\t'))
    over = {r['option']: r for r in csv.DictReader(open(SPARC), delimiter='\t')}
    texts = {}
    for r_, ds, fs in os.walk(STAGE):
        ds.sort()
        for f in sorted(fs):
            p = os.path.join(r_, f)
            rel = os.path.relpath(p, STAGE)
            if SKIP.search(rel) or not f.endswith(('.c', '.h', '.m', '.s', '.defs')):
                continue
            texts[rel] = strip_join(open(p, errors='replace').read())
    rd = os.path.join('08_build/runs', RUN)
    L = [l for l in open(os.path.join(rd, 'run.cmd')).read().splitlines() if l.startswith('RUN ')]
    src_obj, deps = {}, {}
    for i, l in enumerate(L):
        w = l.split()
        if '-M' in w:
            t = open(os.path.join(rd, 'out', '_log', '%02d.out' % i)).read().replace('\\\n', ' ')
            deps[os.path.basename(L[i - 1].split()[-1])] = {d[len('src/'):] for d in t.split(':', 1)[1].split()}
        else:
            src_obj[w[w.index('-c') + 1][len('src/'):]] = os.path.basename(w[-1])
    verdict = {r['output']: r['verdict'] for r in json.load(open(REC))['rows']}
    assert len(src_obj) == len(deps) == len(verdict) == 221
    out_rows = []
    for r in rows:
        mac = r['macro']
        ex, pf = evidence_symbols(r['evidence'])
        pres_ex = [dict(symbol=s, x86=s in names['x86'], sparc=s in names['sparc']) for s in ex]
        pres_pf = [dict(prefix=s, x86=sum(1 for n in names['x86'] if n.startswith(s)), sparc=sum(1 for n in names['sparc'] if n.startswith(s))) for s in pf]
        differs = [p['symbol'] for p in pres_ex if p['x86'] != p['sparc']] + [p['prefix'] + '*' for p in pres_pf if bool(p['x86']) != bool(p['sparc'])]
        uses = collections.defaultdict(list)
        if mac != '-':
            word = re.compile(r'\b%s\b' % re.escape(mac))
            for rel, ls in texts.items():
                for n, l in ls:
                    if word.search(l):
                        uses[classify_use(l, mac)].append('%s:%d' % (rel, n))
        test_files = sorted({u.rsplit(':', 1)[0] for k in ('value_use', 'value_compare', 'defined_test') for u in uses.get(k, [])})
        redefs = sorted({u.rsplit(':', 1)[0] for u in uses.get('define', []) if not u.startswith('generated/')})
        direct = sorted({src_obj[f] for f in test_files if f in src_obj})
        hdrs = [f for f in test_files if f.endswith('.h')]
        header_objs = sorted({o for o, d in deps.items() for h in hdrs if h in d})
        derived = mac in SLOCKS
        row = dict(option=r['option'], macro=mac, header=r['header'], x86_value=r['value'], x86_status=r['status'],
                   override=(over[r['option']]['value'] if r['option'] in over else None),
                   emitted=os.path.exists(os.path.join(STAGE, 'generated', r['header'])) if r['header'] != '-' else None,
                   evidence_exact=pres_ex, evidence_prefix=pres_pf, evidence_differs=differs,
                   uses={k: v for k, v in sorted(uses.items())}, test_files=test_files, source_redefinitions=redefs,
                   direct_objects=[[o, verdict[o]] for o in direct], header_consumers=len(header_objs),
                   header_consumers_match=sum(1 for o in header_objs if verdict[o] == 'OBJECT_MATCH'),
                   derived_mach_slocks=dict(header='kern/lock.h', consumers=sum(1 for d in deps.values() if 'src/kern/lock.h' in d)) if derived else None)
        row['category'] = category(row)
        out_rows.append(row)
    S = collections.OrderedDict()
    S['options'] = len(out_rows)
    S['categories'] = dict(collections.Counter(x['category'] for x in out_rows))
    S['next_candidates'] = dict(
        evidence_differs=sorted(x['option'] for x in out_rows if x['category'] == 'evidence differs, not overridden'),
        direct_tests_all_not_match=sorted(x['option'] for x in out_rows if x['direct_objects'] and all(v != 'OBJECT_MATCH' for _, v in x['direct_objects'])),
        source_redefinitions=sorted(x['option'] for x in out_rows if x['source_redefinitions']),
        numeric_uses=sorted(x['option'] for x in out_rows if x['uses'].get('value_compare') or x['uses'].get('other')))
    S['source_redefinitions'] = {x['option']: x['source_redefinitions'] for x in out_rows if x['source_redefinitions']}
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=816, tool='10_tools/reconstruction/m3_sparc_config_review.py', tool_sha256=sha(os.path.join(here, 'm3_sparc_config_review.py')),
                   inputs={p: sha(p) for p in (TABLE, SPARC, SYMS['x86'], SYMS['sparc'], REC, STAGE + '.manifest.json')}, run=RUN,
                   limits='textual scan of the stage (comments stripped, continuations joined), not the preprocessor closure; macro '
                          'tests through other macros are attributed only for MACH_SLOCKS of kern/lock.h; OBJECT_MATCH shows the '
                          'audited artifact under the current configuration, not that another value would change code or that the '
                          'test is active; L1 accepts zero-fill sections by placement; a classification, not a value decision',
                   summary=S, rows=out_rows), open(out, 'w'), indent=1)
    print(json.dumps(S, indent=1))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
