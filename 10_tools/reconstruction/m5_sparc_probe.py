#!/usr/bin/env python3
"""m5_sparc_probe.py -- plan 821 (M5-SPARC-4): source-variant probes for the G0/G1 functions of plan 820, compiled for
SPARC, m68k and x86 in test-stage copies (07 unchanged) and compared with the original kernels.

  python3 10_tools/reconstruction/m5_sparc_probe.py stage            (08_build/runs/tools/m5p821-{sparc,m68k,x86}/vNN/src/...)
  python3 10_tools/reconstruction/m5_sparc_probe.py cmd              (08_build/runs/tools/m5p821-{arch}-vNN.cmd, one run per variant)
  python3 10_tools/reconstruction/m5_sparc_probe.py compare RECORD.json  (runs m5p821-{arch}-vNN)

Plan 821.8: one run per variant and architecture (SRC = 08_build/runs/tools/m5p821-{arch}/vNN/src); the base compile line
with only -o changed.  The first layout (all variants in one run with RUNIN, run m5p821-sparc-1) made a 563,016-character
input-hash line that the target shell refused ("no space").

Every edit is "file, line number, the exact current line, new line" (or a block / insertion) and is checked in every
stage copy; each copy may differ from its base stage only in the files of its variant.
"""
import sys, os, re, json, shutil, hashlib, collections, itertools

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj

TOOLS = '08_build/runs/tools'
BASE = {'sparc': '08_build/runs/tools/m3p815-stage', 'm68k': '08_build/runs/tools/m4p786-base-stage', 'x86': '08_build/runs/s6ln-g1a/src'}
CMDS = {'sparc': '08_build/runs/tools/m3p815-cc.cmd', 'm68k': '08_build/artifacts/m7p787/m7p787-cc1.cmd', 'x86': '08_build/runs/s6ln-g1a/run.cmd'}
REFRUN = {'sparc': '08_build/runs/m3p815-cc/out', 'm68k': '08_build/runs/m7p787-cc1/out', 'x86': '08_build/runs/s6ln-g1a/out'}
IMG = {'sparc': '03_original/sparc/binaries/mach_kernel', 'x86': '03_original/x86-mk-183.34/binaries/mach_kernel'}
IMG_SHA = {'sparc': '287ababa091f5f64b42cad2d289f0e828d88127cba858ba8fe440f88ae65b8e1',
           'x86': 'cb6217c2f454c07b4eb8d6a98850cb2e3bb9cadac477449ea1ad17999bcdf78f'}
INSN = '09_validation/reconstruction/m5-sparc-insn-20261113.json'

KD, TTY, KE, CO, KC, SP, VP, RI, VS = ('src/bsd/kern/kern_descrip.c', 'src/bsd/kern/tty.c', 'src/bsd/kern/kern_exit.c', 'src/kern/callout.c',
                                      'src/bsd/kern/kern_clock.c', 'src/bsd/kern/subr_prf.c', 'src/vm/vm_pager.c', 'src/bsd/netinet/raw_ip.c',
                                      'src/bsd/kern/vfs_syscalls.c')
VPH, VNH = 'src/vm/vm_pager.h', 'src/vm/vnode_pager.h'
SOURCES = [KD, TTY, KE, CO, KC, SP, VP, RI, VS]
TARGETS = {KD: ['_dup', '_dup2', '_fcntl'], TTY: ['_ttyopen', '_ttyclose'], KE: ['_init_process'], CO: ['_calloutDeadlineFromInterval'],
           KC: ['_untimeout'], SP: ['__printf'], VP: ['_vm_pager_deallocate'], RI: ['_rip_output'], VS: ['__utime']}

OLD_VP = ['void vm_pager_deallocate(pager)', '\tvm_pager_t\tpager;', '{', '\tif (pager == vm_pager_null)',
          '\t\tpanic("vm_pager_deallocate: null pager");', '\tif (pager->is_device)', '\t\tdevice_dealloc(pager);', '\telse',
          '\t\tvnode_dealloc(pager);', '}']
OLD_VP68 = OLD_VP[:5] + ['#if\tm68k\t/* plan 465 (m68k) begin: vnode case first (original falls through to vnode_dealloc; D081) */',
                         '\tif (pager->is_device == 0)', '\t\tvnode_dealloc(pager);', '\telse', '\t\tdevice_dealloc(pager);',
                         '#else\t/* plan 465 (m68k) end */', '\tif (pager->is_device)', '\t\tdevice_dealloc(pager);', '\telse',
                         '\t\tvnode_dealloc(pager);', '#endif\t/* plan 465 (m68k) */', '}']
NEW_V7A = ['boolean_t vm_pager_deallocate(pager)'] + OLD_VP[1:5] + ['\tif (pager->is_device == 0)', '\t\treturn(vnode_dealloc(pager));',
                                                                    '\treturn(device_dealloc(pager));', '}']
NEW_V7B = OLD_VP[:5] + ['\tif (pager->is_device == 0)', '\t\tvnode_dealloc(pager);', '\telse', '\t\tdevice_dealloc(pager);', '}']
RI_80 = '\tif (rp->rcb_proto.sp_protocol != IPPROTO_RAW'
RI_82 = '\t    && rp->rcb_proto.sp_protocol != IPPROTO_IGMP\t/* plan 168 (authored; original bytes) */'
RI_108 = '\t\tip->ip_p = rp->rcb_proto.sp_protocol;'
RI_139 = '\t\tip->ip_p = (rp->rcb_proto.sp_protocol ? rp->rcb_proto.sp_protocol : IPPROTO_RAW);'
RI_INS = ('ins', RI, 70, '\tstruct rawcb *rp = sotorawcb(so);', '\tshort proto = rp->rcb_proto.sp_protocol;')
UT = ['\tstruct vattr vattr;', '\tstruct timeval tv;', '\ttime_t times[2];']


def L(path, line, old, new, m68k=None):
    """one-line replacement; m68k = line number in the m68k stage when it differs (overlay)."""
    return ('line', path, line, old, new, m68k)


def ut_perm(order):
    return [('block', VS, 931, UT, [UT[i] for i in order], None)]


# variant id -> (name, edits, compiled sources, architectures)
VARIANTS = collections.OrderedDict([
    ('v00', ('control', [], SOURCES, ('sparc', 'm68k', 'x86'))),
    ('v01', ('V1', [L(KD, 93, '\tif (u.u_ofile[uap->i] != fp) {', '\tif (fp != u.u_ofile[uap->i]) {'),
                    L(KD, 120, '\tif (u.u_ofile[uap->i] != fp ||', '\tif (fp != u.u_ofile[uap->i] ||'),
                    L(KD, 145, '\tif (u.u_ofile[uap->i] != fp) {\t/* plan 204 (original 0x103fe9) */',
                      '\tif (fp != u.u_ofile[uap->i]) {\t/* plan 204 (original 0x103fe9) */'),
                    L(KD, 203, '\t\tif (u.u_ofile[uap->fdes] != fp) {', '\t\tif (fp != u.u_ofile[uap->fdes]) {')], [KD], ('sparc', 'm68k', 'x86'))),
    ('v02', ('V2', [L(TTY, 824, '\t\t} else if (pp->p_pgrp != tp->t_pgrp)', '\t\t} else if (tp->t_pgrp != pp->p_pgrp)'),
                    L(TTY, 864, '\tif (cons_tp == tp) {', '\tif (tp == cons_tp) {')], [TTY], ('sparc', 'm68k', 'x86'))),
    ('v03', ('V3', [L(KE, 733, '\tif (p->p_pgrp != p->p_pid)\t/* plan 213 (original 0x1067f4) */',
                      '\tif (p->p_pid != p->p_pgrp)\t/* plan 213 (original 0x1067f4) */', m68k=742)], [KE], ('sparc', 'm68k', 'x86'))),
    ('v04', ('V4', [L(CO, 266, '\treturn (clock_value(SYSTEM_CLOCK) + interval);', '\treturn (interval + clock_value(SYSTEM_CLOCK));')],
             [CO], ('sparc', 'm68k', 'x86'))),
    ('v05', ('V5', [L(KC, 242, '\t(void) ns_untimeout(fun, arg);', '\treturn (ns_untimeout(fun, arg));', m68k=317)], [KC], ('sparc', 'm68k', 'x86'))),
    ('v06', ('V6', [L(SP, 284, '\treturn (prf(format, ap, flags, ttyp));', '\tprf(format, ap, flags, ttyp);', m68k=285)], [SP], ('sparc', 'm68k', 'x86'))),
    ('v07', ('V7a', [('block', VP, 92, OLD_VP, NEW_V7A, OLD_VP68),
                     L(VPH, 60, 'void\t\tvm_pager_deallocate();', 'boolean_t\tvm_pager_deallocate();'),
                     L(VNH, 129, 'void\t\tvnode_dealloc();', 'boolean_t\tvnode_dealloc();')], [VP], ('sparc', 'm68k', 'x86'))),
    ('v08', ('V7b', [('block', VP, 92, OLD_VP, NEW_V7B, None)], [VP], ('sparc', 'x86'))),
    ('v09', ('V8a', [RI_INS, L(RI, 80, RI_80, '\tif (proto != IPPROTO_RAW'),
                     L(RI, 82, RI_82, RI_82.replace('rp->rcb_proto.sp_protocol', 'proto'))], [RI], ('sparc', 'm68k', 'x86'))),
    ('v10', ('V8b', [RI_INS, L(RI, 80, RI_80, '\tif (proto != IPPROTO_RAW'),
                     L(RI, 82, RI_82, RI_82.replace('rp->rcb_proto.sp_protocol', 'proto')),
                     L(RI, 108, RI_108, '\t\tip->ip_p = proto;'), L(RI, 139, RI_139, '\t\tip->ip_p = (proto ? proto : IPPROTO_RAW);')],
             [RI], ('sparc', 'm68k', 'x86'))),
    ('v11', ('V8c', [L(RI, 80, RI_80, RI_80.replace('rp->', '(short)rp->')), L(RI, 82, RI_82, RI_82.replace('rp->', '(short)rp->'))],
             [RI], ('sparc', 'm68k', 'x86'))),
] + [('v%02d' % (11 + k), ('V9.%d' % k, ut_perm(o), [VS], ('sparc', 'm68k', 'x86')))
     for k, o in enumerate([(0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0)], 1)])


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m5_sparc_probe.py) ----
def apply_edits(text, edits, arch):
    """apply the edits of one file to its text; every anchor is checked (line number and exact line)."""
    lines = text.split('\n')
    ops = []
    for e in edits:
        kind = e[0]
        if kind == 'line':
            _, path, line, old, new, l68 = e
            n = l68 if (arch == 'm68k' and l68) else line
            assert lines[n - 1] == old, ('line', path, n, arch, lines[n - 1])
            assert sum(1 for x in lines if x == old) == 1, ('full line not unique', path, old)
            ops.append((n, 'line', n, [new]))
        elif kind == 'ins':
            _, path, line, anchor, new = e
            assert lines[line - 1] == anchor, ('ins', path, line, arch)
            ops.append((line + 0.5, 'ins', line, [new]))
        elif kind == 'block':
            _, path, line, old, new, old68 = e
            ob = old68 if (arch == 'm68k' and old68) else old
            starts = [i for i in range(len(lines)) if lines[i:i + len(ob)] == ob]
            assert len(starts) == 1, ('block not unique', path, arch, len(starts))
            n = starts[0] + 1
            if not (arch == 'm68k' and old68):
                assert n == line, ('block line', path, arch, n)
            ops.append((n, 'block', n, new, len(ob)))
        else:
            raise ValueError(kind)
    for op in sorted(ops, key=lambda x: -x[0]):
        if op[1] == 'line':
            lines[op[2] - 1:op[2]] = op[3]
        elif op[1] == 'ins':
            lines[op[2]:op[2]] = op[3]
        else:
            lines[op[2] - 1:op[2] - 1 + op[4]] = op[3]
    return '\n'.join(lines)


def edits_by_file(edits):
    out = collections.OrderedDict()
    for e in edits:
        out.setdefault(e[1], []).append(e)
    return out


def compile_line(lines, src):
    """the one RUN line that compiles src with -c and -o (tokens), as (index, tokens)."""
    hits = []
    for i, l in enumerate(lines):
        t = l.split()
        if t and t[0] == 'RUN' and '-c' in t and '-o' in t and 'src/' + src in t:
            hits.append((i, t))
    assert len(hits) == 1, (src, len(hits))
    return hits[0]


RANK = {'same': 4, 'size-equal-MATCH_UNVERIFIED': 3, 'size-equal-DIFF': 2, 'size-differs': 1, 'unknown': 0}


def status(size, extent, verdict):
    if verdict is None or extent is None:
        return 'unknown'
    if size != extent:
        return 'size-differs'
    return 'same' if verdict == 'MATCH' else 'size-equal-' + verdict


def worse(before, after):
    """after is worse than before (rank drop, or more raw differences at the same DIFF rank)."""
    if RANK[after['status']] < RANK[before['status']]:
        return True
    return after['status'] == before['status'] == 'size-equal-DIFF' and after['byte_differences'] > before['byte_differences']


def supports(t, base):
    """target t (after) supports the variant: complete size, no raw/ref differences, no new unverified references."""
    if t['status'] not in ('same', 'size-equal-MATCH_UNVERIFIED'):
        return False
    if t['byte_differences'] or t['refs_differ']:
        return False
    return collections.Counter(t['refs_unverified']) <= collections.Counter(base['refs_unverified']) and \
        set(t['data_sections_unverified']) <= set(base['data_sections_unverified'])


# ---- stage / cmd ----
def walk(root):
    out = {}
    for r, ds, fs in os.walk(root):
        for f in fs:
            p = os.path.join(r, f)
            assert os.path.isfile(p) and not os.path.islink(p), p
            out[os.path.relpath(p, root)] = sha(p)
    return out


def cmd_stage():
    man = {}
    for arch in ('sparc', 'm68k', 'x86'):
        base = BASE[arch]
        bw = walk(base)
        top = os.path.join(TOOLS, 'm5p821-' + arch)
        assert not os.path.exists(top), top
        for vid, (name, edits, srcs, archs) in VARIANTS.items():
            if arch not in archs:
                continue
            dst = os.path.join(top, vid, 'src')
            shutil.copytree(base, dst, symlinks=False)
            changed = []
            for path, es in edits_by_file(edits).items():
                p = os.path.join(dst, path)
                t = open(p, encoding='latin1').read()
                n = apply_edits(t, es, arch)
                assert n != t
                with open(p, 'w', encoding='latin1') as f:
                    f.write(n)
                changed.append(path)
            vw = walk(dst)
            assert set(vw) == set(bw)
            diff = sorted(k for k in vw if vw[k] != bw[k])
            assert diff == sorted(changed), (arch, vid, diff, changed)
            man.setdefault(arch, {})[vid] = dict(variant=name, changed={k: [bw[k], vw[k]] for k in diff}, files=len(vw))
        man[arch + '_base'] = dict(path=base, files=len(bw))
    json.dump(man, open(os.path.join(TOOLS, 'm5p821-stage.manifest.json'), 'w'), indent=1, sort_keys=True)
    print(json.dumps({a: {v: (x['variant'], sorted(x['changed'])) for v, x in man[a].items()} for a in ('sparc', 'm68k', 'x86')}, indent=1))


def outname(vid, tokens):
    o = tokens[tokens.index('-o') + 1]
    return 'p821_%s__%s' % (vid, os.path.basename(o))


def run_line(tokens, outname):
    t = list(tokens)
    t[t.index('-o') + 1] = 'stage/' + outname
    return ' '.join(t)


def rid(arch, vid):
    return 'm5p821-%s-%s' % (arch, vid)


def cmd_cmd():
    n = 0
    for arch in ('sparc', 'm68k', 'x86'):
        lines = open(CMDS[arch]).read().split('\n')
        for vid, (name, edits, srcs, archs) in VARIANTS.items():
            if arch not in archs:
                continue
            runs, exp = [], []
            for s in srcs:
                _, t = compile_line(lines, s)
                on = outname(vid, t)
                runs.append(run_line(t, on))
                exp.append('EXPECT ' + on)
            p = os.path.join(TOOLS, rid(arch, vid) + '.cmd')
            with open(p, 'w') as f:
                f.write('# plan 821.8: %s %s (%s); lines of %s with only -o changed\n' % (arch, vid, name, CMDS[arch]))
                f.write('\n'.join(runs + exp) + '\n')
            n += 1
    print(n, 'command files')


# ---- compare ----
def obj_sig(p):
    import l2_prefix_diff as PD
    s = PD.obj_sig(p)
    s.pop('stabs')
    return s


def canon(p):
    import m3_m68k_diag as MD
    return MD.canon(p)


class OrigImg:
    def __init__(self, arch):
        import l1_compare as C
        import l1_sparc as LS
        assert sha(IMG[arch]) == IMG_SHA[arch]
        self.arch = arch
        self.mod = LS if arch == 'sparc' else C
        self.img = self.mod.Image(IMG[arch])
        o = self.img.o
        self.text = [s for s in o['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
        self.starts = sorted({y['value'] for y in o['symbols'] if y['kind'] == 'SECT' and not y['stab'] and y['sect'] == self.text['index']})
        self.end = self.text['addr'] + self.text['size']

    def extent(self, a):
        if a not in self.starts:
            return None
        i = self.starts.index(a)
        return (self.starts[i + 1] if i + 1 < len(self.starts) else self.end) - a

    def single(self, name):
        v = self.img.sym.get(name)
        return next(iter(v)) if v and len(v) == 1 else None


def functions(p):
    ob = macho_obj.parse(open(p, 'rb').read())
    ts = [s for s in ob['sections'] if (s['segname'], s['sectname']) == ('__TEXT', '__text')][0]
    syms = collections.defaultdict(list)
    for y in ob['symbols']:
        if y['kind'] == 'SECT' and y['sect'] == ts['index'] and not y['stab']:
            syms[y['value'] - ts['addr']].append(y['name'])
    st = sorted(syms)
    return ob, ts, [(syms[s], s, st[k + 1] if k + 1 < len(st) else ts['size']) for k, s in enumerate(st)]


def func_report(O, p, names):
    """per-function L1 at the original address of the function (one placement per function)."""
    ob, ts, fs = functions(p)
    base = O.mod.placements_from_image(O.img, p)
    out = {}
    for nms, lo, hi in fs:
        nm = [x for x in nms if O.single(x) is not None]
        if not nm or (names is not None and nm[0] not in names):
            continue
        a = O.single(nm[0])
        ext = O.extent(a)
        pl = dict(base)
        pl['__TEXT,__text'] = ts['addr'] + (a - (ts['addr'] + lo))
        d = O.mod.compare(O.img, p, pl, None, set(pl))
        v = [f for f in d['functions'] if f['section'] == '__TEXT,__text' and f['object_range'] == [lo, hi]]
        f = v[0] if len(v) == 1 else None
        out[nm[0]] = dict(size=hi - lo, extent=ext, verdict=f['verdict'] if f else None,
                          status=status(hi - lo, ext, f['verdict'] if f else None),
                          byte_differences=f['byte_differences'] if f else None, refs_differ=f['refs_differ'] if f else None,
                          refs_unverified=sorted(f['refs_unverified']) if f else [],
                          data_sections_unverified=sorted(str(k) for k, v in f['data_sections'].items() if v != 'ok') if f else [])
    return out


def range_bytes(p):
    """name -> (bytes, relocations) of every __text function range of the object (for unnamed-function comparisons)."""
    b = open(p, 'rb').read()
    ob, ts, fs = functions(p)
    nm = {i: y['name'] for i, y in enumerate(ob['symbols'])}
    out = {}
    for nms, lo, hi in fs:
        rel = [(r['address'] - lo, nm[r['symbolnum']] if (not r['scattered'] and r['extern']) else r.get('symbolnum', r.get('value')),
                r['type'], r['scattered']) for r in ts['relocs'] if lo <= r['address'] < hi]      # file order (mixed key types)
        out[nms[0]] = (b[ts['offset'] + lo:ts['offset'] + hi].hex(), rel)
    return out


def compare_variant(arch, O, p, p0, srcs):
    """one compiled variant object p against its control p0."""
    c, c0 = canon(p), canon(p0)
    rec = dict(object=os.path.basename(p), sha256=sha(p), canon_equal=(c == c0), sig_equal=(obj_sig(p) == obj_sig(p0)))
    rb, rb0 = range_bytes(p), range_bytes(p0)
    rec['functions_added'] = sorted(set(rb) - set(rb0))
    rec['functions_removed'] = sorted(set(rb0) - set(rb))
    rec['functions_changed'] = sorted(n for n in set(rb) & set(rb0) if rb[n] != rb0[n])
    rec['sections_changed'] = sorted(k for k in set(c) | set(c0) if k != '__TEXT,__text' and c.get(k) != c0.get(k))
    if arch == 'm68k':
        rec['verdict'] = 'preserved' if rec['canon_equal'] and rec['sig_equal'] else 'changed'
        return rec
    if arch == 'x86':
        if rec['canon_equal'] and rec['sig_equal']:
            rec['verdict'] = 'preserved'
            return rec
        names = set(rec['functions_changed']) | set(rec['functions_added'])
        fr = func_report(O, p, None)
        sub = {n: fr.get(n) for n in sorted(names)}
        rec['changed_function_l1'] = sub
        if rec['sections_changed'] or any(v is None for v in sub.values()):
            rec['verdict'] = 'inconclusive'
        elif all(v['status'] == 'same' for v in sub.values()):
            rec['verdict'] = 'x86-183.34 kept'
        elif any(v['status'] in ('size-differs', 'size-equal-DIFF') for v in sub.values()):
            rec['verdict'] = 'conflict with x86-183.34'
        else:
            rec['verdict'] = 'inconclusive'
        return rec
    # sparc
    after, before = func_report(O, p, None), func_report(O, p0, None)
    rec['functions'] = {n: dict(before=before.get(n), after=after.get(n)) for n in sorted(set(after) | set(before))}
    rec['worse'] = sorted(n for n in set(after) & set(before) if worse(before[n], after[n]))
    named = set(after) | set(before)
    rec['unnamed_changed'] = sorted(n for n in rec['functions_changed'] if n not in named)
    tg = {}
    for s in srcs:
        for n in TARGETS[s]:
            tg[n] = dict(before=before.get(n), after=after.get(n), supported=bool(after.get(n) and before.get(n) and supports(after[n], before[n])))
    rec['targets'] = tg
    return rec


def cmd_compare(out):
    insn = json.load(open(INSN))
    m2 = {f['name']: f['m2_extent'] for f in insn['functions']}
    O = {'sparc': OrigImg('sparc'), 'x86': OrigImg('x86')}
    man = json.load(open(os.path.join(TOOLS, 'm5p821-stage.manifest.json')))
    res = collections.OrderedDict()
    ctrl = {}
    for arch in ('sparc', 'm68k', 'x86'):
        lines = open(CMDS[arch]).read().split('\n')
        # controls
        cc = {}
        for s in SOURCES:
            _, t = compile_line(lines, s)
            ref = os.path.join(REFRUN[arch], os.path.basename(t[t.index('-o') + 1]))
            p0 = os.path.join('08_build/runs', rid(arch, 'v00'), 'out', outname('v00', t))
            cc[s] = dict(object=os.path.basename(p0), reference=ref, file_equal=(sha(p0) == sha(ref)),
                         canon_equal=(canon(p0) == canon(ref)), sig_equal=(obj_sig(p0) == obj_sig(ref)))
        ctrl[arch] = cc
        assert all(x['canon_equal'] and x['sig_equal'] for x in cc.values()), (arch, cc)
        for vid, (name, edits, srcs, archs) in VARIANTS.items():
            if vid == 'v00' or arch not in archs:
                continue
            for s in srcs:
                _, t = compile_line(lines, s)
                p = os.path.join('08_build/runs', rid(arch, vid), 'out', outname(vid, t))
                p0 = os.path.join('08_build/runs', rid(arch, 'v00'), 'out', outname('v00', t))
                r = compare_variant(arch, O.get(arch), p, p0, srcs)
                res.setdefault(vid, dict(variant=name, edits=[list(map(str, e)) for e in edits], results={}))['results'][arch] = r
    # SPARC targets: M2 extent equals the symbol extent
    for vid, v in res.items():
        for n, t in v['results']['sparc']['targets'].items():
            assert t['before']['extent'] == m2[n] == t['before']['size'], (vid, n)
    # verdicts
    for vid, v in res.items():
        r = v['results']
        sp = r['sparc']
        sup = {n: t['supported'] for n, t in sp['targets'].items()}
        m68 = r['m68k']['verdict'] if 'm68k' in r else 'not compiled (m68k text already the variant)'
        x86 = r['x86']['verdict']
        if all(sup.values()) and not sp['worse']:
            gates = [m68 in ('preserved', 'not compiled (m68k text already the variant)'), x86 in ('preserved', 'x86-183.34 kept')]
            if all(gates):
                verdict = 'shared candidate' + (' (side changes)' if sp['unnamed_changed'] or sp['sections_changed'] else '')
            elif 'inconclusive' in (x86,):
                verdict = 'SPARC supported, gate inconclusive'
            else:
                verdict = 'SPARC only, unresolved conflict'
        elif any(sup.values()) and not sp['worse']:
            verdict = 'partial'
        else:
            verdict = 'not supported'
        v['support'] = sup
        v['verdict'] = verdict
        v['gates'] = dict(m68k=m68, x86=x86, sparc_worse=sp['worse'], sparc_unnamed_changed=sp['unnamed_changed'],
                          sparc_sections_changed=sp['sections_changed'])
    here = os.path.dirname(os.path.abspath(__file__))
    S = {vid: dict(variant=v['variant'], verdict=v['verdict'], support=v['support'], gates=v['gates']) for vid, v in res.items()}
    runs = {a: {v: rid(a, v) for v, x in VARIANTS.items() if a in x[3]} for a in ('sparc', 'm68k', 'x86')}
    json.dump(dict(plan=821, runs=runs, images={a: dict(path=IMG[a], sha256=IMG_SHA[a]) for a in IMG},
                   stage_manifest=sha(os.path.join(TOOLS, 'm5p821-stage.manifest.json')),
                   tools={n: sha(os.path.join(here, n)) for n in ('m5_sparc_probe.py', 'l1_sparc.py', 'l1_compare.py', 'macho_obj.py',
                                                                  'm3_m68k_diag.py', 'l2_prefix_diff.py')},
                   limits='byte agreement is not proof of the original source; m68k/x86 gates assume one shared 183.34 source; '
                          'V7a changes headers used by other objects that are not compiled here',
                   controls=ctrl, summary=S, variants=res), open(out, 'w'), indent=1)
    print(json.dumps(S, indent=1))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['stage']:
        cmd_stage()
    elif a == ['cmd']:
        cmd_cmd()
    elif len(a) == 2 and a[0] == 'compare':
        cmd_compare(a[1])
    else:
        sys.exit(__doc__)
