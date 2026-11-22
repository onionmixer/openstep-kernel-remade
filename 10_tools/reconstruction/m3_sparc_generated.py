#!/usr/bin/env python3
"""m3_sparc_generated.py -- plan 812 (M3-SPARC-4): regenerate the 07 MIG outputs with mig -arch sparc on the real
machine and compare them with the original (-arch i386) runs and the 07 files; inventory of the configuration
headers (no value change).  Measurement only.

  python3 10_tools/reconstruction/m3_sparc_generated.py stage
  python3 10_tools/reconstruction/m3_sparc_generated.py cmd OUTDIR
  python3 10_tools/reconstruction/m3_sparc_generated.py compare TOOLS_PRE TOOLS_POST WORKDIR RECORD.json

stage    for each run of RUNS: 08_build/runs/tools/m3p812-<run>-stage = the files of its stage manifest, taken from
         the run's own input copy 08_build/runs/<run>/src (each checked against the manifest and input.expected),
         plus the SDK mach/sparc/machine_types.defs (plan 792 copy, checked against the target SHA list) at
         nextdev/mach/sparc/; manifest beside it.
cmd      OUTDIR/<run>.cmd: the run's RUN/RUNIN lines with their one '-arch i386' word made '-arch sparc', EXPECT
         lines kept, comment lines replaced by a new head line.
compare  runs m3p812-mig1..9 (in the order of RUNS; published or not): tool hashes before/after, every command's
         stderr against the original run, the complete output-name sets, byte comparison of every output (expected
         differences: all outputs of s5p344-mig1), the RUNIN header written inside src/, the 07 files through the
         explicit table K07 (with the recorded audioReplyUser.c post-processing), the driverServer routines against
         the original dispatch table, and the configuration inventory.
"""
import sys, os, re, json, csv, shutil, hashlib, subprocess, collections, struct

RUNS = ['s5p342-mig1', 's5p343-mig2', 's5p343-mig3', 's5p344-mig1', 's5p348-mig2', 's5p349-mig1', 's5p351-mig1',
        's5p361-mig3', 's5p61-mig-1']
NEW = {r: 'm3p812-mig%d' % (i + 1) for i, r in enumerate(RUNS)}
SDK = '08_build/artifacts/m0p792/sdk-sparc'
SDK_SHA = '08_build/artifacts/m0p792/sdk-sparc.target-sha.txt'
DEFS = 'mach/sparc/machine_types.defs'
EXPECT_DIFF_RUN = 's5p344-mig1'
SED = '08_build/runs/tools/s5p343-sed-audioReplyUser.py'
RUNIN_SRC = ('s5p351-mig1', 'nextdev/kernserv/kern_server_handler.h')
TOOLS = {'/lib/sparc/cpp': 'cdd7f58e74803d39c123d498cfcb260856dd58d0b8a748d0e65e50b0e7faa0b2',
         '/lib/i386/cpp': 'a21a9f03bcfac61fb1b5889fdb1bca5d4441b39fe5e5fc1a088ae247fd25127f',
         '/usr/bin/mig': '6341c61c78917109519756a59bfc41a293cb45dea50ead4e5a10b16fdfcea2f3',
         '/usr/lib/migcom': 'b9d62a0024479e129f3ecb821cb9045beef7afb99ca4dc22b6109cf84113a388',
         '/usr/lib/migcom3': '7676a20252a7b79bcd7aca45c613ebd4bfd8c57c443ab6d6cf5fd38dc9c070b8'}
K07 = [   # 07 file, run, output path under out/, post-processing
    ('07_kernel/generated/mach/memory_object_user.h', 's5p61-mig-1', 'memory_object_user.h', None),
    ('07_kernel/generated/mach/memory_object_default.h', 's5p61-mig-1', 'memory_object_default.h', None),
    ('07_kernel/generated/audioReply.h', 's5p342-mig1', 'audioReply.h', None),
    ('07_kernel/src/driverkit/libDriver/EventServer.c', 's5p343-mig2', 'EventServer.c', None),
    ('07_kernel/src/driverkit/libDriver/audioServer.c', 's5p343-mig2', 'audioServer.c', None),
    ('07_kernel/src/driverkit/libDriver/audioReplyUser.c', 's5p343-mig3', 'audioReplyUser.c', 'sed'),
    ('07_kernel/src/driverkit/driverServerServer.c', 's5p344-mig1', 'driverServerServer.c', None),
    ('07_kernel/src/mach/exc_server.c', 's5p348-mig2', 'exc_server.c', None),
    ('07_kernel/src/mach/mach_host_server.c', 's5p348-mig2', 'mach_host_server.c', None),
    ('07_kernel/src/mach/mach_port_server.c', 's5p348-mig2', 'mach_port_server.c', None),
    ('07_kernel/src/mach/mach_server.c', 's5p348-mig2', 'mach_server.c', None),
    ('07_kernel/src/mach_debug/mach_debug_server.c', 's5p349-mig1', 'mach_debug_server.c', None),
    ('07_kernel/src/kernserv/kern_server_handler.c', 's5p351-mig1', 'kern_server_handler.c', None),
    ('07_kernel/src/kernserv/kern_server_reply_user.c', 's5p351-mig1', 'kern_server_reply_user.c', None),
    ('07_kernel/src/kernserv/kern_server_handler.h', 's5p351-mig1', 'kern_server_handler.h', None),
] + [('07_kernel/src/mach/%s.c' % n, 's5p361-mig3', 'migi/%s.c' % n, None) for n in (
    'port_allocate', 'port_deallocate', 'port_set_add', 'port_set_allocate', 'port_set_deallocate', 'task_set_special_port',
    'thread_get_special_port', 'thread_set_special_port', 'vm_deallocate', 'vm_read', 'port_set_backlog', 'vm_allocate',
    'vm_protect', 'vm_write')]
IMG, IMG_SHA = '03_original/sparc/binaries/mach_kernel', '287ababa091f5f64b42cad2d289f0e828d88127cba858ba8fe440f88ae65b8e1'
DISPATCH = (0xf0112304, 0x112304, 2700, 39)        # table VA, file offset, base id, slots (_driverServer_server_routine)


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


# ---- pure parts (tested by test_m3_sparc_generated.py) ----
def sparc_line(line):
    """one RUN/RUNIN line with its single '-arch i386' word pair made '-arch sparc'."""
    w = line.split(' ')
    assert w[0] in ('RUN', 'RUNIN'), line
    k = [i for i in range(len(w) - 1) if w[i] == '-arch' and w[i + 1] == 'i386']
    assert len(k) == 1 and line.count('i386') == 1, line
    w[k[0] + 1] = 'sparc'
    return ' '.join(w)


def cmd_text(lines, run):
    out = ['# m3p812: plan 812 mig -arch sparc repeat of run %s (m3_sparc_generated.py cmd)' % run]
    n = 0
    for l in lines:
        if l.startswith(('RUN ', 'RUNIN ')):
            out.append(sparc_line(l))
            n += 1
        elif l.startswith('EXPECT ') or l.strip() == '':
            out.append(l)
        else:
            assert l.startswith('#'), l
    assert n > 0
    return out, n


# ---- file parts ----
def manifest_of(run):
    src = json.load(open(os.path.join('08_build/runs', run, 'prepare.json')))['src']
    return src, json.load(open(src + '.manifest.json'))


def sdk_defs():
    for l in open(SDK_SHA):
        h, sz, p = l.split()
        if p == '/NextDeveloper/Headers/' + DEFS:
            q = os.path.join(SDK, DEFS)
            assert sha(q) == h and os.path.getsize(q) == int(sz)
            return q, p, h
    raise SystemExit('no ' + DEFS)


def stage_of(run):
    return '08_build/runs/tools/m3p812-%s-stage' % run


def cmd_stage():
    q, origin, h = sdk_defs()
    for run in RUNS:
        src, m = manifest_of(run)
        rd = os.path.join('08_build/runs', run)
        ie = {l.split()[2]: (l.split()[0], int(l.split()[1])) for l in open(os.path.join(rd, 'input.expected')).read().splitlines()}
        dst = stage_of(run)
        assert not os.path.exists(dst), dst
        files = []
        for e in m['files']:
            p = os.path.join(rd, 'src', e[0])
            assert sha(p) == e[2] and ie['src/' + e[0]] == (e[2], os.path.getsize(p)), e[0]
            t = os.path.join(dst, e[0])
            os.makedirs(os.path.dirname(t), exist_ok=True)
            shutil.copyfile(p, t)
            files.append([e[0], e[1], e[2]])
        rel = 'nextdev/' + DEFS
        t = os.path.join(dst, rel)
        assert not os.path.exists(t)
        os.makedirs(os.path.dirname(t), exist_ok=True)
        shutil.copyfile(q, t)
        files.append([rel, 'real machine %s (plan 792 copy)' % origin, h])
        on_disk = sorted(os.path.relpath(os.path.join(a, f), dst) for a, _, fs in os.walk(dst) for f in fs)
        assert on_disk == sorted(f[0] for f in files)
        json.dump(dict(plan=812, run=run, base=src, base_manifest_sha256=sha(src + '.manifest.json'), restored_from=rd + '/src',
                       sdk_list=SDK_SHA, sdk_list_sha256=sha(SDK_SHA), added=[rel], files=files), open(dst + '.manifest.json', 'w'), indent=1)
        print('stage', dst, 'files', len(files))


def cmd_cmd(outdir):
    os.makedirs(outdir, exist_ok=True)
    for run in RUNS:
        L = open(os.path.join('08_build/runs', run, 'run.cmd')).read().splitlines()
        out, n = cmd_text(L, run)
        p = os.path.join(outdir, run + '.cmd')
        open(p, 'w').write('\n'.join(out) + '\n')
        print(p, 'commands', n)


def outputs(rd):
    o = os.path.join(rd, 'out')
    return sorted(os.path.relpath(os.path.join(a, f), o) for a, _, fs in os.walk(o) for f in fs
                  if not os.path.relpath(os.path.join(a, f), o).startswith('_log/') and f != 'run.json')


def read_tools(p):
    out = {}
    for l in open(p).read().splitlines():
        h, s, path = l.split()
        out[path] = h
    return out


def dispatch_table():
    img = open(IMG, 'rb').read()
    assert hashlib.sha256(img).hexdigest() == IMG_SHA
    va, fo, base, n = DISPATCH
    return {base + k: struct.unpack('>I', img[fo + 4 * k:fo + 4 * k + 4])[0] for k in range(n)}


def cmd_compare(pre, post, workdir, outj):
    os.makedirs(workdir, exist_ok=True)
    tp, tq = read_tools(pre), read_tools(post)
    tools = dict(pre=tp, post=tq, expected=TOOLS, ok=(tp == tq and all(tp.get(k) == v for k, v in TOOLS.items())))
    rows, diffs, runs = [], [], []
    for run in RUNS:
        new = NEW[run]
        od, nd = os.path.join('08_build/runs', run), os.path.join('08_build/runs', new)
        pj = json.load(open(os.path.join(nd, 'prepare.json')))
        assert os.path.normpath(pj['src']) == stage_of(run)
        published = os.path.isdir(os.path.join(nd, 'out'))
        oc = [l for l in open(os.path.join(od, 'run.cmd')).read().splitlines() if l.startswith(('RUN ', 'RUNIN '))]
        nc = [l for l in open(os.path.join(nd, 'run.cmd')).read().splitlines() if l.startswith(('RUN ', 'RUNIN '))]
        assert nc == [sparc_line(l) for l in oc], run
        rec = dict(run=run, new_run=new, published=published, commands=len(nc))
        if published:
            oo, no = outputs(od), outputs(nd)
            rec['same_names'] = oo == no
            stderr = []
            for k in range(len(nc)):
                a = open(os.path.join(od, 'out', '_log', '%02d.err' % k), 'rb').read()
                b = open(os.path.join(nd, 'out', '_log', '%02d.err' % k), 'rb').read()
                stderr.append(dict(cmd=k, same=a == b, new_bytes=len(b)))
            rec['stderr_same'] = sum(s['same'] for s in stderr)
            rec['stderr'] = stderr
            for f in sorted(set(oo) | set(no)):
                a, b = os.path.join(od, 'out', f), os.path.join(nd, 'out', f)
                same = os.path.exists(a) and os.path.exists(b) and sha(a) == sha(b)
                rows.append(dict(run=run, output=f, same=same, expected_diff=(run == EXPECT_DIFF_RUN)))
                if not same and os.path.exists(a) and os.path.exists(b):
                    d = subprocess.run(['diff', a, b], capture_output=True, text=True).stdout
                    dp = os.path.join(workdir, '%s__%s.diff' % (run, f.replace('/', '_')))
                    open(dp, 'w').write(d)
                    diffs.append(dict(run=run, output=f, diff=dp, diff_lines=d.count('\n')))
        else:
            rec['note'] = 'not published (diagnostic)'
        runs.append(rec)
    # RUNIN header written inside src/
    r, rel = RUNIN_SRC
    a, b = os.path.join('08_build/runs', r, 'src', rel), os.path.join('08_build/runs', NEW[r], 'src', rel)
    runin = dict(path=rel, same=os.path.exists(b) and sha(a) == sha(b))
    # 07 files
    assert len(K07) == 29 and len({k[0] for k in K07}) == 29
    prov = [l.split('\t') for l in open('07_kernel/PROVENANCE.tsv').read().splitlines()]
    assert {p[0] for p in prov if len(p) > 1 and p[1] == 'generated-mig'} == {k[0] for k in K07}
    k07 = []
    for dest, run, out, post in K07:
        nd = os.path.join('08_build/runs', NEW[run], 'out', out)
        od = os.path.join('08_build/runs', run, 'out', out)
        if post == 'sed':
            q = os.path.join(workdir, 'sed-' + os.path.basename(out))
            subprocess.run([sys.executable, SED, nd, q], check=True, stdout=subprocess.DEVNULL)
            q0 = os.path.join(workdir, 'sed-old-' + os.path.basename(out))
            subprocess.run([sys.executable, SED, od, q0], check=True, stdout=subprocess.DEVNULL)
            old_ok = sha(q0) == sha(dest)
            nd = q
        else:
            old_ok = sha(od) == sha(dest)
        k07.append(dict(file=dest, run=run, output=out, post=post, old_equals_07=old_ok,
                        new_equals_07=os.path.exists(nd) and sha(nd) == sha(dest)))
    # driverServer routines against the original dispatch table
    tab = dispatch_table()
    active = sorted(i for i, v in tab.items() if v)
    ds = os.path.join('08_build/runs', NEW[EXPECT_DIFF_RUN], 'out', 'driverServerServer.c')
    old = os.path.join('08_build/runs', EXPECT_DIFF_RUN, 'out', 'driverServerServer.c')
    def routines(p):
        t = open(p).read()
        return re.findall(r'^mig_internal\s+\w+\s+(_X\w+)', t, re.M)
    drv = dict(table_active=active, sparc_routines=routines(ds) if os.path.exists(ds) else None, i386_routines=routines(old))
    # configuration inventory
    def rd(p): return [r for r in csv.DictReader((l for l in open(p) if not l.startswith('#')), delimiter='\t')]
    X, Mt = rd('06_reconstruction/config_options.tsv'), rd('06_reconstruction/config_options-m68k.tsv')
    syms = {}
    for l in open('03_original/sparc/inventory/symbols.tsv', encoding='latin1').read().splitlines()[1:]:
        f = l.split('\t')
        syms[f[2]] = f[1]
    facts = {n: syms.get(n) for n in ('_sched_usec', '_sched_usec_elapsed', '_clock_value', '_simple_lock', '_simple_unlock',
                                       '_simple_lock_init', '_objc_registerModule', '_objc_unregisterModule', '_IFCONTROL_SETIPADDRESS')}
    inv = dict(x86=[dict(header=r['header'], macro=r['macro'], value=r['value'], status=r['status'], architecture='x86') for r in X],
               m68k=[dict(header=r['header'], macro=r['macro'], value=r['value'], status=r['status'], architecture='m68k') for r in Mt],
               sparc_symbol_facts=facts, next_candidate='SIMPLE_CLOCK',
               note='x86 and m68k statuses are not SPARC confirmations; SPARC uses the x86 generated headers unchanged')
    S = dict(tools_ok=tools['ok'], runs=len(runs), published=sum(r['published'] for r in runs),
             same_name_sets=sum(1 for r in runs if r.get('same_names')), outputs=len(rows),
             same=sum(r['same'] for r in rows), differ=sum(not r['same'] for r in rows),
             differ_expected=sum(1 for r in rows if not r['same'] and r['expected_diff']),
             differ_unexpected=sum(1 for r in rows if not r['same'] and not r['expected_diff']),
             same_in_expected_run=sum(1 for r in rows if r['same'] and r['expected_diff']),
             stderr_same=sum(r.get('stderr_same', 0) for r in runs), commands=sum(r['commands'] for r in runs),
             runin_header_same=runin['same'], k07_old_equal=sum(k['old_equals_07'] for k in k07),
             k07_new_equal=sum(k['new_equals_07'] for k in k07),
             k07_new_differ=[k['file'] for k in k07 if not k['new_equals_07']])
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(dict(plan=812, summary=S, tools=tools, runs=runs, outputs=rows, diffs=diffs, runin=runin, k07=k07, driverserver=drv,
                   config_inventory=inv, tool=dict(path='10_tools/reconstruction/m3_sparc_generated.py', sha256=sha(os.path.abspath(__file__))),
                   sed_sha256=sha(SED)), open(outj, 'w'), indent=1)
    print(json.dumps(S, indent=1))


def main():
    a = sys.argv[1:]
    if a and a[0] == 'stage':
        cmd_stage()
    elif a and a[0] == 'cmd':
        cmd_cmd(a[1])
    elif a and a[0] == 'compare':
        cmd_compare(a[1], a[2], a[3], a[4])
    else:
        raise SystemExit(__doc__)


if __name__ == '__main__':
    main()
