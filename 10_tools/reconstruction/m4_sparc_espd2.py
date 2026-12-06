#!/usr/bin/env python3
"""m4_sparc_espd2.py -- plan 984.11 (D317): RTL diagnosis step 2 of the SPARC ESP probe (07 unchanged, compile only).  Run m4p984-d02 compiles
the plan 984 p29 esp.c (stage m4p984-p29-stage) once more with the GCC RTL dump flags inside RUNIN stage/d02 (the p29 -c line, no -M line);
the object must equal the p29 object in header and code and in its debug symbols apart from the one source path, the run must leave exactly
the 13 dumps, the object, _log/{00.err,00.out,status} and run.json, before the dumps are read.  The dumps are read inside ';; Function
esp_handle_data_done / esp_reconnect / esp_reset_recovery' and the control esp_handle_c_cmplt: boundary-record order (nested sequences
included), (high:/lo_sum records, every record, and the .lreg/.greg register lines including the ';; N regs to allocate:' line.  Copied from
m4_sparc_espd.py (plan 984.6) with BASES, FUNCS, the texts and reg_lines changed; m4_sparc_espd.py is unchanged.
  python3 10_tools/reconstruction/m4_sparc_espd2.py cmd d02 | equiv d02 | dumps d02 OUT
"""
import sys, os, re, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_ckd as CKD          # generic parts only: DFLAGS, PASSES, parse_dump, body, obj_view
import m4_sparc_espm as ESPM        # the plan 984 stage check

BASES = collections.OrderedDict()
BASES['d02'] = {'nn': '29', 'stage': '08_build/runs/tools/m4p984-p29-stage', 'cmd': '08_build/runs/tools/m4p984-sparc-p29.cmd', 'obj': '08_build/runs/m4p984-sparc-p29/out/P984p29__E__esp.o', 'src': 'scratch/p984/iter/p29/esp.c', 'out': 'stage/P984p29__E__esp.o', 'cmd_sha': '4d19627d8d65e64307d49c839b3e704db13c6fc0d1ce577481b0eeaa507318a0', 'obj_sha': '6228cc59a7c71c94c88090cf86cfa2ee2731ea4c7d757f7cd196a9a7767ab31a', 'src_sha': 'bc1ac6c41294efcb65bb14c283756ef778c8767ad6e29652b37124de33bd77a1', 'stage_sha': '2ada087076d47f8f2fa2df17cde59bdebe1423d97a925da8f90b1049839d7ea1'}
REL = 'src/bsd/dev/sparc/esp.c'
OBJ = 'esp.o'
DUMP = 'esp.c.'
DFLAGS = CKD.DFLAGS
PASSES = CKD.PASSES
RID = lambda d: 'm4p984-' + d
FUNCS = ('esp_handle_data_done', 'esp_reconnect', 'esp_reset_recovery', 'esp_handle_c_cmplt')
LOGS = ('_log/00.err', '_log/00.out', '_log/status')
ABS_PREFIX = '/ndrv/openstep-kernel-remade/08_build/runs/'
BOUNDARY = re.compile(r'\((code_label|jump_insn|call_insn|barrier|note|insn)((?:/\w)*) (\d+) ')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def dump_line_s(comp, d, base=None, src_rel=REL):
    """the p29 compile RUN line -> 'RUNIN stage/<d> ...': '@R/' before the -imacros file, the 11 -I directories and the -c source, the dump
    flags before -g, output @R/stage/<d>/esp.o; every other word unchanged (plan 984.11, from m4_sparc_espd.dump_line_s)."""
    out_p = BASES[base or d]['out']
    w = comp.split()
    assert w[0] == 'RUN' and w[1] == '/bin/cc' and w.count('-c') == 1 and w.count('-o') == 1 and w.count('-imacros') == 1 and w.count('-g') == 1
    assert w[w.index('-c') + 1] == 'src/' + REL and w[-2:] == ['-o', out_p] and '-M' not in w
    assert not any(x.startswith('-d') and x != '-dynamic' for x in w) and src_rel.startswith('src/') and '..' not in src_rel.split('/')
    out, changed = ['RUNIN', 'stage/' + d], collections.Counter()
    for i, x in enumerate(w[1:], 1):
        prev = w[i - 1]
        if prev == '-imacros':
            assert x.startswith('src/'); x = '@R/' + x; changed['imacros'] += 1
        elif prev == '-c':
            x = '@R/src/' + src_rel; changed['c'] += 1
        elif prev == '-o':
            x = '@R/stage/%s/%s' % (d, OBJ); changed['o'] += 1
        elif x.startswith('-Isrc/'):
            x = '-I@R/' + x[2:]; changed['I'] += 1
        elif x == '-g':
            out += DFLAGS
        else:
            assert not x.startswith(('src/', '-Isrc', 'stage/')), x
        out.append(x)
    assert changed == {'imacros': 1, 'c': 1, 'o': 1, 'I': 11}, changed
    assert len(out) == len(w) + 1 + len(DFLAGS) and sum(1 for x in out if '@R' in x) == 14 and all(x.count('@R') <= 1 for x in out)
    return ' '.join(out)


def function_text(dump, name):
    """the part of an RTL dump from ';; Function <name>' up to the next ';; Function' (plan 970.2)."""
    L = dump.split('\n')
    s = [i for i, l in enumerate(L) if l.strip() == ';; Function ' + name]
    assert len(s) == 1, (name, len(s))
    e = [i for i in range(s[0] + 1, len(L)) if L[i].startswith(';; Function ')]
    return '\n'.join(L[s[0]:e[0] if e else len(L)])


def order(ftext):
    """plan 982.5 (1) as copied: every record head (code_label, jump_insn, call_insn, barrier, note, insn) at any nesting depth in text order, as
    'kind[/flags] uid' plus, for a jump_insn, its label_ref targets and for a note its note kind; a record nested in a sequence carries the
    prefix '  ' per extra depth (the depth is the count of unmatched '(sequence[' before it)."""
    out = []
    seq_depth = 0
    pos = 0
    text = '\n'.join(l for l in ftext.split('\n') if not l.startswith(';'))
    events = sorted([(m.start(), 'rec', m) for m in BOUNDARY.finditer(text)] + [(m.start(), 'seq', m) for m in re.finditer(r'\(sequence\[', text)])
    stack = []
    for at, kind, m in events:
        while stack and stack[-1] < at:
            stack.pop()
        if kind == 'seq':
            # the end of this sequence: its matching ']' (brackets are not nested inside RTL records except by sequences)
            depth, j = 0, m.end() - 1
            while j < len(text):
                if text[j] == '[':
                    depth += 1
                elif text[j] == ']':
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            stack.append(j)
            continue
        k, fl, uid = m.group(1), m.group(2), m.group(3)
        nxt = BOUNDARY.search(text, m.end())
        seg = text[m.end():nxt.start() if nxt else len(text)]
        extra = ''
        if k == 'jump_insn':
            extra = ' -> ' + ','.join(re.findall(r'label_ref(?:/\w)* (\d+)', seg)) + (' return' if '(return)' in seg else '')
        elif k == 'note':
            nk = re.findall(r'NOTE_INSN_\w+', seg[:200])
            extra = ' ' + (nk[0] if nk else '')
        elif k == 'insn' and '(sequence[' in seg[:40]:
            extra = ' sequence'
        out.append('  ' * len(stack) + '%s%s %s%s' % (k, fl, uid, extra))
    return out


def highs(recs):
    """plan 982.5 (2) as copied: the records holding (high: or lo_sum, whole."""
    return [(u, k, CKD.body(x)) for u, k, x in recs if '(high:' in x or 'lo_sum' in x]


def reg_lines(ftext):
    """plan 982.5 (2) as copied: .lreg/.greg register lines of a function: 'Register N used ...', ';; N conflicts:', ';; N preferences:', the
    ';; Register dispositions' header, the disposition lines and the ';; N regs to allocate:' line (plan 984.11a 1)."""
    keep = []
    for l in ftext.split('\n'):
        if (l.startswith('Register ') or re.match(r';; \d+ regs to allocate:', l) or re.match(r';; \d+ (conflicts|preferences):', l) or l.startswith(';; Register dispositions')
                or re.match(r'^\d+ in \d+', l) or (l[:1].isdigit() and ' in ' in l)):
            keep.append(l)
    return keep


def stab_tuples(ob):
    return sorted((y['name'], y['type'], y['sect'], y['desc'], y['value']) for y in ob['symbols'] if y['stab'])


def stabs_compare(sa, sb, rid):
    """debug symbols with values: equal after renaming the run's absolute source path to the p29 relative one (plan 984.11)."""
    here = ABS_PREFIX + rid + '/' + os.path.join('src', REL)
    there = os.path.join('src', REL)
    norm = sorted((there if t[0] == here else t[0],) + tuple(t[1:]) for t in sa)
    return dict(only_here=[t for t in sa if t not in sb], only_base=[t for t in sb if t not in sa], equal_after_path=norm == sorted(sb))


def header(ob):
    return (ob['filetype'], ob['cputype'], ob['cpusubtype'], ob['flags'], ob['endian'])


def base_check(d):
    b = BASES[d]
    assert sha(b['stage'] + '.manifest.json') == b['stage_sha'] and sha(b['cmd']) == b['cmd_sha'] and sha(b['obj']) == b['obj_sha']
    assert sha(b['src']) == b['src_sha'] == sha(os.path.join(b['stage'], REL))
    import m5_sparc_probe as P
    assert ESPM.stage_check(b['nn']) == P.walk(b['stage'])


def compile_line(d):
    b = BASES[d]
    L = [l for l in open(b['cmd']).read().split('\n') if l.startswith('RUN ') and l.endswith(' -o ' + b['out'])]
    assert len(L) == 1 and ' -M ' not in L[0] and ' -c ' in L[0]
    return L[0]


def cmd_cmd(d):
    base_check(d)
    line = dump_line_s(compile_line(d), d)
    p = os.path.join('08_build/runs/tools', RID(d) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 984.11 (D317): diagnosis (not 07): the plan 984 p%s esp.c compiled once more with RTL dump flags in stage/%s, from %s\n'
                % (BASES[d]['nn'], d, BASES[d]['stage']))
        f.write(line + '\nEXPECT %s/%s\n' % (d, OBJ))
    print(p, 1, 1)


def equiv_data(d):
    import macho_obj
    base_check(d)
    rdir = os.path.join('08_build/runs', RID(d))
    o = os.path.join(rdir, 'out', d, OBJ)
    a, b = open(o, 'rb').read(), open(BASES[d]['obj'], 'rb').read()
    oa, ob = macho_obj.parse(a), macho_obj.parse(b)
    va = CKD.obj_view(oa, a)[0]
    vb = CKD.obj_view(ob, b)[0]
    st = stabs_compare(stab_tuples(oa), stab_tuples(ob), RID(d))
    log = os.path.join(rdir, 'out', '_log')
    files = sorted(os.path.relpath(os.path.join(x, f), os.path.join(rdir, 'out')) for x, _, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
    dumps = [f for f in files if f.startswith(d + '/' + DUMP)]
    e = collections.OrderedDict(
        base=BASES[d]['nn'], object=[o, sha(o)], header=list(header(oa)), header_equal=header(oa) == header(ob) and header(oa)[:2] == (1, 14),
        code_equal=va == vb, sections=[(s['name'], s['size'], len(s['relocs'])) for s in va['sections']], file_equal=a == b,
        stabs_only_here=st['only_here'], stabs_only_base=st['only_base'], stabs_equal_after_path=st['equal_after_path'],
        status=open(os.path.join(log, 'status')).read().split('\n'), stderr=open(os.path.join(log, '00.err'), 'rb').read().decode('latin-1'),
        stdout_size=os.path.getsize(os.path.join(log, '00.out')),
        dumps={f[len(d + '/' + DUMP):]: [os.path.getsize(os.path.join(rdir, 'out', f)), sha(os.path.join(rdir, 'out', f))] for f in dumps},
        passes_present=[x for x in PASSES if d + '/' + DUMP + x in dumps],
        passes_missing=[x for x in PASSES if d + '/' + DUMP + x not in dumps],
        other_files=[f for f in files if f not in dumps and f != d + '/' + OBJ and f not in LOGS and f != 'run.json'],
        dump_suffixes_exact=sorted(f[len(d + '/' + DUMP):] for f in dumps) == sorted(PASSES), logs_present=[f for f in LOGS if f in files])
    e['ok'] = (e['header_equal'] is True and e['code_equal'] is True and e['passes_missing'] == [] and e['status'] == ['00 0', '']
               and e['stderr'] == '' and e['other_files'] == [] and e['stabs_equal_after_path'] is True
               and e['dump_suffixes_exact'] is True and e['logs_present'] == list(LOGS)
               and [t[0] for t in e['stabs_only_here']] == [ABS_PREFIX + RID(d) + '/' + os.path.join('src', REL)]
               and [t[0] for t in e['stabs_only_base']] == [os.path.join('src', REL)])
    return e


def cmd_equiv(d):
    print(json.dumps(equiv_data(d), indent=1))


def dumps_text(base):
    out = []
    for fn in FUNCS:
        for ps in PASSES:
            f = base + ps
            if not os.path.exists(f):
                out.append('== %s %s: missing' % (fn, ps)); continue
            ft = function_text(open(f, encoding='latin-1').read(), fn)
            recs = CKD.parse_dump(ft)
            out.append('== %s %s order: %s' % (fn, ps, ' | '.join(x.strip() for x in order(ft))))
            out += ['   ' + x for x in order(ft)]
            out.append('== %s %s highs: %d' % (fn, ps, len(highs(recs))))
            out += ['   %4s %-9s %s' % (u, k, x) for u, k, x in highs(recs)]
            out.append('== %s %s records: %d' % (fn, ps, len(recs)))
            out += ['   %4s %-9s %s' % (u, k, x) for u, k, x in recs]
            if ps in ('lreg', 'greg'):
                rl = reg_lines(ft)
                out.append('== %s %s register lines: %d' % (fn, ps, len(rl)))
                out += ['   ' + l for l in rl]
    return out


def cmd_dumps(d, outp):
    assert not os.path.exists(outp), outp
    e = equiv_data(d)
    assert e['ok'] is True, '%s not equivalent: the dumps are not read (plan 984.11)' % d
    out = dumps_text(os.path.join('08_build/runs', RID(d), 'out', d, DUMP))
    open(outp, 'w').write('\n'.join(out) + '\n')
    print(outp, len(out))


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'cmd' and a[1] in BASES:
        cmd_cmd(a[1])
    elif len(a) == 2 and a[0] == 'equiv' and a[1] in BASES:
        cmd_equiv(a[1])
    elif len(a) == 3 and a[0] == 'dumps' and a[1] in BASES:
        cmd_dumps(a[1], a[2])
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
