#!/usr/bin/env python3
"""m3_sparc_machdep.py -- plan 810 (M3-SPARC-2): SPARC machdep test headers in a test stage only, then the 154
common C objects that failed in plan 809 compiled again and compared with the SPARC original.  Measurement only;
07_kernel and the plan 809 stage are not changed.

  python3 10_tools/reconstruction/m3_sparc_machdep.py stage N
  python3 10_tools/reconstruction/m3_sparc_machdep.py cmd N OUT.cmd
  python3 10_tools/reconstruction/m3_sparc_machdep.py diag RUN_ID N OUT.json
  python3 10_tools/reconstruction/m3_sparc_machdep.py cmd2 DIAG.json OUT.cmd
  python3 10_tools/reconstruction/m3_sparc_machdep.py compare RUN_ID DIAG.json N WORKDIR OUT.json

stage    08_build/runs/tools/m3p809-stage copied to m3p810-stage-N; the seven machdep/machine dispatchers get an
         `#elif defined (__sparc__)` branch after the i386 one; test headers of iteration N added (bodies below,
         authored from the original bytes; machdep/sparc/xpr.h is the 07 i386 file copied byte for byte).
cmd      the plan 809 compile command of each of the 154 failed targets, output renamed W810__ (asserted equal).
diag     reads an unpublished run (every consumed log and object hash-checked against output.manifest); all error
         lines kept; for compiled objects, undefined and defined external names not in the original.
cmd2     the compiled targets again, each followed by its -M command.
compare  strict L1, masked external spans, symbols, call-name sequences, the evidence sites of plan 810.1, and
         the check that the 73 objects of plan 809 do not depend on any changed file.
"""
import sys, os, re, json, csv, shutil, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj
import l1_sparc as L
import m0_sparc_opt as P
import sparc_reloc as R
import m3_sparc_wide as W

BASE = W.STAGE                                   # 08_build/runs/tools/m3p809-stage
STAGE_FMT = '08_build/runs/tools/m3p810-stage-%d'
DIAG809 = '08_build/artifacts/m3p809/diag-cc1.json'
RUN809 = 'm3p809-cc1'
PUB809 = 'm3p809-cc2'
PFX = 'W810__'
XPR_SRC = '07_kernel/src/machdep/i386/xpr.h'
XPR_SHA = 'e408c6d48530eb030319a01c6ffda1fb06ea3b4c469d5fc512b0be2a6844a93e'
DISPATCH = ('machspl', 'pmap', 'ast', 'thread', 'xpr', 'time_stamp', 'mach_param')
sha = P.sha

NOTE = ('/*\n * %s -- plan 810 test header (test stage only; project-authored from the SPARC original bytes,\n'
        ' * D024 practice).  Not in 07_kernel.\n%s */\n')

H1 = {
    'src/machdep/sparc/machspl.h': NOTE % ('machdep/sparc/machspl.h', ' * spl_t: the SPARC spl routines are functions returning int (SDK kernserv/sparc/spl.h).\n') +
    '#ifndef\t_MACHINE_MACHSPL_H_\n#define\t_MACHINE_MACHSPL_H_ 1\n\ntypedef int\tspl_t;\n\n#endif\t/* _MACHINE_MACHSPL_H_ */\n',
    'src/machdep/sparc/mach_param.h': NOTE % ('machdep/sparc/mach_param.h', ' * HZ: _hz = 100 and _tick = 10000 in the original __data (0xf010fbe0, 0xf010fbe4).\n') +
    '#define\tHZ\t(100)\n',
    'src/machdep/sparc/time_stamp.h': NOTE % ('machdep/sparc/time_stamp.h', ' * TS_FORMAT: candidate following i386; the comparison cannot tell the value (plan 810.1).\n') +
    '#ifndef _MACHDEP_SPARC_TIME_STAMP_\n#define _MACHDEP_SPARC_TIME_STAMP_\n\n#define TS_FORMAT TS_FORMAT_NeXT\n\n#endif\t/* _MACHDEP_SPARC_TIME_STAMP_ */\n',
    'src/machdep/sparc/ast.h': NOTE % ('machdep/sparc/ast.h', ' * MACHINE_AST_PER_THREAD and MACHINE_AST left undefined: ast_context masks with 0xfffffffc\n'
                                     ' * (0xf00669e0, 0xf00714c4, 0xf00716bc), so AST_PER_THREAD is 0x3.\n') +
    '#ifndef\t_MACHDEP_SPARC_AST_H_\n#define\t_MACHDEP_SPARC_AST_H_\n\n#endif\t/* _MACHDEP_SPARC_AST_H_ */\n',
    'src/machdep/sparc/pmap.h': NOTE % ('machdep/sparc/pmap.h', ' * stats at +0x20: _task_info loads [map+0x24] then [pmap+0x20] (0xf0073c08-0xf0073c0c); the first\n'
                                      ' * 0x20 bytes are a size-only placeholder, not the original fields.  PMAP_ACTIVATE: _setup_main\n'
                                      ' * calls _pmap_activate(kernel_pmap, first_thread, 0) (0xf006a618); _pmap_deactivate exists.\n') +
    '#ifndef\t_MACHDEP_SPARC_PMAP_H_\n#define\t_MACHDEP_SPARC_PMAP_H_\n\n'
    '#import <mach/vm_param.h>\n#import <mach/vm_prot.h>\n#import <mach/vm_statistics.h>\n\n#import <kern/lock.h>\n\n'
    'typedef struct pmap {\n    char\t\t\tpmap_p810_pad[0x20];\t/* plan 810: size only */\n'
    '    struct pmap_statistics\n    \t\t\tstats;\n} *pmap_t;\n\n#define PMAP_NULL\t((pmap_t) 0)\n\n'
    '#define PMAP_ACTIVATE(pmap, thread, cpu)\tpmap_activate((pmap), (thread), (cpu))\n'
    '#define PMAP_DEACTIVATE(pmap, thread, cpu)\tpmap_deactivate((pmap), (thread), (cpu))\n\n'
    '#define pmap_resident_count(pmap)\t((pmap)->stats.resident_count)\n\n#endif\t/* _MACHDEP_SPARC_PMAP_H_ */\n',
    'src/machdep/sparc/thread.h': NOTE % ('machdep/sparc/thread.h', ' * user registers at pcb+0x234: _init_task stores [thread+0x28]+0x234 (0xf0009684-0xf000969c); _sigreturn\n'
                                        ' * writes pcb+0x234..+0x278 at the architecture/sparc/reg.h indexes.  The first 0x234 bytes and the\n'
                                        ' * array length are placeholders.  pcb_common_init/terminate empty: no such calls in _task_create /\n'
                                        ' * _task_deallocate (same names as Darwin 0.1 machdep/ppc/thread.h:97-98, "Currently null for sparc").\n'
                                        ' * pcb_synch is a function in the original (0xf009be0c), so no macro.\n') +
    '#ifndef\t_MACHDEP_SPARC_THREAD_H_\n#define\t_MACHDEP_SPARC_THREAD_H_\n\n'
    'typedef struct pcb {\n    char\t\tpcb_p810_pad[0x234];\t\t/* plan 810: size only */\n'
    '    int\t\t\tpcb_p810_user_regs[19];\t/* plan 810: PSR..O7 */\n} *pcb_t;\n\n'
    '#define USER_REGS(thread)\t(&(thread)->pcb->pcb_p810_user_regs[0])\n\n'
    '#define pcb_common_init(task)\n#define pcb_common_terminate(task)\n\n#endif\t/* _MACHDEP_SPARC_THREAD_H_ */\n',
    'src/bsd/sparc/spl.h': NOTE % ('bsd/sparc/spl.h', ' * The SDK ships bsd/machine/spl.h (ARCH_INCLUDE) but not bsd/sparc/spl.h; same form as bsd/i386/spl.h.\n') +
    '#ifndef\t_BSD_SPARC_SPL_H_\n#define\t_BSD_SPARC_SPL_H_\n\n#import <kernserv/sparc/spl.h>\n\n#endif\t/* _BSD_SPARC_SPL_H_ */\n',
    'src/bsd/sparc/reg.h': NOTE % ('bsd/sparc/reg.h', ' * u.u_ar0 = pcb+0x234; _sigreturn stores at +0x238/+0x23c/+0x244/+0x260/+0x278 = indexes 1/2/4/11/17,\n'
                                 ' * the PC/nPC/G1/O0/O6(SP) values of the SDK architecture/sparc/reg.h.\n') +
    '#ifdef\tKERNEL_PRIVATE\n#ifndef\t_BSD_SPARC_REG_H_\n#define\t_BSD_SPARC_REG_H_\n\n#import <architecture/sparc/reg.h>\n\n'
    '#endif\t/* _BSD_SPARC_REG_H_ */\n#endif\t/* KERNEL_PRIVATE */\n',
}
HEADERS = {1: H1}                                 # later iterations: dict(H1, **changes), each change with its evidence


# ---- pure parts (tested by test_m3_sparc_machdep.py) ----
def add_branch(text, name):
    """insert the __sparc__ branch after the i386 include of a machdep/machine dispatcher."""
    inc = '#include "machdep/i386/%s.h"\n' % name
    assert text.count(inc) == 1 and text.count('#elif defined (__i386__)\n') == 1, name
    i = text.index(inc) + len(inc)
    assert text[i:].startswith('#else\n#error architecture not supported\n'), name
    return text[:i] + '#elif defined (__sparc__)\t/* plan 810 test stage */\n#include "machdep/sparc/%s.h"\n' % name + text[i:]


def sext(v, bits):
    return v - (1 << bits) if v & (1 << (bits - 1)) else v


def fields(w):
    return dict(op=w >> 30, op3=(w >> 19) & 0x3f, i=(w >> 13) & 1, simm=sext(w & 0x1fff, 13),
                rd=(w >> 25) & 0x1f, rs1=(w >> 14) & 0x1f)


def is_ld_imm(w, off):
    f = fields(w)
    return f['op'] == 3 and f['op3'] == 0 and f['i'] == 1 and f['simm'] == off


def is_alu_imm(w, op3, imm):
    f = fields(w)
    return f['op'] == 2 and f['op3'] == op3 and f['i'] == 1 and f['simm'] == imm


def chain_count(words, off1, test2, reach):
    """number of `ld [rA+off1],rB` followed within `reach` words by an instruction test2(w, rB)."""
    n = 0
    for k, w in enumerate(words):
        if is_ld_imm(w, off1):
            rb = fields(w)['rd']
            if any(test2(x, rb) for x in words[k + 1:k + 1 + reach]):
                n += 1
    return n


def site_values(words, calls):
    """the plan 810.1 evidence quantities of one function (words: list of ints; calls: [(index, names)])."""
    seq = [n for _, n in calls]
    v = dict(
        map_pmap_resident=chain_count(words, 0x24, lambda x, rb: is_ld_imm(x, 0x20) and fields(x)['rs1'] == rb, 3),
        pcb_user_regs=chain_count(words, 0x28, lambda x, rb: is_alu_imm(x, 0, 0x234) and fields(x)['rs1'] == rb, 4),
        and_minus4=sum(1 for w in words if is_alu_imm(w, 1, -4)),
        pcb_common_calls=sum(1 for n in seq if any('pcb_common' in x for x in n)),
        event_get_calls=sum(1 for n in seq if '_event_get' in n))
    act = []
    for k in range(1, len(calls) - 1):
        if ('_pmap_activate' in calls[k][1] and '_splvm' in calls[k - 1][1] and '_splx' in calls[k + 1][1]):
            j = calls[k][0] + 1
            act.append('%08x' % words[j] if j < len(words) else None)
    v['splvm_pmap_activate_splx'] = act
    return v


def same_calls(a, b):
    """call-name sequences: a is the object's [names], b the original's [names]; equal when every position shares a name."""
    return len(a) == len(b) and all(set(x) & set(y) for x, y in zip(a, b))


# ---- file parts ----
def failed809():
    D = json.load(open(DIAG809))
    out = [r['output'] for r in D['rows'] if r['rc'] and not r['output'].startswith('stage/' + W.PFX_WS)]
    assert len(out) == 154
    return out


def cmd_stage(n):
    H = HEADERS[n]
    st = STAGE_FMT % n
    bm = json.load(open(BASE + '.manifest.json'))
    for e in bm['files']:
        assert sha(os.path.join(BASE, e[0])) == e[2], e[0]
    assert sha(XPR_SRC) == XPR_SHA
    assert not os.path.exists(st), st
    shutil.copytree(BASE, st, symlinks=True)
    files = {e[0]: list(e[:3]) for e in bm['files']}
    changed, added = [], []
    for name in DISPATCH:
        rel = 'src/machdep/machine/%s.h' % name
        p = os.path.join(st, rel)
        old = open(p).read()
        new = add_branch(old, name)
        open(p, 'w').write(new)
        files[rel] = [rel, 'plan 810: %s + __sparc__ branch (m3_sparc_machdep.add_branch)' % files[rel][1], sha(p)]
        changed.append([rel, sha(os.path.join(BASE, rel)), sha(p)])
    body = dict(H)
    for rel, text in sorted(body.items()):
        p = os.path.join(st, rel)
        assert not os.path.exists(p), rel
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w').write(text)
        files[rel] = [rel, 'plan 810 iteration %d test header (m3_sparc_machdep.py)' % n, sha(p)]
        added.append([rel, sha(p)])
    rel = 'src/machdep/sparc/xpr.h'
    p = os.path.join(st, rel)
    assert not os.path.exists(p)
    shutil.copyfile(XPR_SRC, p)
    assert sha(p) == XPR_SHA
    files[rel] = [rel, '%s copied byte for byte (Darwin 0.1 verbatim, notices kept; 07_kernel/PROVENANCE.tsv)' % XPR_SRC, XPR_SHA]
    added.append([rel, XPR_SHA])
    man = dict(plan=810, iteration=n, base=BASE, base_manifest_sha256=sha(BASE + '.manifest.json'),
               changed=changed, added=added, files=[files[k] for k in sorted(files)])
    on_disk = sorted(os.path.relpath(os.path.join(r, f), st) for r, _, fs in os.walk(st) for f in fs)
    assert on_disk == sorted(files), 'stage content differs from manifest'
    for e in man['files']:
        assert sha(os.path.join(st, e[0])) == e[2], e[0]
    json.dump(man, open(st + '.manifest.json', 'w'), indent=1)
    print('stage', st, 'files', len(files), 'changed', len(changed), 'added', len(added))


def cmd_cmd(n, out):
    T, _ = W.targets()
    by_base = {t['base']: t for t in T}
    old = {l.split()[-1]: l for l in open(os.path.join('08_build/runs', RUN809, 'run.cmd')).read().splitlines() if l.startswith('RUN ')}
    Ls, E = [], []
    for o in failed809():
        base = o[len('stage/' + W.PFX):-2]
        t = by_base[base]
        line = W.sparc_line(t['line'], t['driverkit'], 'stage/%s%s.o' % (PFX, base))
        assert line == old[o][:old[o].rindex(' stage/')] + ' stage/%s%s.o' % (PFX, base), base
        Ls.append(line)
        E.append('EXPECT %s%s.o' % (PFX, base))
    head = '# plan 810 iteration %d: the 154 failed plan 809 targets on %s (m3_sparc_machdep.py cmd)' % (n, STAGE_FMT % n)
    open(out, 'w').write('\n'.join([head] + Ls + E) + '\n')
    print('commands', len(Ls))


def original_names():
    return {r['name'] for r in csv.DictReader(open(P.SYMS), delimiter='\t') if r['defined_external'] == '1'}


def obj_symbols(p):
    ob = macho_obj.parse(open(p, 'rb').read())
    tidx = {s['index'] for s in ob['sections'] if s['segname'] == '__TEXT'}
    ext_def = sorted({y['name'] for y in ob['symbols'] if y['kind'] == 'SECT' and not y['stab'] and y['ext']})
    und = sorted({y['name'] for y in ob['symbols'] if y['kind'] == 'UNDF' and not y['stab']})
    return ob, ext_def, und


def cmd_diag(rid, n, outj):
    rdir = os.path.join('08_build/runs', rid)
    assert not os.path.exists(os.path.join(rdir, 'out')), 'run was published'
    for f in ('DONE', 'output.manifest', 'input.expected', 'input.actual', 'tools.expected', 'tools.actual'):
        assert os.path.exists(os.path.join(rdir, f)), f
    assert not os.path.exists(os.path.join(rdir, 'FAILED')), 'infrastructure failure: FAILED'
    assert open(os.path.join(rdir, 'input.actual')).read() == open(os.path.join(rdir, 'input.expected')).read(), 'inputs differ'
    assert open(os.path.join(rdir, 'tools.actual')).read() == open(os.path.join(rdir, 'tools.expected')).read(), 'tools differ'
    pj = json.load(open(os.path.join(rdir, 'prepare.json')))
    assert os.path.normpath(pj['src']) == STAGE_FMT % n, pj['src']
    man = W.read_manifest(rdir)
    runs = [l for l in open(os.path.join(rdir, 'run.cmd')).read().splitlines() if l.startswith('RUN ')]
    status = [l.split() for l in W.checked_log(rdir, man, 'status').splitlines()]
    assert len(status) == len(runs) and [int(x) for x, _ in status] == list(range(len(runs)))
    spc = original_names()
    rows = []
    for (k, rc), l in zip(status, runs):
        out = l.split()[-1]
        err = W.checked_log(rdir, man, '%s.err' % k)
        errs = [(W.classify_error(e), e) for e in err.splitlines()]
        errs = [(c, e) for c, e in errs if c]
        r = dict(cmd=int(k), output=out, rc=int(rc), first_error=errs[0][1] if errs else None,
                 first_kind=errs[0][0] if errs else None, kinds=dict(collections.Counter(c for c, _ in errs)),
                 error_lines=[e for _, e in errs], warnings=sum(1 for e in err.splitlines() if 'warning' in e))
        if int(rc) and not errs:
            r['first_kind'] = 'failed without a classified error line'
        if int(rc) == 0:
            assert out in man, 'object not in output.manifest: ' + out
            p = os.path.join(rdir, out)
            assert W.kr_line_hash(p) == man[out], 'object differs from output.manifest: ' + out
            _, ext_def, und = obj_symbols(p)
            r['undefined_not_in_original'] = [x for x in und if x not in spc]
            r['defined_not_in_original'] = [x for x in ext_def if x not in spc]
        rows.append(r)
    fail = [r for r in rows if r['rc']]
    hdr = collections.Counter()
    for r in fail:
        for h in {m.group(1) for e in r['error_lines'] for m in [re.match(r'^(\S+?):\d+:', e)] if m}:
            hdr[h] += 1
    S = dict(commands=len(rows), failed=len(fail), compiled=len(rows) - len(fail),
             first_kind=dict(collections.Counter(r['first_kind'] for r in fail)),
             error_files=dict(hdr.most_common()),
             compiled_with_undefined_not_in_original=sum(1 for r in rows if r.get('undefined_not_in_original')),
             compiled_with_defined_not_in_original=sum(1 for r in rows if r.get('defined_not_in_original')))
    json.dump(dict(plan=810, iteration=n, run=rid, note='diagnostic read of an unpublished run; every log and object hash-checked against its output.manifest',
                   stage_manifest_sha256=sha(STAGE_FMT % n + '.manifest.json'), manifest_sha256=sha(os.path.join(rdir, 'output.manifest')),
                   summary=S, rows=rows), open(outj, 'w'), indent=1)
    print(json.dumps(S, indent=1))


def cmd2(dj, out):
    D = json.load(open(dj))
    ok = {r['output'] for r in D['rows'] if r['rc'] == 0}
    lines = [l for l in open(os.path.join('08_build/runs', D['run'], 'run.cmd')).read().splitlines() if l.startswith('RUN ')]
    L2, E = [], []
    for l in lines:
        o = l.split()[-1]
        if o in ok:
            L2 += [l, W.dep_line(l)]
            E.append('EXPECT ' + o[len('stage/'):])
    head = '# plan 810 final run: compiled targets of %s (%d) with -M, stage %s (m3_sparc_machdep.py cmd2)' % (D['run'], len(E), STAGE_FMT % D['iteration'])
    open(out, 'w').write('\n'.join([head] + L2 + E) + '\n')
    print('compile', len(E), 'commands', len(L2))


class Orig:
    def __init__(self, img):
        self.img = img
        self.names = collections.defaultdict(set)
        for y in img.img.o['symbols']:
            if y['kind'] == 'SECT' and not y['stab']:
                self.names[y['value']].add(y['name'])

    def words(self, a, n):
        b = self.img.img.read(a, n)
        return [int.from_bytes(b[k:k + 4], 'big') for k in range(0, len(b) - 3, 4)]

    def calls(self, a, words):
        out = []
        for k, w in enumerate(words):
            if w >> 30 == 1:
                t = (a + 4 * k + 4 * sext(w & 0x3fffffff, 30)) & 0xffffffff
                # '@+N': target relative to the function start (stripped static names in the original)
                out.append((k, sorted(self.names.get(t, set()) | {'@%+d' % (t - a)})))
        return out


def obj_calls(ob, s, lo, hi, data):
    """calls in [lo, hi) of section s: names from the relocation (external symbol, or a symbol at the target)."""
    at = {}
    for _, r, _ in R.entries(s['relocs']):
        if not r.get('scattered') and R.type_name(r) == 'WDISP30':
            at[r['address']] = r
    names = collections.defaultdict(set)
    for y in ob['symbols']:
        if y['kind'] == 'SECT' and not y['stab']:
            names[y['value']].add(y['name'])
    words = [int.from_bytes(data[s['offset'] + k:s['offset'] + k + 4], 'big') for k in range(lo, hi, 4)]
    out = []
    for j, w in enumerate(words):
        off = lo + 4 * j
        if w >> 30 != 1:
            continue
        r = at.get(off)
        if r is not None and r['extern']:
            out.append((j, [ob['symbols'][r['symbolnum']]['name']]))
        else:
            t = (s['addr'] + off + 4 * sext(w & 0x3fffffff, 30)) & 0xffffffff
            out.append((j, sorted(names.get(t, set()) | {'@%+d' % (t - s['addr'] - lo)})))
    return words, out


def obj_functions(ob, s):
    """[(names, lo, hi)] of section s split at its symbols (the same split as l1_sparc.compare)."""
    syms = collections.defaultdict(list)
    for y in ob['symbols']:
        if y['kind'] == 'SECT' and y['sect'] == s['index'] and not y['stab']:
            syms[y['value'] - s['addr']].append(y['name'])
    starts = sorted(syms)
    return [(syms[st], st, starts[k + 1] if k + 1 < len(starts) else s['size']) for k, st in enumerate(starts)]


SITES = {'_task_info': 'map_pmap_resident', '_init_task': 'pcb_user_regs', '_thread_handoff': 'and_minus4',
         '_thread_invoke': 'and_minus4', '_setup_main': 'splvm_pmap_activate_splx', '_task_create': 'pcb_common_calls',
         '_task_deallocate': 'pcb_common_calls', '_kern_serv_log': 'event_get_calls'}


def delta_paths(n):
    m = json.load(open(STAGE_FMT % n + '.manifest.json'))
    return sorted({e[0] for e in m['changed']} | {e[0] for e in m['added']})


def deps_of(rdir, lines, i, src):
    mi = i + 1
    assert '-M' in lines[mi].split()
    txt = open(os.path.join(rdir, '_log', '%02d.out' % mi)).read().replace('\\\n', ' ')
    deps = txt.split(':', 1)[1].split()
    assert deps[0] == src
    return [d[len('src/'):] for d in deps]


def check_73(n):
    """the plan 809 compiled objects do not read any file the plan 810 stage changed or added."""
    rdir = os.path.join('08_build/runs', PUB809, 'out')
    lines = [l for l in open(os.path.join('08_build/runs', PUB809, 'run.cmd')).read().splitlines() if l.startswith('RUN ')]
    delta = set(delta_paths(n))
    k, hits = 0, []
    for i, l in enumerate(lines):
        w = l.split()
        if '-M' in w:
            continue
        rel = deps_of(rdir, lines, i, w[w.index('-c') + 1])
        k += 1
        hits += [(w[-1], r) for r in rel if r in delta]
    assert k == 73, k
    return dict(objects=k, changed_or_added_files=len(delta), hits=hits)


def cmd_compare(rid, dj, n, workdir, outj):
    rdir = os.path.join('08_build/runs', rid, 'out')
    assert os.path.isdir(rdir), 'run not published'
    st = STAGE_FMT % n
    pj = json.load(open(os.path.join('08_build/runs', rid, 'prepare.json')))
    assert os.path.normpath(pj['src']) == st, pj['src']
    D = json.load(open(dj))
    assert D['iteration'] == n
    T, _ = W.targets()
    by_base = {t['base']: t for t in T}
    lines = [l for l in open(os.path.join('08_build/runs', rid, 'run.cmd')).read().splitlines() if l.startswith('RUN ')]
    img = P.Img()
    org = Orig(img)
    spc = original_names()
    stage = {e[0]: e[2] for e in json.load(open(st + '.manifest.json'))['files']}
    delta = set(delta_paths(n))
    os.makedirs(workdir, exist_ok=True)
    rows, sites, callseq = [], [], collections.Counter()
    for i, l in enumerate(lines):
        w = l.split()
        if '-M' in w:
            continue
        out = w[-1][len('stage/'):]
        base = out[len(PFX):-2]
        t = by_base[base]
        p = os.path.join(rdir, out)
        rel = deps_of(rdir, lines, i, t['src'])
        assert all(r in stage for r in rel), [r for r in rel if r not in stage][:3]
        pl = L.placements_from_image(img.img, p)
        d = L.compare(img.img, p, pl, None, set(pl))
        json.dump(d, open(os.path.join(workdir, 'l1-%s.json' % out[:-2]), 'w'), indent=1)
        data = open(p, 'rb').read()
        ob = macho_obj.parse(data)
        ts = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')]
        tidx = {s['index'] for s in ts}
        ext = [y['name'] for y in ob['symbols'] if y['kind'] == 'SECT' and not y['stab'] and y['ext'] and y['sect'] in tidx]
        _, ext_def, und = obj_symbols(p)
        spans = P.compare_object(img, p, ext)[2] if ts else []
        funcs = collections.Counter(f['verdict'] for f in d['functions'] if f['section'] == P.TEXT)
        cs = []
        if ts:
            s = ts[0]
            l1v = {tuple(f['object_range']): f['verdict'] for f in d['functions'] if f['section'] == P.TEXT}
            for nms, lo, hi in obj_functions(ob, s):
                nm = [x for x in nms if img.img.symbol(x) is not None]
                if not nm:
                    continue
                f = dict(verdict=l1v.get((lo, hi), 'L1 unplaced'))
                words, oc = obj_calls(ob, s, lo, hi, data)
                a = img.img.symbol(nm[0])
                ow = org.words(a, img.extent(a))
                rc = org.calls(a, ow)
                # stripped static names: the original extent can run into the following statics, so the call
                # sequence is compared within the object function's length
                win = [c for c in rc if c[0] < (hi - lo) // 4]
                eq = same_calls([x for _, x in oc], [x for _, x in win])
                callseq['equal' if eq else 'differs'] += 1
                cs.append(dict(name=nm[0], verdict=f['verdict'], calls_equal=eq,
                               calls=None if eq else dict(object=[x for _, x in oc], original_window=[x for _, x in win])))
                if nm[0] in SITES:
                    k = SITES[nm[0]]
                    vo, vr = site_values(words, oc)[k], site_values(ow, rc)[k]
                    sites.append(dict(function=nm[0], object=out, quantity=k, object_value=vo, original_value=vr,
                                      equal=vo == vr, function_verdict=f['verdict']))
        rows.append(dict(source=t['source'], base=base, output=out, obj_sha256=sha(p), verdict=d['object_verdict'],
                         reasons=d['object_reasons'][:6], functions=dict(funcs),
                         spans_equal=sum(1 for x in spans if x.get('equal')), spans=len(spans),
                         undefined_not_in_original=[x for x in und if x not in spc],
                         defined_not_in_original=[x for x in ext_def if x not in spc],
                         plan810_files=sorted(r for r in rel if r in delta), deps=len(rel), function_calls=cs))
    dirs = collections.defaultdict(collections.Counter)
    for r in rows:
        k = os.path.dirname(r['source'][len('07_kernel/src/'):])
        dirs[k]['compiled'] += 1
        dirs[k]['OBJECT_MATCH'] += r['verdict'] == 'OBJECT_MATCH'
    fail = [r for r in D['rows'] if r['rc']]
    S = dict(targets=154, compiled=len(rows), failed=len(fail),
             failed_first=[dict(output=r['output'], first_error=r['first_error']) for r in fail],
             object_match=sum(1 for r in rows if r['verdict'] == 'OBJECT_MATCH'),
             functions=dict(sum((collections.Counter(r['functions']) for r in rows), collections.Counter())),
             spans_equal=sum(r['spans_equal'] for r in rows), spans=sum(r['spans'] for r in rows),
             call_sequences=dict(callseq),
             undefined_not_in_original={r['output']: r['undefined_not_in_original'] for r in rows if r['undefined_not_in_original']},
             defined_not_in_original={r['output']: r['defined_not_in_original'] for r in rows if r['defined_not_in_original']},
             evidence_sites=sites, plan809_objects=check_73(n),
             by_directory={k: dict(v) for k, v in sorted(dirs.items())})
    assert not S['plan809_objects']['hits'], 'a plan 809 object reads a plan 810 file'
    here = os.path.dirname(os.path.abspath(__file__))
    tools = {os.path.relpath(os.path.join(here, x)): sha(os.path.join(here, x))
             for x in ('m3_sparc_machdep.py', 'm3_sparc_wide.py', 'm0_sparc_opt.py', 'l1_sparc.py', 'sparc_reloc.py', 'macho_obj.py')}
    json.dump(dict(plan=810, iteration=n, run=rid, diag=D['run'], diag_summary=D['summary'], summary=S, rows=rows,
                   stage=st, stage_manifest_sha256=sha(st + '.manifest.json'), headers={k: sha(os.path.join(st, k)) for k in sorted(delta)},
                   tools=tools, image=dict(path=P.IMG, sha256=P.IMG_SHA)), open(outj, 'w'), indent=1)
    print(json.dumps({k: v for k, v in S.items() if k not in ('failed_first', 'evidence_sites')}, indent=1))
    for x in sites:
        print('site', x['function'], x['quantity'], x['object_value'], x['original_value'], 'equal' if x['equal'] else 'DIFFERS', x['function_verdict'])


def main():
    a = sys.argv[1:]
    if a and a[0] == 'stage':
        cmd_stage(int(a[1]))
    elif a and a[0] == 'cmd':
        cmd_cmd(int(a[1]), a[2])
    elif a and a[0] == 'diag':
        cmd_diag(a[1], int(a[2]), a[3])
    elif a and a[0] == 'cmd2':
        cmd2(a[1], a[2])
    elif a and a[0] == 'compare':
        cmd_compare(a[1], a[2], int(a[3]), a[4], a[5])
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main()
