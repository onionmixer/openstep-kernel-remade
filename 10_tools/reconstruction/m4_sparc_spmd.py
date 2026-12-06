#!/usr/bin/env python3
"""m4_sparc_spmd.py -- plan 982 (D307): RTL diagnosis step 1 of the remaining _scsi_rname/_scsi_mname differences of the SPARC S probe
(07 unchanged, compile only).  Runs m4p982-d01 (the plan 982 p05 scsi_subr.c, stage m4p982-p05-stage) and m4p982-d02 (p02, m4p982-p02-stage)
compile the candidate once more with the GCC RTL dump flags inside RUNIN stage/dNN (the compile line chosen by its -o); per run the object
must equal the pNN object in its header (file type, cpu type and subtype, flags, endianness) and code (sections, bytes, relocations,
non-debug symbols) and in its debug symbols with values apart from the one source path, before the dumps are read (plan 982.5/982.6).
The dumps are read inside ';; Function scsi_dname / scsi_rname / scsi_mname' only: every record whole, the order of the boundary records
(nested sequence records included, with their flags such as /u), the records holding (high: or lo_sum, and the .lreg/.greg register
lines (use statistics, conflicts, preferences, dispositions).  Derived from m4_sparc_sccd.py step 1 (that file, m4_sparc_ckd.py and
m4_sparc_spm.py unchanged).
Step 2 (plan 982.7/982.8): run m4p982-v01 compiles the control v00 (p02 unchanged) and the rname/mname variants v01-v03 (scratch/p982/iter/vNN,
each the p02 text with fixed insertions built by vtext) at src/m4probe982/vNN/scsi_subr.c beside an unchanged copy of m4p982-p02-stage, one
RUNIN stage/vNN line each with the dumps; judged with the m4_sparc_spm gates, L1, data check and judge.
  python3 10_tools/reconstruction/m4_sparc_spmd.py cmd dNN | equiv dNN | dumps dNN OUT | vsrc v01 | stage v01 | cmd v01 | compare v01 OUT.json
  | dumps v01 OUT | record OUT.json DUMPS_D01 DUMPS_D02 DUMPS_V01 CMP_V01-1.json
Batch v02 (plan 982.10, D308): control v10 (p02) and v11-v14 (inverted conditions; VBODY), the same commands with v02, then
  record2 v02 OUT.json DUMPS_V02 CMP_V02-1.json
Batch v03 (plan 982.13, D309): control v20 (p02) and v21-v23 (rname as v11; mname goto / conditional-expression forms), likewise.
Batch v04 (plan 982.16, D310): control v30 (p02) and v31-v32 (rname as v11; mname inner conditional expression with swapped arms), likewise.
"""
import sys, os, re, json, hashlib, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_sparc_ckd as CKD          # generic parts only: DFLAGS, PASSES, parse_dump, body, obj_view
import m4_sparc_spm as SPM          # the plan 982 stage check

BASES = collections.OrderedDict()
BASES['d01'] = {'nn': '05', 'stage': '08_build/runs/tools/m4p982-p05-stage', 'cmd': '08_build/runs/tools/m4p982-sparc-p05.cmd', 'obj': '08_build/runs/m4p982-sparc-p05/out/P982p05__S__scsi_subr.o', 'src': 'scratch/p982/iter/p05/scsi_subr.c', 'out': 'stage/P982p05__S__scsi_subr.o', 'cmd_sha': '2b1a79d5d74e77c374d2b2616f9ebc829b914b40aeadef658d002af16120046e', 'obj_sha': 'dd7b536c2df3bf80ab18dedfd0c43b1356455c135720c1a861abd558cd8cfae1', 'src_sha': '776b8a147d0dbfee9e9c069c359f396b50cc0c6e06c6afa9da3e0144b4d111d3', 'stage_sha': 'dad5e75f7a59adc1318e2efe8bd87722739582c4981567def48f78a63f8d1efc'}
BASES['d02'] = {'nn': '02', 'stage': '08_build/runs/tools/m4p982-p02-stage', 'cmd': '08_build/runs/tools/m4p982-sparc-p02.cmd', 'obj': '08_build/runs/m4p982-sparc-p02/out/P982p02__S__scsi_subr.o', 'src': 'scratch/p982/iter/p02/scsi_subr.c', 'out': 'stage/P982p02__S__scsi_subr.o', 'cmd_sha': 'ff176ae88924a4c19835f5fe73b52eab81278ea5bfb059fc78564df7a7415932', 'obj_sha': 'a8365ef836c97e49e69c0b12c717fd58a3f6197547e37d7ce8ea3a0fa29e6193', 'src_sha': 'edeefb2af5241f8dd1a17c19bcdefd62945f37db92ddffb23b7af485e74cf963', 'stage_sha': '004a33bcd45f83d861a4d6a5185bb1d1184e4e1f1e82cf682b5fd0bf87201fdd'}
REL = 'src/bsd/dev/sparc/scsi_subr.c'
OBJ = 'scsi_subr.o'
DUMP = 'scsi_subr.c.'
DFLAGS = CKD.DFLAGS
PASSES = CKD.PASSES
RID = lambda d: 'm4p982-' + d
FUNCS = ('scsi_dname', 'scsi_rname', 'scsi_mname')
ABS_PREFIX = '/ndrv/openstep-kernel-remade/08_build/runs/'
BOUNDARY = re.compile(r'\((code_label|jump_insn|call_insn|barrier|note|insn)((?:/\w)*) (\d+) ')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m4_sparc_spmd.py) ----
def dump_line_s(comp, d, base=None, src_rel=REL):
    """the pNN compile RUN line -> 'RUNIN stage/<d> ...': '@R/' before the -imacros file, the 11 -I directories and the -c source, the dump
    flags before -g, output @R/stage/<d>/scsi_subr.o; every other word unchanged (plan 982.5).  base: the run whose compile line is given
    (default d; a variant line uses base 'd02'); src_rel: the source under the run's src/ (default the unit path; plan 982.7)."""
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
    """plan 982.5 (1): every record head (code_label, jump_insn, call_insn, barrier, note, insn) at any nesting depth in text order, as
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
    """plan 982.5 (2): the records holding (high: or lo_sum, whole."""
    return [(u, k, CKD.body(x)) for u, k, x in recs if '(high:' in x or 'lo_sum' in x]


def reg_lines(ftext):
    """plan 982.5 (2): .lreg/.greg register lines of a function: 'Register N used ...', ';; N conflicts:', ';; N preferences:', the
    ';; Register dispositions' header and the disposition lines."""
    keep = []
    for l in ftext.split('\n'):
        if (l.startswith('Register ') or re.match(r';; \d+ (conflicts|preferences):', l) or l.startswith(';; Register dispositions')
                or re.match(r'^\d+ in \d+', l) or (l[:1].isdigit() and ' in ' in l)):
            keep.append(l)
    return keep


def stab_tuples(ob):
    return sorted((y['name'], y['type'], y['sect'], y['desc'], y['value']) for y in ob['symbols'] if y['stab'])


def stabs_compare(sa, sb, rid):
    """debug symbols with values: equal after renaming the run's absolute source path to the pNN relative one (plan 982.5)."""
    here = ABS_PREFIX + rid + '/' + os.path.join('src', REL)
    there = os.path.join('src', REL)
    norm = sorted((there if t[0] == here else t[0],) + tuple(t[1:]) for t in sa)
    return dict(only_here=[t for t in sa if t not in sb], only_base=[t for t in sb if t not in sa], equal_after_path=norm == sorted(sb))


def header(ob):
    return (ob['filetype'], ob['cputype'], ob['cpusubtype'], ob['flags'], ob['endian'])


# ---- file parts ----
def base_check(d):
    b = BASES[d]
    assert sha(b['stage'] + '.manifest.json') == b['stage_sha'] and sha(b['cmd']) == b['cmd_sha'] and sha(b['obj']) == b['obj_sha']
    assert sha(b['src']) == b['src_sha'] == sha(os.path.join(b['stage'], REL))
    import m5_sparc_probe as P
    assert SPM.stage_check(b['nn']) == P.walk(b['stage'])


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
        f.write('# plan 982 (D307): diagnosis (not 07): the plan 982 p%s scsi_subr.c compiled once more with RTL dump flags in stage/%s, from %s\n'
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
        other_files=[f for f in files if f not in dumps and f != d + '/' + OBJ and not f.startswith('_log/') and f != 'run.json'])
    e['ok'] = (e['header_equal'] is True and e['code_equal'] is True and e['passes_missing'] == [] and e['status'] == ['00 0', '']
               and e['stderr'] == '' and e['other_files'] == [] and e['stabs_equal_after_path'] is True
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
    assert e['ok'] is True, '%s not equivalent: the dumps are not read (plan 982.5)' % d
    out = dumps_text(os.path.join('08_build/runs', RID(d), 'out', d, DUMP))
    open(outp, 'w').write('\n'.join(out) + '\n')
    print(outp, len(out))


# ---- step 2: the variant run v01 (plan 982.7/982.8) ----
BATCH = {'v01': ['v00', 'v01', 'v02', 'v03'], 'v02': ['v10', 'v11', 'v12', 'v13', 'v14'], 'v03': ['v20', 'v21', 'v22', 'v23'], 'v04': ['v30', 'v31', 'v32']}
DEC = {'v01': 'D307', 'v02': 'D308', 'v03': 'D309', 'v04': 'D310'}
CONTROL = ('v00', 'v10', 'v20', 'v30')
RB_P02 = ('\tif (reason <= 20)\n\t\treturn (scsi_reason_names[reason]);\n'
          '\tsprintf(scsi_name_buf, "<unkown reason 0x%x>", reason);\n\treturn (scsi_name_buf);\n')
MB_P02 = ('\tif (msg <= 17)\n\t\treturn (scsi_msg_names[msg]);\n\telse if ((msg & 0x98) == 0x80)\n\t\treturn ("IDENTIFY");\n'
          '\tsprintf(scsi_name_buf, "<unknown msg 0x%x>", msg);\n\treturn (scsi_name_buf);\n')
RB_INV = ('\tif (reason > 20) {\n\t\tsprintf(scsi_name_buf, "<unkown reason 0x%x>", reason);\n\t\treturn (scsi_name_buf);\n\t}\n'
          '\treturn (scsi_reason_names[reason]);\n')
RB_INV_ELSE = ('\tif (reason > 20) {\n\t\tsprintf(scsi_name_buf, "<unkown reason 0x%x>", reason);\n\t\treturn (scsi_name_buf);\n\t} else\n'
               '\t\treturn (scsi_reason_names[reason]);\n')
MB_INV2 = ('\tif (msg <= 17)\n\t\treturn (scsi_msg_names[msg]);\n\telse if ((msg & 0x98) != 0x80) {\n'
           '\t\tsprintf(scsi_name_buf, "<unknown msg 0x%x>", msg);\n\t\treturn (scsi_name_buf);\n\t}\n\treturn ("IDENTIFY");\n')
MB_INV2_ELSE = ('\tif (msg <= 17)\n\t\treturn (scsi_msg_names[msg]);\n\telse if ((msg & 0x98) != 0x80) {\n'
                '\t\tsprintf(scsi_name_buf, "<unknown msg 0x%x>", msg);\n\t\treturn (scsi_name_buf);\n\t} else\n\t\treturn ("IDENTIFY");\n')
MB_INV1 = ('\tif (msg > 17) {\n\t\tif ((msg & 0x98) == 0x80)\n\t\t\treturn ("IDENTIFY");\n'
           '\t\tsprintf(scsi_name_buf, "<unknown msg 0x%x>", msg);\n\t\treturn (scsi_name_buf);\n\t}\n\treturn (scsi_msg_names[msg]);\n')
MB_INV12 = ('\tif (msg > 17) {\n\t\tif ((msg & 0x98) != 0x80) {\n\t\t\tsprintf(scsi_name_buf, "<unknown msg 0x%x>", msg);\n'
            '\t\t\treturn (scsi_name_buf);\n\t\t}\n\t\treturn ("IDENTIFY");\n\t}\n\treturn (scsi_msg_names[msg]);\n')
VBODY = {'v11': (RB_INV, MB_INV2), 'v12': (RB_INV_ELSE, MB_INV2_ELSE), 'v13': (RB_P02, MB_INV1), 'v14': (RB_P02, MB_INV12)}   # plan 982.10/982.11
MB_GOTO = ('\tif (msg <= 17)\n\t\treturn (scsi_msg_names[msg]);\n\tif ((msg & 0x98) != 0x80)\n\t\tgoto unknown;\n\treturn ("IDENTIFY");\nunknown:\n'
           '\tsprintf(scsi_name_buf, "<unknown msg 0x%x>", msg);\n\treturn (scsi_name_buf);\n')
MB_TERN2 = ('\tif (msg <= 17)\n\t\treturn (scsi_msg_names[msg]);\n\treturn ((msg & 0x98) == 0x80 ? "IDENTIFY" :\n'
            '\t    (sprintf(scsi_name_buf, "<unknown msg 0x%x>", msg), scsi_name_buf));\n')
MB_TERN = ('\treturn (msg <= 17 ? scsi_msg_names[msg] :\n\t    (msg & 0x98) == 0x80 ? "IDENTIFY" :\n'
           '\t    (sprintf(scsi_name_buf, "<unknown msg 0x%x>", msg), scsi_name_buf));\n')
VBODY.update({'v21': (RB_INV, MB_GOTO), 'v22': (RB_INV, MB_TERN2), 'v23': (RB_INV, MB_TERN)})          # plan 982.13/982.14
MB_TERN2S = ('\tif (msg <= 17)\n\t\treturn (scsi_msg_names[msg]);\n\treturn ((msg & 0x98) != 0x80 ?\n'
             '\t    (sprintf(scsi_name_buf, "<unknown msg 0x%x>", msg), scsi_name_buf) :\n\t    "IDENTIFY");\n')
MB_TERNS = ('\treturn (msg <= 17 ? scsi_msg_names[msg] :\n\t    ((msg & 0x98) != 0x80 ?\n'
            '\t    (sprintf(scsi_name_buf, "<unknown msg 0x%x>", msg), scsi_name_buf) :\n\t    "IDENTIFY"));\n')
VBODY.update({'v31': (RB_INV, MB_TERN2S), 'v32': (RB_INV, MB_TERNS)})                                # plan 982.16/982.17
VLINE = {'v01': '\tchar *s;', 'v02': '\textern int sprintf();', 'v03': '\t/* no declaration */'}
VSRC = lambda v: 'scratch/p982/iter/%s/scsi_subr.c' % v
VREL = lambda v: 'src/m4probe982/%s/scsi_subr.c' % v
VSTAGE = lambda r: '08_build/runs/tools/m4p982-%s-stage' % r
FP = lambda r: ('08_build/artifacts/m4p982/%s-tools-pre.txt' % r, '08_build/artifacts/m4p982/%s-tools-post.txt' % r)
FP_REF = '08_build/artifacts/m3p981/tools-post.txt'
WINDOWS = collections.OrderedDict([('_scsi_rname', (0xf00b9394, 68)), ('_scsi_mname', (0xf00b93d8, 92))])
TEXT0, TEXT_SIZE = 0xf00b8f08, 1428
R_SITE = '\nscsi_rname(reason)\n\tu_char reason;\n{\n'
M_SITE = '\nscsi_mname(msg)\n\tu_char msg;\n{\n'


def vtext(base, v):
    """plan 982.8: v00 = the p02 text; otherwise the p02 text with, after the rname head R_SITE, the marker line, the variant line and a blank
    line, and after the mname head M_SITE the variant line and a blank line; nothing else."""
    if v in CONTROL:
        return base
    if v in VBODY:
        return vbody_text(base, v)
    assert base.count(R_SITE) == 1 and base.count(M_SITE) == 1 and '/* plan 982 ' not in base
    t = base.replace(R_SITE, R_SITE + '\t/* plan 982 %s */\n%s\n\n' % (v, VLINE[v]))
    return t.replace(M_SITE, M_SITE + '%s\n\n' % VLINE[v])


def vbody_text(base, v):
    """plan 982.10: the p02 text with the rname body (after R_SITE up to the first '\n}\n') replaced by the marker line and VBODY[v][0], and
    the mname body (after M_SITE) by VBODY[v][1]; the bodies found must be the p02 bodies (this pinned text only, not a C parser)."""
    assert base.count(R_SITE) == 1 and base.count(M_SITE) == 1 and '/* plan 982 ' not in base
    out = base
    for site, body, mark in ((R_SITE, VBODY[v][0], '\t/* plan 982 %s */\n' % v), (M_SITE, VBODY[v][1], '')):
        i = out.index(site) + len(site)
        j = out.index('\n}\n', i - 1) + 1
        assert out[i:j] == {R_SITE: RB_P02, M_SITE: MB_P02}[site], site
        out = out[:i] + mark + body + out[j:]
    return out


def variant_ok(base, text, v):
    return text == vtext(base, v)


def batch_lines(comp, r):
    runs = [dump_line_s(comp, v, base='d02', src_rel=VREL(v)) for v in BATCH[r]]
    exps = ['EXPECT %s/%s' % (v, OBJ) for v in BATCH[r]]
    assert len(set(runs)) == len(runs) == len(exps) == len(BATCH[r])
    return runs, exps


def word_diffs(O, d, ob):
    """plan 982.8: per window function the function-relative offsets of words that differ from the original outside relocation sites, and of
    relocation-site words whose register fields (rd, rs1 of format 2/3; not call displacements) differ; None unless the text is 1428 B."""
    s = [x for x in ob['sections'] if x['sectname'] == '__text'][0]
    if s['size'] != TEXT_SIZE:
        return None
    rel = {r['address'] for r in s['relocs']}
    out = collections.OrderedDict()
    for n, (a, sz) in WINDOWS.items():
        k0 = a - TEXT0
        plain, regs = [], []
        for k in range(k0, k0 + sz, 4):
            x = int.from_bytes(d[s['offset'] + k:s['offset'] + k + 4], 'big')
            y = int.from_bytes(O.img.read(a + k - k0, 4), 'big')
            if x == y:
                continue
            if k not in rel:
                plain.append(k - k0)
            elif x >> 30 == 0 and (x >> 25) & 31 != (y >> 25) & 31:
                regs.append(k - k0)
            elif x >> 30 in (2, 3) and ((x >> 25) & 31, (x >> 14) & 31) != ((y >> 25) & 31, (y >> 14) & 31):
                regs.append(k - k0)
        out[n] = dict(plain=plain, register_fields=regs)
    return out


def vstage_check(r):
    import m5_sparc_probe as P
    base_check('d02')
    b = BASES['d02']
    bw = P.walk(b['stage'])
    w = P.walk(VSTAGE(r))
    m = json.load(open(VSTAGE(r) + '.manifest.json'))
    add = {VREL(v): sha(VSRC(v)) for v in BATCH[r]}
    assert {k: h for k, h in w.items() if k not in add} == bw and all(w[k] == h for k, h in add.items()) and len(w) == len(bw) + len(add)
    assert m == dict(plan=982, run=RID(r), base=b['stage'], base_manifest_sha256=b['stage_sha'], stage=VSTAGE(r), added=add,
                     sources={VREL(v): VSRC(v) for v in BATCH[r]})
    base = open(b['src']).read()
    assert all(variant_ok(base, open(VSRC(v)).read(), v) for v in BATCH[r])
    bb = open(b['src'], 'rb').read().decode('latin1')                                    # plan 982.11 row 38: bytes, no newline translation
    assert all(open(VSRC(v), 'rb').read() == vtext(bb, v).encode('latin1') for v in BATCH[r])
    return w


def cmd_vsrc(r):
    base_check('d02')
    base = open(BASES['d02']['src'], 'rb').read().decode('latin1')
    for v in BATCH[r]:
        p = VSRC(v)
        assert not os.path.exists(p), p
        os.makedirs(os.path.dirname(p))
        open(p, 'wb').write(vtext(base, v).encode('latin1'))
        print(p, open(p).read().count('\n'))


def cmd_vstage(r):
    import shutil
    base_check('d02')
    b = BASES['d02']
    st = VSTAGE(r)
    assert not os.path.exists(st) and not os.path.exists(st + '.manifest.json'), st
    base = open(b['src']).read()
    for v in BATCH[r]:
        assert variant_ok(base, open(VSRC(v)).read(), v), v
    shutil.copytree(b['stage'], st, symlinks=False)
    for v in BATCH[r]:
        d = os.path.join(st, VREL(v))
        assert not os.path.exists(d)
        os.makedirs(os.path.dirname(d))
        shutil.copyfile(VSRC(v), d)
        os.chmod(d, 0o644)
    json.dump(dict(plan=982, run=RID(r), base=b['stage'], base_manifest_sha256=b['stage_sha'], stage=st, added={VREL(v): sha(VSRC(v)) for v in BATCH[r]},
                   sources={VREL(v): VSRC(v) for v in BATCH[r]}), open(st + '.manifest.json', 'w'), indent=1)
    w = vstage_check(r)
    print('stage', st, len(w), 'added', len(BATCH[r]))


def cmd_vcmd(r):
    vstage_check(r)
    runs, exps = batch_lines(compile_line('d02'), r)
    p = os.path.join('08_build/runs/tools', RID(r) + '.cmd')
    assert not os.path.exists(p), p
    with open(p, 'w') as f:
        f.write('# plan 982 (%s): diagnosis (not 07): the control %s (p02 unchanged) and the rname/mname variants %s (scratch/p982/iter), '
                'each with RTL dump flags in stage/<variant>, from %s\n' % (DEC[r], BATCH[r][0], ','.join(BATCH[r][1:]), VSTAGE(r)))
        f.write('\n'.join(runs + exps) + '\n')
    print(p, len(runs), len(exps))


def run_checks(r, runs, exps):
    """spm run_info's checks for a RUNIN batch (plan 982.8 row 44): no FAILED, DONE id, inputs (twice and now), src = the stage, tools,
    prepare source, regular files only, the run lines and the cmd file, published, status lines all 0, the output manifest."""
    import m5_sparc_probe as P
    import m5_sparc_vmunix as V
    rdir = os.path.join('08_build/runs', RID(r))
    chk = collections.OrderedDict()
    chk['no_FAILED'] = not os.path.exists(os.path.join(rdir, 'FAILED'))
    chk['DONE_id'] = open(os.path.join(rdir, 'DONE')).read().split() == [RID(r), str(len(runs))]
    exp = open(os.path.join(rdir, 'input.expected')).read()
    chk['inputs'] = open(os.path.join(rdir, 'input.actual')).read() == exp == open(os.path.join(rdir, 'input.actual2')).read()
    chk['input_files_now'] = all(sha(os.path.join(rdir, rel)) == h and os.path.getsize(os.path.join(rdir, rel)) == int(sz)
                                 for h, sz, rel in (l.split(' ') for l in exp.split('\n') if l))
    chk['src_is_stage'] = {l.split(' ')[2][4:]: (l.split(' ')[0], int(l.split(' ')[1])) for l in exp.split('\n') if l and l.split(' ')[2].startswith('src/')} == \
        {k: (h, os.path.getsize(os.path.join(VSTAGE(r), k))) for k, h in P.walk(VSTAGE(r)).items()}
    chk['tools'] = open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read() == open(V.TOOLS_REF).read()
    chk['prepare_src'] = os.path.normpath(json.load(open(os.path.join(rdir, 'prepare.json')))['src']) == VSTAGE(r)
    chk['regular_only'] = open(os.path.join(rdir, 'nonregular')).read() == '' and open(os.path.join(rdir, 'hardlinks')).read() == ''
    rc = open(os.path.join(rdir, 'run.cmd')).read().split('\n')
    chk['run_line'] = [l for l in rc if l.startswith('RUNIN ')] == runs and [l for l in rc if l.startswith('EXPECT ')] == exps
    chk['cmd_file'] = open(os.path.join('08_build/runs/tools', RID(r) + '.cmd')).read().split('\n')[1:-1] == runs + exps
    pub = os.path.isdir(os.path.join(rdir, 'out'))
    chk['published'] = pub
    base = os.path.join(rdir, 'out' if pub else 'stage')
    status = [l.split() for l in open(os.path.join(base, '_log', 'status')).read().splitlines()]
    chk['status'] = [x[0] for x in status] == ['%02d' % i for i in range(len(runs))] and all(x[1] == '0' for x in status)
    if pub:
        man = {}
        for l in open(os.path.join(rdir, 'output.manifest')).read().split('\n'):
            if l.strip():
                h, sz, rel = l.split(' ')
                assert rel not in man
                man[rel] = (h, int(sz))
        outset = sorted(os.path.relpath(os.path.join(dp, f), os.path.join(rdir, 'out')) for dp, ds, fs in os.walk(os.path.join(rdir, 'out')) for f in fs)
        chk['output_manifest'] = (sorted(x[len('stage/'):] for x in man) == [x for x in outset if x != 'run.json']
                                  and all((sha(os.path.join(rdir, 'out', x[len('stage/'):])), os.path.getsize(os.path.join(rdir, 'out', x[len('stage/'):]))) == man[x] for x in man))
    return rdir, base, status, chk


def bss_relocs(ob):
    """m4_sparc_spm.compare_unit's plan 963 count of the text relocations designating the __bss (PAIR grouping and scattered values kept)."""
    import sparc_reloc as R
    tsec = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
    bidx = [s['index'] for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__bss')]
    n = 0
    if bidx:
        for i, r, pair in R.entries(tsec['relocs']):
            if not r.get('extern') and r.get('symbolnum') == bidx[0]:
                n += 1
            elif r.get('scattered') and r.get('value') is not None and any(s['index'] == bidx[0] and s['addr'] <= r['value'] < s['addr'] + s['size'] for s in ob['sections']):
                n += 1
    return n


def cmd_vcompare(r, outp):
    import macho_obj
    import m5_sparc_probe as P
    from m5_sparc_vmkern import obj_symbols
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    O = P.OrigImg('sparc')
    S = collections.OrderedDict()
    S['image_sha_ok'] = sha(P.IMG['sparc']) == P.IMG_SHA['sparc']
    try:
        vstage_check(r)
        S['stage_ok'] = True
    except (AssertionError, KeyError):
        S['stage_ok'] = False
    f2 = [open(x).read() for x in FP(r)]
    S['fingerprints_ok'] = f2[0] == f2[1] == open(FP_REF).read()
    S['original_ok'] = SPM.original_ok(O)
    orig_names = {y['name'] for y in O.img.o['symbols'] if not y['stab'] and y['kind'] == 'SECT'}
    image_names = {y['name'] for y in O.img.o['symbols'] if not y['stab']}
    runs, exps = batch_lines(compile_line('d02'), r)
    rdir, base, status, chk = run_checks(r, runs, exps)
    S['run_checks'] = chk
    run_ok = all(chk.values())
    b = BASES['d02']
    bd = open(b['obj'], 'rb').read()
    bo = macho_obj.parse(bd)
    bv = CKD.obj_view(bo, bd)[0]
    pv0 = os.path.join(base, BATCH[r][0], OBJ)
    if os.path.isfile(pv0):
        d0 = open(pv0, 'rb').read()
        o0 = macho_obj.parse(d0)
        S['control_ok'] = CKD.obj_view(o0, d0)[0] == bv and header(o0) == header(bo)      # plan 982.8 row 39
    else:
        S['control_ok'] = False
    S['global_ok'] = all(S[k] for k in ('image_sha_ok', 'stage_ok', 'fingerprints_ok', 'original_ok', 'control_ok'))
    odata = O.img.read(SPM.DATA, SPM.ORIG_DATA_LEN)
    U = collections.OrderedDict()
    for j, v in enumerate(BATCH[r]):
        u = collections.OrderedDict(source=VSRC(v), source_sha256=sha(VSRC(v)), index=j, status_line=status[j] if j < len(status) else None,
                                    dependency='not run (no -M line in the batch)')
        p = os.path.join(base, v, OBJ)
        errb = open(os.path.join(base, '_log', '%02d.err' % j), 'rb').read()
        u['stderr'] = errb.decode('latin1')[:3000]
        u['stderr_empty'] = errb == b''
        compiled = run_ok and j < len(status) and status[j][1] == '0' and os.path.isfile(p)
        if compiled:
            d = open(p, 'rb').read()
            ob = macho_obj.parse(d)
            u['object'] = [p, sha(p)]
            u['code_equal_p02'] = CKD.obj_view(ob, d)[0] == bv
            u['sections'] = [[s['segname'], s['sectname'], s['size'], s.get('nreloc')] for s in ob['sections']]
            syms = obj_symbols(ob)
            g = SPM.gates(ob, syms, 'scsi_subr', orig_names, image_names)
            u['gates'] = g
            places = {k: int(x, 16) for k, x in SPM.want_places('scsi_subr').items()}
            sname = {s['index']: '%s,%s' % (s['segname'], s['sectname']) for s in ob['sections']}
            c = O.mod.compare(O.img, p, places, None, {'__TEXT,__text'})
            u['l1'] = dict(verdict=c['object_verdict'], reasons=c['object_reasons'])
            u['placements'] = {k: (hex(x) if x is not None else None) for k, x in c['placements'].items()}
            u['functions'] = [dict(names=f['names'], section=f['section'], range=f['object_range'], image_range=f['image_range'], verdict=f['verdict'],
                                   bytes=f['byte_differences'], refs_differ=f['refs_differ'], refs_unverified=len(f['refs_unverified']),
                                   diff_offsets=f['diff_offsets'][:16], data_sections={sname[k]: x for k, x in sorted(f['data_sections'].items())})
                              for f in c['functions']]
            u['word_diffs'] = word_diffs(O, d, ob)
            ds = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
            l1d = (c.get('sections') or {}).get('__DATA,__data')
            u['data'] = SPM.data_check_s(d[ds[0]['offset']:ds[0]['offset'] + ds[0]['size']] if len(ds) == 1 else None,
                                         ds[0]['relocs'] if len(ds) == 1 else [], odata, l1d)
            u['bss_relocs'] = bss_relocs(ob)
            u.update(SPM.judge(run_ok, True, True, g, u['l1'], u['placements'], u['functions'], 'scsi_subr', S['global_ok'], u['data']['ok'],
                               u['stderr_empty'], u['bss_relocs']))
        else:
            u.update(SPM.judge(run_ok, True, False, None, None, None, None, 'scsi_subr', S['global_ok'], False, u['stderr_empty'], 0))
        U[v] = u
    S['variants'] = U
    S['statuses'] = {v: x['status'] for v, x in U.items()}
    S['supported'] = [v for v, x in U.items() if x['supported']]
    S['text_data_supported'] = [v for v, x in U.items() if x['text_data_supported']]          # plan 982.8 row 1
    here = os.path.dirname(os.path.abspath(__file__))
    files = [b['stage'] + '.manifest.json', VSTAGE(r) + '.manifest.json', FP_REF, b['src'], b['obj'], b['cmd']] + list(FP(r)) + [VSRC(v) for v in BATCH[r]] + \
        [os.path.join('08_build/runs/tools', RID(r) + '.cmd'), os.path.join(rdir, 'run.cmd'), os.path.join(rdir, 'output.manifest')]
    json.dump(dict(plan=982, decision=DEC[r], run=RID(r), stage=VSTAGE(r), image=dict(path=P.IMG['sparc'], sha256=P.IMG_SHA['sparc']),
                   inputs={x: sha(x) for x in files}, tools={nm: sha(os.path.join(here, nm)) for nm in TOOLS},
                   limits='SPARC only, compile only; diagnosis: variants at probe paths (src/m4probe982/vNN), not the unit path; 07 unchanged; '
                          'a supported variant is only a text candidate; the plan 982 unit gates and judge with one compile line per variant',
                   summary=S), open(outp, 'w'), indent=1)
    print(json.dumps(dict(global_ok=S['global_ok'], control_ok=S['control_ok'], run_ok=run_ok, statuses=S['statuses'], supported=S['supported'],
                          text_data_supported=S['text_data_supported'],
                          diffs={v: (x.get('word_diffs'), [(f['names'][0], f['bytes']) for f in x.get('functions', []) if f['bytes']],
                                     (x.get('data') or {}).get('ok'), x.get('stderr_empty')) for v, x in U.items()}), indent=1))


def cmd_vdumps(r, outp):
    assert not os.path.exists(outp), outp
    out = []
    for v in BATCH[r]:
        out.append('#### %s' % v)
        out += dumps_text(os.path.join('08_build/runs', RID(r), 'out', v, DUMP))
    open(outp, 'w').write('\n'.join(out) + '\n')
    print(outp, len(out))


TOOLS = ('m4_sparc_spmd.py', 'm4_sparc_ckd.py', 'm4_sparc_spm.py', 'm4_sparc_rdm.py', 'm4_sparc_mdc.py', 'm5_sparc_vmunix.py', 'm3_sparc_wide.py',
         'm5_sparc_vmkern.py', 'm5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'sparc_reloc.py', 'macho_obj.py', 'kr_run.py')


def cmd_record2(r, outp, dumps, c1, c2):
    """plan 982.10: the record of a later variant batch r: its two comparisons (distinct paths, non-empty, the same bytes), the dump reading
    and per variant the status, word differences and objects."""
    assert r != 'v01' and outp.endswith('.json') and not os.path.exists(outp), outp
    assert c1 != c2 and open(c1, 'rb').read() != b'' and open(c2, 'rb').read() == open(c1, 'rb').read(), (c1, c2)
    cs = json.load(open(c1))
    assert cs['run'] == RID(r) and cs['decision'] == DEC[r]
    s = cs['summary']
    S = collections.OrderedDict(compare=[c1, sha(c1)], second=[c2, sha(c2)], dumps_read=[dumps, sha(dumps), open(dumps).read().count('\n')],
                                global_ok=s['global_ok'], run_ok=all(s['run_checks'].values()), control_ok=s['control_ok'],
                                supported=s['supported'], text_data_supported=s['text_data_supported'],
                                variants={v: dict(source=[u['source'], u['source_sha256']], status=u['status'], word_diffs=u.get('word_diffs'),
                                                  bytes=[(f['names'][0], f['bytes']) for f in u.get('functions', []) if f['bytes']],
                                                  code_equal_p02=u.get('code_equal_p02'), object=u.get('object')) for v, u in s['variants'].items()})
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=982, decision=DEC[r], run=RID(r), summary=S, tools={nm: sha(os.path.join(here, nm)) for nm in TOOLS},
                   limits='SPARC only, compile only; diagnosis at probe paths; 07 unchanged; a supported variant is only a text candidate'),
              open(outp, 'w'), indent=1)
    print(json.dumps(dict(control_ok=S['control_ok'], supported=S['supported'], text_data_supported=S['text_data_supported']), indent=1))


def cmd_record(outp, dumps_d01, dumps_d02, dumps_v01, c1, c2):
    """the plan 982 diagnosis record: per step-1 run the base pins, the equivalence and the dump reading output; the v01 dump reading and
    its two comparisons (the same bytes; plan 982.7)."""
    assert outp.endswith('.json') and not os.path.exists(outp), outp
    assert c1 != c2 and open(c1, 'rb').read() != b'' and open(c2, 'rb').read() == open(c1, 'rb').read(), (c1, c2)
    S = collections.OrderedDict()
    for d, p in (('d01', dumps_d01), ('d02', dumps_d02)):
        e = equiv_data(d)
        S[d] = collections.OrderedDict(base=BASES[d], equivalence=e, ok=e['ok'], dumps_read=[p, sha(p), open(p).read().count('\n')],
                                       cmd=[os.path.join('08_build/runs/tools', RID(d) + '.cmd'), sha(os.path.join('08_build/runs/tools', RID(d) + '.cmd'))])
    cs = json.load(open(c1))
    assert cs['run'] == RID('v01')
    s = cs['summary']
    S['v01'] = collections.OrderedDict(compare=[c1, sha(c1)], second=[c2, sha(c2)], dumps_read=[dumps_v01, sha(dumps_v01), open(dumps_v01).read().count('\n')],
                                       global_ok=s['global_ok'], run_ok=all(s['run_checks'].values()), control_ok=s['control_ok'],
                                       supported=s['supported'], text_data_supported=s['text_data_supported'],
                                       variants={v: dict(source=[u['source'], u['source_sha256']], status=u['status'], word_diffs=u.get('word_diffs'),
                                                         code_equal_p02=u.get('code_equal_p02'), object=u.get('object')) for v, u in s['variants'].items()})
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=982, decision='D307', runs=[RID('d01'), RID('d02'), RID('v01')], summary=S, tools={nm: sha(os.path.join(here, nm)) for nm in TOOLS},
                   limits='SPARC only, compile only; diagnosis of the p05 and p02 texts at the unit path in their probe stages; 07 unchanged; '
                          'compiler-internal reasons are read from the dumps only (no cc1 source read); a dump shows the first snapshot where an order '
                          'differs, not the transformation itself'),
              open(outp, 'w'), indent=1)
    print(json.dumps(dict(d01_ok=S['d01']['ok'], d02_ok=S['d02']['ok'], control_ok=S['v01']['control_ok'], supported=S['v01']['supported'],
                          text_data_supported=S['v01']['text_data_supported']), indent=1))


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == 'cmd' and a[1] in BASES:
        cmd_cmd(a[1])
    elif len(a) == 2 and a[0] == 'equiv' and a[1] in BASES:
        cmd_equiv(a[1])
    elif len(a) == 3 and a[0] == 'dumps' and a[1] in BASES:
        cmd_dumps(a[1], a[2])
    elif len(a) == 2 and a[0] == 'vsrc' and a[1] in BATCH:
        cmd_vsrc(a[1])
    elif len(a) == 2 and a[0] == 'stage' and a[1] in BATCH:
        cmd_vstage(a[1])
    elif len(a) == 2 and a[0] == 'cmd' and a[1] in BATCH:
        cmd_vcmd(a[1])
    elif len(a) == 3 and a[0] == 'compare' and a[1] in BATCH:
        cmd_vcompare(a[1], a[2])
    elif len(a) == 3 and a[0] == 'dumps' and a[1] in BATCH:
        cmd_vdumps(a[1], a[2])
    elif len(a) == 5 and a[0] == 'record2' and a[1] in BATCH:
        cmd_record2(a[1], a[2], a[3], a[4], a[4].replace('-1.json', '-2.json'))
    elif len(a) == 6 and a[0] == 'record':
        cmd_record(a[1], a[2], a[3], a[4], a[5], a[5].replace('-1.json', '-2.json'))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
