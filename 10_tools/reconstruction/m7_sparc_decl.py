#!/usr/bin/env python3
"""m7_sparc_decl.py -- plan 1096 (D417): the SPARC link with declarations in copies of the kernel sources instead of the test objects of plan 1095.

  python3 10_tools/reconstruction/m7_sparc_decl.py stage A|B DIR      stage m3p1093-stage with the edited files, and the other objects in DIR/o
  python3 10_tools/reconstruction/m7_sparc_decl.py cmd A|B OUT.cmd    compile the edited files, pre-link the two groups, link, strip
  python3 10_tools/reconstruction/m7_sparc_decl.py compare RUN_A RUN_B OUT.json

A and B are two arrangements of the same declarations (table 1096.3).  Every edit is a declaration, an alignment directive or the absolute symbol; 07 is not changed here.
"""
import sys, os, re, json, shutil, hashlib, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import macho_obj
import m7_sparc_survey as S
import m7_sparc_link as K

STAGE, CMD, PRE = '08_build/runs/tools/m3p1093-stage', '08_build/runs/tools/m3p1093-cc.cmd', 'V1093__'
BSD, MD = 'src/bsd/dev/sparc/', 'src/machdep/sparc/'
SPUR = [p + str(i) for p, r in (('level', range(1, 16)), ('olvl', range(1, 16)), ('slvl', range(1, 8)), ('vlvl', range(1, 8)), ('xlvl', range(1, 16))) for i in r]


def after(line, new):
    return line, line + new


def spurious():
    out = '\n/* unreferenced here; counted in locore.s where that file names them */\nint\tfp_accrued_exceptions;\n'
    for p in ('level', 'olvl', 'slvl', 'vlvl', 'xlvl'):
        q = [n + '_spurious' for n in SPUR if n.startswith(p)]
        out += 'int\t' + ',\n\t'.join(', '.join(q[i:i + 4]) for i in range(0, len(q), 4)) + ';\n'
    return out


VMMETER = '''
#ifdef	sparc
/* counts of the cache flush routines of midasm.s; the names of the tag and the fields are provisional */
struct vacflush
{
	unsigned n_ctxflush;
	unsigned n_segflush;
	unsigned n_pageflush;
	unsigned n_flush;
	unsigned n_usrflush;
	unsigned n_rgnflush;
};
#ifdef KERNEL
struct	vacflush flush_cnt, flush_rate, flush_sum;
#endif
#endif
'''
SI = MD + 'sparc_init.c'
COMMON = {
    'src/bsd/sys/vmmeter.h': [after('struct\tvmmeter cnt, rate, sum;\n#endif\n', VMMETER)],
    SI: [('extern char\t\tboot_file[];\n', ''), ('extern u_int\t\t*utimersp;\n', ''), ('extern int\t\tvac_mode;\nextern char\t\t*etext;\nextern u_int\t\tmem_size;\nextern vm_offset_t\tvirtual_avail, virtual_end;\n', ''),
         after('int\t\ta_head[2];\nint\t\ta_tail[2];\n', 'char\t\tboot_file[NBOOTFILE + 1];\n'),
         after('char\t\t*end;\n', 'char\t\t*etext;\nstruct mem_region\tmem_region[64];\nu_int\t\tmem_size;\nint\t\tnum_regions;\n'),
         after('char\t\trootdevice[8];\n', 'u_int\t\t*utimersp;\n'), after('int\t\tvac_linesize;\n', 'int\t\tvac_mode;\n'), after('int\t\tvac_pglines;\n', 'vm_offset_t\tvirtual_avail, virtual_end;\n')],
    MD + 'srmmu_init.c': [('extern u_int\t\tecontig;\nextern u_int\t\t*contexts;\n', 'u_int\t\t\tecontig;\nu_int\t\t\t*contexts;\n')],
    MD + 'pmap.c': [after('pmap_t\t\t\tactive_pmap;\n', 'pmap_t\t\t\tkernel_pmap;\n')],
    MD + 'fpu.c': [after('extern int\tfpu_exists;\nextern struct fsi_regs\t*fptraprp;\n', spurious())],
    BSD + 'consconf.c': [('extern int\t\tkbddevopen, keyclick;\n', 'extern int\t\tkbddevopen;\nint\t\t\tkeyclick;\n')],
    BSD + 'esp.c': [after('int esp_nhardints, esp_nmultsvc;\n', 'int nscsi_devices;\nstruct sc_dev *sd_root;\n')],
}
DVMA = '\n\t.globl _DVMA\n_DVMA = 0xfff00000\t! absolute in the original: the DVMA window\n'
LTEXT, LDATA = '\t.text\n\t.align 2\n\t.globl _scb\n', '\t.data\n\t.align 3\n\t.globl _intstack\n'
CONSDEV = 'dev_t\tconsdev, fbdev, mousedev, rconsdev;\n'
FILL = 'static int\tunused_static[15];\t/* 60 bytes of __bss that nothing refers to; the original owner is not known */\n'
VARIANT = {
    'A': {MD + 'locore.s': [(LTEXT, LTEXT.replace('.align 2', '.align 12')), (LDATA, LDATA.replace('.align 3', '.align 4'))],
          MD + 'kdp_machdep.c': [after('#import <stdarg.h>\n', '\nstruct fsi_regs\t*fptraprp;\n')],
          MD + 'autoconf.c': [after('struct dev_info\t*top_devinfo;\n', 'struct dev_info\t*options_devinfo;\n')],
          BSD + 'conf.c': [after('#import <sys/conf.h>\n', '\n' + CONSDEV)],
          BSD + 'zs_async.c': [after('int\t\tzssoftpend;\n', 'int\t\tnzs;\n')],
          BSD + 'kmDevice.m': [after('extern int wserver_on;\n', 'id type5kbd_owner;\n')],
          BSD + 'BasicConsole.c': [after('extern void\tIOFree(void *, int);\n', FILL)]},
    'B': {MD + 'locore.s': [],
          MD + 'miniMonMachdep.c': [after('#import <kern/miniMonPrivate.h>\n', '\nstruct fsi_regs\t*fptraprp;\n')],
          BSD + 'conf.c': [after('#import <sys/conf.h>\n', '\nstruct dev_info\t*options_devinfo;\n')],
          'src/machdep/i386/cons.c': [('@LASTIMPORT', CONSDEV)],
          BSD + 'scsi_transport.c': [after('struct scsi_pkt;\n\n', 'int\tnzs;\n\n')],
          BSD + 'EventSrcPCKeyboard.m': [after('int wserver_on = 0;\t\t// Set while the keyboard has an owner\n', 'id type5kbd_owner;\n')],
          BSD + 'FBConsole.c': [after('extern int\tIOLog(const char *, ...);\n', FILL)]}}
OPT = {'A': K.BASE, 'B': K.BASE + K.TEXT_AL + K.DATA_AL}


def edits(v):
    q = {k: list(x) for k, x in COMMON.items()}
    for k, x in VARIANT[v].items():
        q.setdefault(k, []).extend(x)
    q[MD + 'locore.s'].append((LTEXT.replace('.align 2', '.align 12') if v == 'A' else LTEXT, None))
    return q


def apply(name, t, ed):
    for old, new in ed:
        if new is None:                      # the absolute symbol stands before the first .globl line
            new = old.replace('\t.globl _scb\n', DVMA[1:] + '\t.globl _scb\n')
        elif old == '@LASTIMPORT':
            i = [m.end() for m in re.finditer(r'^#import .*\n', t, re.M)][-1]
            t = t[:i] + '\n' + new + t[i:]
            continue
        assert t.count(old) == 1, (name, old, t.count(old))
        t = t.replace(old, new)
    return t


def lines():
    """{object key: compile command of m3p1093-cc}"""
    out = {}
    for l in S.rb(CMD).decode().split('\n'):
        if l.startswith('RUN ') and ' -o stage/' in l:
            out[S.base(l.split(' -o stage/')[1].split()[0])] = l[4:]
    return out


def changed(v):
    """keys of the objects compiled again: the edited sources, and cmu_syscalls (the only reader of vmmeter.h)"""
    q, out = set(edits(v)), []
    for k, l in lines().items():
        src = l.split(' -o stage/')[0].split()[-1]
        src = src[4:] if src.startswith('src/') else src.replace('@ABS/', 'src/')
        if src in q or k == 'L2_146__cmu_syscalls':
            out.append(k)
            q.discard(src)
    assert q == {'src/bsd/sys/vmmeter.h'}, q
    return sorted(out)


def cmd_stage(v, d):
    base = os.path.join(S.ROOT, STAGE)
    shutil.copytree(base, d)
    for f, ed in edits(v).items():
        p = os.path.join(d, f)
        t = open(p, encoding='latin-1', newline='').read()
        n = apply(f, t, ed)
        assert n != t, f
        os.chmod(p, 0o644)
        with open(p + '.new', 'x', encoding='latin-1', newline='') as g:
            g.write(n)
        os.replace(p + '.new', p)
    # the target hashes every input in one command line: the sources that are not compiled here are left out (PCKeymap.c stays: it is imported)
    L, ch = lines(), changed(v)
    src = lambda k: re.sub(r'^(src/|@ABS/)', lambda m: '' if m.group() == 'src/' else 'src/', L[k].split(' -o stage/')[0].split()[-1])
    keep = {src(k) for k in ch} | {BSD + 'PCKeymap.c'}      # EventSrcPCKeyboard.m imports it
    for q in sorted({src(k) for k in L} - keep):
        os.remove(os.path.join(d, q))
    os.makedirs(os.path.join(d, 'o'))
    names = {S.base(l.split()[1]): l.split()[1] for l in S.rb(S.RUN + '/run.cmd').decode().split('\n') if l.startswith('EXPECT ')}
    for k, n in names.items():
        if k not in ch:
            shutil.copyfile(os.path.join(S.ROOT, S.RUN, 'out', n), os.path.join(d, 'o', k + '.o'))
    print(v, 'edited files', len(edits(v)), 'objects to compile', len(ch), 'kept', len(names) - len(ch))


def commands(v):
    J, L, ch = K.survey(), lines(), changed(v)
    at = lambda k: ('stage/%s.o' if k in ch else 'src/o/%s.o') % k
    C = [L[k].replace(' -o stage/' + PRE, ' -o stage/') for k in ch]
    O, out, g = J['order']['link_order'], [], None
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
    return C + ['/bin/ld %s -o stage/k.sys %s' % (OPT[v], ' '.join(out)), '/bin/strip -x -o stage/k.kernel stage/k.sys']


def cmd_cmd(v, p):
    C = commands(v)
    with open(p, 'x') as f:
        f.write('# plan 1096, arrangement %s: declarations in copies of the sources; a link may fail, the state is in _log/status\nABSROOT sparc\n' % v)
        f.write(''.join('RUN %s\n' % c for c in C) + 'EXPECT _log/status\n')
    print('commands', len(C), 'longest', max(len(c) for c in C))


def content(b):
    """what must stay: bytes of each section, relocations by name, external symbols of each kind"""
    o = macho_obj.parse(b)
    sy, sec = o['symbols'], {s['index']: S.key(s) for s in o['sections']}
    out = collections.OrderedDict()
    for s in o['sections']:
        if not s['size']:
            continue
        body = '' if s['flags'] & 0xff == 1 else hashlib.sha256(b[s['offset']:s['offset'] + s['size']]).hexdigest()
        rel = [(r['address'], r['type'], bool(r['extern']), sy[r['symbolnum']]['name'] if r['extern'] else sec.get(r['symbolnum'], '-')) if not r.get('scattered') else (r['address'], r['type'], 'scattered', r['value']) for r in s['relocs']]
        out[S.key(s)] = dict(size=s['size'], align=s['align'], bytes=body, relocs=hashlib.sha256(repr(rel).encode()).hexdigest(), nreloc=len(rel))
    return out


def ext(b):
    return {y['name']: (y['kind'], y['value'] if y['kind'] != 'SECT' else 0) for y in S.Obj('x', b).ext}


def cmd_compare(ra, rb, out):
    w = S.rb(S.ORIG)
    R = collections.OrderedDict(plan=1096, decision='D417', limits='declarations in copies of the sources; places marked undetermined in table 1096.3 are not proved by equality', arrangements={})
    names = {S.base(l.split()[1]): l.split()[1] for l in S.rb(S.RUN + '/run.cmd').decode().split('\n') if l.startswith('EXPECT ')}
    for v, run in (('A', ra), ('B', rb)):
        d = '08_build/runs/%s/' % run
        cm = [l[4:] for l in S.rb(d + 'run.cmd').decode().split('\n') if l.startswith('RUN ')]
        st = [int(l.split()[1]) for l in S.rb(d + 'out/_log/status').decode().split('\n') if l]
        e = collections.OrderedDict(run=run, options=OPT[v], commands=len(cm), status_nonzero=sum(x != 0 for x in st))
        objs = collections.OrderedDict()
        for k in changed(v):
            old, new = S.rb(S.RUN + '/out/' + names[k]), S.rb(d + 'out/%s.o' % k)
            a, b, xa, xb = content(old), content(new), ext(old), ext(new)
            objs[k] = dict(sections_differ={g: [a.get(g), b.get(g)] for g in sorted(set(a) | set(b)) if a.get(g) != b.get(g)},
                           names={n: [xa.get(n), xb.get(n)] for n in sorted(set(xa) | set(xb)) if xa.get(n) != xb.get(n)})
        e['objects'] = objs
        e['kernel'] = K.compare_file(S.rb(d + 'out/k.kernel'), w)
        R['arrangements'][v] = e
        print(v, 'nonzero', e['status_nonzero'], 'file', e['kernel']['file'], 'common', e['kernel']['common_at_original_address'], 'head', e['kernel']['head_differs'])
        for k, x in objs.items():
            print('  ', k, 'sections', {g: [q and (q['size'], q['align'], q['nreloc']) for q in p] for g, p in x['sections_differ'].items()}, 'names', len(x['names']), [n for n, p in x['names'].items() if p[1] and p[1][0] != 'COMMON'][:5])
        R.setdefault('inputs', {}).update({q: S.sha(q) for q in (d + 'run.cmd', d + 'input.expected', d + 'output.manifest')})
    R['inputs'].update({q: S.sha(q) for q in (S.ORIG, K.SURVEY, CMD, STAGE + '.manifest.json')})
    R['tools'] = {f: S.sha('10_tools/reconstruction/' + f) for f in ('m7_sparc_decl.py', 'm7_sparc_link.py', 'm7_sparc_survey.py', 'macho_obj.py', 'kr_run.py')}
    with open(out, 'x') as f:
        json.dump(R, f, indent=1)
        f.write('\n')


if __name__ == '__main__':
    A = sys.argv[1:]
    F = dict(stage=(cmd_stage, 2), cmd=(cmd_cmd, 2), compare=(cmd_compare, 3))
    if not A or A[0] not in F or len(A) != F[A[0]][1] + 1:
        sys.exit(__doc__)
    F[A[0]][0](*A[1:])
