#!/usr/bin/env python3
"""m3_sparc_offsets.py -- plan 817 (M3-SPARC-9): offset/size probe of the SPARC overlay and Mach structs against the
original SPARC bytes, and the M3 closure evidence summary.

  python3 10_tools/reconstruction/m3_sparc_offsets.py stage
  python3 10_tools/reconstruction/m3_sparc_offsets.py cmd PROBE.cmd
  python3 10_tools/reconstruction/m3_sparc_offsets.py compare RUN_ID RECORD.json

stage    08_build/runs/tools/m3p815-stage (manifest-checked) copied to m3p817-stage + src/probe/sparc_offsets.c (written here).
cmd      the -c/-o compile line of kern/ast.c in run m3p815-cc with source src/src/probe/sparc_offsets.c and output
         stage/P817__sparc_offsets.o.
compare  the table _kr_m3_offsets of the probe object (SPARC MH_OBJECT, big-endian, __DATA,__data, markers, 4-byte words, no
         relocation inside) against EXPECT; record-only rows are outside the denominator; the closure evidence summary.
"""
import sys, os, json, shutil, hashlib, struct

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import macho_obj

BASE = '08_build/runs/tools/m3p815-stage'
STAGE = '08_build/runs/tools/m3p817-stage'
REF_RUN = 'm3p815-cc'
PROBE = 'probe/sparc_offsets.c'
OUT = 'P817__sparc_offsets.o'
START, END = 0x4b524d33, 0x454e4421          # "KRM3", "END!"
EXPECT = [
    ('pcb.user_regs', 'KR_OFF(struct pcb, pcb_p810_user_regs)', 0x234, '_init_task 0xf0009688/0xf0009694/0xf000969c'),
    ('thread.pcb', 'KR_OFF(struct thread, pcb)', 0x28, '_init_task 0xf0009688'),
    ('task.map', 'KR_OFF(struct task, map)', 0xc, '_task_info 0xf0073bf8'),
    ('vm_map.pmap', 'KR_OFF(struct vm_map, pmap)', 0x24, '_task_info 0xf0073c08'),
    ('vm_map.size', 'KR_OFF(struct vm_map, size)', 0x28, '_task_info 0xf0073c00'),
    ('pmap.stats.resident_count', 'KR_OFF(struct pmap, stats.resident_count)', 0x20, '_task_info 0xf0073c0c'),
    ('task.priority', 'KR_OFF(struct task, priority)', 0x48, '_task_create 0xf0073050'),
    ('task.kernel_privilege', 'KR_OFF(struct task, kernel_privilege)', 0x4c, '_task_create 0xf0072fd8-0xf0072fdc'),
    ('task.kernel_vm_space', 'KR_OFF(struct task, kernel_vm_space)', 0x50, '_task_create 0xf0072ecc; _task_init 0xf0072e50'),
    ('sizeof task', 'sizeof(struct task)', 0x8c, '_task_init 0xf0072e08 -> _zinit 0xf0072e20'),
    ('thread.timer', 'KR_OFF(struct thread, timer)', 0x118, '_thread_timeout_setup 0xf0070cb0'),
    ('thread.depress_timer', 'KR_OFF(struct thread, depress_timer)', 0x150, '_thread_timeout_setup 0xf0070cc8'),
    ('thread.active', 'KR_OFF(struct thread, active)', 0x188, '_thread_terminate 0xf00748f4/0xf0074908'),
    ('thread.ast', 'KR_OFF(struct thread, ast)', 0x18c, 'ast_context 0xf00669dc'),
    ('thread.processor_set', 'KR_OFF(struct thread, processor_set)', 0x190, '_thread_get_assignment 0xf0075bc4'),
    ('thread.bound_processor', 'KR_OFF(struct thread, bound_processor)', 0x194, '_thread_bind 0xf0071214'),
    ('thread.allocInProgress', 'KR_OFF(struct thread, allocInProgress)', 0x198, '0xf00740d0'),
    ('sizeof thread', 'sizeof(struct thread)', 0x1a0, '_thread_init 0xf0073ff4 -> _zinit 0xf0074008; _thread_create _memcpy 0xf0074144'),
    ('_thread_call.deadline', 'KR_OFF(struct _thread_call, deadline)', 0x18, '_calloutEntryDispatchDelayed std 0xf00770a0'),
    ('sizeof _thread_call', 'sizeof(struct _thread_call)', 0x28, 'timer_elt fields from +0x28; callout_entry _kalloc(0x28) 0xf0076e48'),
    ('timer_elt.set', 'KR_OFF(struct timer_elt, set)', 0x34, '_set_timeout 0xf0069a38'),
    ('sizeof timer_elt', 'sizeof(struct timer_elt)', 0x38, 'thread.depress_timer - thread.timer = 0x150 - 0x118'),
    ('sizeof pmap', 'sizeof(struct pmap)', 0x28, '_pmap_init 0xf009c70c; _pmap_create _bzero 0xf009c814'),
    ('regs.r_pc', 'KR_OFF(struct regs, r_pc)', 0x4, '_sigreturn pcb+0x238 0xf00aa82c minus 0x234'),
    ('regs.r_npc', 'KR_OFF(struct regs, r_npc)', 0x8, '_sigreturn pcb+0x23c 0xf00aa834 minus 0x234'),
    ('regs.r_g1', 'KR_OFF(struct regs, r_g1)', 0x10, '_sigreturn pcb+0x244 0xf00aa85c minus 0x234'),
    ('regs.r_o0', 'KR_OFF(struct regs, r_o0)', 0x2c, '_sigreturn pcb+0x260 0xf00aa864 minus 0x234'),
    ('regs.r_o6', 'KR_OFF(struct regs, r_o6)', 0x44, '_sigreturn pcb+0x278 0xf00aa824 minus 0x234'),
    ('sizeof regs', 'sizeof(struct regs)', None, 'no original evidence (recorded only)'),
    ('sizeof pcb', 'sizeof(struct pcb)', None, 'placeholder layout (recorded only)'),
]
HEADERS = ['mach/mach_types.h', 'kern/task.h', 'kern/thread.h', 'kern/time_out.h', 'kern/thread_call_private.h', 'vm/vm_map.h',
           'machdep/sparc/thread.h', 'machdep/sparc/pmap.h', 'architecture/sparc/reg.h']


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


# ---- pure parts (tested by test_m3_sparc_offsets.py) ----
def probe_text():
    L = ['/* plan 817 probe (m3_sparc_offsets.py): struct offsets/sizes as initialized data */']
    L += ['#import <%s>' % h for h in HEADERS]
    L += ['#define KR_OFF(t, f) ((unsigned long)&((t *)0)->f)', '', 'unsigned long kr_m3_offsets[] = {', '    0x%xUL,' % START]
    L += ['    %s,\t/* %s */' % (e[1], e[0]) for e in EXPECT]
    L += ['    0x%xUL' % END, '};', '']
    return '\n'.join(L)


def read_table(data, sym_off):
    """the table at offset sym_off of a big-endian data block: markers, values; asserts the frame."""
    n = len(EXPECT) + 2
    assert sym_off % 4 == 0 and sym_off + 4 * n <= len(data), 'table out of bounds'
    words = [struct.unpack('>I', data[sym_off + 4 * k:sym_off + 4 * k + 4])[0] for k in range(n)]
    assert words[0] == START and words[-1] == END, 'markers'
    return words[1:-1]


# ---- file parts ----
def cmd_stage():
    m = json.load(open(BASE + '.manifest.json'))
    for e in m['files']:
        assert sha(os.path.join(BASE, e[0])) == e[2], e[0]
    assert not os.path.exists(STAGE)
    shutil.copytree(BASE, STAGE, symlinks=True)
    p = os.path.join(STAGE, 'src', PROBE)
    os.makedirs(os.path.dirname(p))
    open(p, 'w').write(probe_text())
    files = [list(e[:3]) for e in m['files']] + [['src/' + PROBE, 'plan 817 probe (m3_sparc_offsets.py)', sha(p)]]
    on_disk = sorted(os.path.relpath(os.path.join(a, f), STAGE) for a, _, fs in os.walk(STAGE) for f in fs)
    assert on_disk == sorted(e[0] for e in files)
    json.dump(dict(plan=817, base=BASE, base_manifest_sha256=sha(BASE + '.manifest.json'), added=['src/' + PROBE], files=files),
              open(STAGE + '.manifest.json', 'w'), indent=1)
    print('stage', STAGE, 'files', len(files))


def cmd_cmd(out):
    L = [l for l in open(os.path.join('08_build/runs', REF_RUN, 'run.cmd')).read().splitlines()
         if l.startswith('RUN ') and ' src/src/kern/ast.c ' in l + ' ' and ' -c ' in l and ' -o ' in l]
    assert len(L) == 1, len(L)
    w = L[0].split()
    assert w[w.index('-c') + 1] == 'src/src/kern/ast.c'
    w[w.index('-c') + 1] = 'src/src/' + PROBE
    w[w.index('-o') + 1] = 'stage/' + OUT
    open(out, 'w').write('# plan 817: SPARC offset probe (m3_sparc_offsets.py cmd), flags of the kern/ast.c line of %s\n' % REF_RUN
                         + ' '.join(w) + '\nEXPECT ' + OUT + '\n')
    print(' '.join(w)[-140:])


def cmd_compare(rid, outj):
    rd = os.path.join('08_build/runs', rid)
    assert os.path.isdir(os.path.join(rd, 'out')) and os.path.normpath(json.load(open(os.path.join(rd, 'prepare.json')))['src']) == STAGE
    assert open(os.path.join(rd, 'tools.actual')).read() == open(os.path.join(rd, 'tools.expected')).read()
    p = os.path.join(rd, 'out', OUT)
    ob = open(p, 'rb').read()
    o = macho_obj.parse(ob)
    assert o['endian'] == 'big' and o['cputype'] == 14 and o['filetype'] == 1, (o['endian'], o['cputype'], o['filetype'])
    d = [s for s in o['sections'] if (s['segname'], s['sectname']) == ('__DATA', '__data')]
    assert len(d) == 1
    d = d[0]
    sy = [y for y in o['symbols'] if y['name'] == '_kr_m3_offsets' and y['kind'] == 'SECT' and not y['stab']]
    assert len(sy) == 1 and sy[0]['sect'] == d['index'], sy
    off = sy[0]['value'] - d['addr']
    data = ob[d['offset']:d['offset'] + d['size']]
    vals = read_table(data, off)
    span = (off, off + 4 * (len(EXPECT) + 2))
    assert not [r for r in d['relocs'] if span[0] <= (r['address']) < span[1]], 'relocation inside the table'
    rows = []
    for (name, expr, exp, ev), v in zip(EXPECT, vals):
        rows.append(dict(name=name, expr=expr, value='0x%x' % v, expected=None if exp is None else '0x%x' % exp,
                         equal=None if exp is None else v == exp, evidence=ev))
    comp = [r for r in rows if r['equal'] is not None]
    adopt = json.load(open('09_validation/reconstruction/m3-sparc-adopt-20261113.json'))['summary']
    S = dict(compared=len(comp), equal=sum(r['equal'] for r in comp), recorded_only={r['name']: r['value'] for r in rows if r['equal'] is None},
             all_equal=all(r['equal'] for r in comp),
             counts=dict(targets=227, compiled=221, object_match=adopt['object_match'], not_match=221 - adopt['object_match'], compile_failures=6),
             abi_record='09_validation/reconstruction/m0-abi-sparc-20261112.json',
             generators=dict(config='gen_config_headers.py x86 and --arch sparc --check exit 0 (plan 815)',
                             mig='28/29 07 MIG files equal the -arch sparc regeneration; driverServerServer.c needs a SPARC version (plan 812)',
                             compiled_by='cc-744.13 SPARC, run m3p815-cc'),
             handover=['NOT_MATCH 66 and compile failures 6: causes not separated (header/type/configuration causes not excluded)',
                       'driverServerServer.c SPARC MIG version, driverkit/sparc/driverTypesPrivate.h, request/reply layout check',
                       'pcb/pmap placeholder fields (only the measured offsets are known)',
                       'configuration candidates of plan 816 (evidence differs 3, all NOT_MATCH 4, redefinitions 4, numeric uses 12)',
                       'GCC27 completion items 3-5 (whole compile, link, boot) in M4-M8'])
    json.dump(dict(plan=817, run=rid, stage=STAGE, stage_manifest_sha256=sha(STAGE + '.manifest.json'), object_sha256=sha(p),
                   table_bytes=data[span[0]:span[1]].hex(), summary=S, rows=rows,
                   tool=dict(path='10_tools/reconstruction/m3_sparc_offsets.py', sha256=sha(os.path.abspath(__file__)))),
              open(outj, 'w'), indent=1)
    for r in rows:
        print('%-28s %-8s %-8s %s' % (r['name'], r['value'], r['expected'], {True: 'equal', False: 'DIFFERS', None: 'record'}[r['equal']]))
    print(json.dumps({k: S[k] for k in ('compared', 'equal', 'all_equal')}))


def main():
    a = sys.argv[1:]
    if a and a[0] == 'stage':
        cmd_stage()
    elif a and a[0] == 'cmd':
        cmd_cmd(a[1])
    elif a and a[0] == 'compare':
        cmd_compare(a[1], a[2])
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main()
