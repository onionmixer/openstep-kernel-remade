#!/usr/bin/env python3
"""m7_sparc_inputs.py -- plan 1099: which files outside 07_kernel the SPARC whole-kernel build needs.

  m7_sparc_inputs.py stage BASE_STAGE BASE_RUN NEW_STAGE
      copy BASE_STAGE without the files whose origin is not 07_kernel and that no include list (cc -M) of BASE_RUN names
  m7_sparc_inputs.py compare RUN NEW_STAGE OUT.json
      the run made with NEW_STAGE against the original kernel, and the origin of every input

`cc -M` does not name everything (-imacros is left out of some lists), so a list alone is no proof that a file is not
read; a build without the file is.  Paths are relative to the repository root.
"""
import collections, hashlib, json, os, re, shutil, sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IMAGE = '03_original/sparc/binaries/mach_kernel'
SDK = '08_build/artifacts/m0p792/sdk-sparc'
SDK_FROM = 'real machine /NextDeveloper/Headers/'
OBJC_ROOT = '/private/Net/seaport/release/.sources/Sources6/mk_proj/mk-183.34/'


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def stage_name(path, cwd, run_id):
    """the stage path of one name of a cc -M list (the lists use run-relative, NFS and ABSROOT names)"""
    q = os.path.normpath(os.path.join(cwd, path))
    nfs = '/ndrv/openstep-kernel-remade/08_build/runs/%s/' % run_id
    if q.startswith(nfs):
        q = q[len(nfs):]
    if q.startswith(OBJC_ROOT):
        q = 'src/src/' + q[len(OBJC_ROOT):]
    return q[4:] if q.startswith('src/') else q


def commands(run):
    with open(os.path.join(run, 'run.cmd')) as f:
        return [l for l in f.read().split('\n') if l.startswith(('RUN ', 'RUNIN '))]


def listed(run):
    """{stage path: number of include lists that name it}"""
    c = collections.Counter()
    rid = os.path.basename(run.rstrip('/'))
    for i, l in enumerate(commands(run)):
        if ' -M ' not in l:
            continue
        with open(os.path.join(run, 'out/_log/%02d.out' % i), encoding='latin1') as f:
            t = f.read().replace('\\\n', ' ')
        assert ':' in t, (i, 'no include list')
        w = l.split()
        cwd = w[1] if w[0] == 'RUNIN' else ''
        c.update({stage_name(x, cwd, rid) for x in t.split(':', 1)[1].split()})
    return c


def outside(files):
    return [f for f in files if not f[1].startswith('07_kernel/')]


def manifest(stage):
    with open(stage.rstrip('/') + '.manifest.json') as f:
        return json.load(f)


def cmd_stage(base, run, new):
    m, use = manifest(base), listed(run)
    unknown = sorted(set(use) - {f[0] for f in m['files']})
    assert not unknown, unknown
    drop = {f[0] for f in outside(m['files']) if f[0] not in use}
    os.mkdir(new)
    keep = [f for f in m['files'] if f[0] not in drop]
    for name, origin, h in keep:
        d = os.path.join(new, name)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(os.path.join(base, name), d)
        assert sha(d) == h, name
    out = dict(plan=1099, base=os.path.relpath(base, REPO), base_manifest_sha256=sha(base.rstrip('/') + '.manifest.json'),
               base_run=os.path.basename(run.rstrip('/')), dropped=[f for f in m['files'] if f[0] in drop], files=keep)
    with open(new.rstrip('/') + '.manifest.json', 'x') as f:
        json.dump(out, f, indent=1)
    print('files', len(keep), 'dropped', len(drop))


def cmd_compare(run, new, outj):
    m = manifest(new)
    base_run = os.path.join(os.path.dirname(run.rstrip('/')), m['base_run'])
    use, L = listed(run), commands(run)
    with open(os.path.join(run, 'out/_log/status')) as f:
        st = [l.split() for l in f.read().split('\n') if l]
    with open(os.path.join(run, 'input.expected')) as f:
        hashed = {w[2][len('src/'):]: w[0] for w in (l.split(' ') for l in f.read().split('\n') if l)
                  if w[2].startswith('src/')}   # run.cmd and run.sh are in the list too
    hashed.pop('src/.krabs', None)   # written by kr_run itself
    out = outside(m['files'])
    sdk = {}
    for name, origin, h in out:
        ok = origin.startswith(SDK_FROM) and '/sparc/' in origin
        copy = os.path.join(REPO, SDK, origin[len(SDK_FROM):]) if ok else ''
        sdk[name] = dict(origin=origin, sha256=h, same_as_copy=bool(ok and os.path.isfile(copy) and sha(copy) == h),
                         lists=use.get(name, 0))
    k = os.path.join(run, 'out/k.kernel')
    r = dict(plan=1099, run=os.path.basename(run.rstrip('/')), base_run=m['base_run'],
             commands=dict(number=len(L), same_as_base=L == commands(base_run),
                           zero_in_order=([int(x[0]) for x in st] == list(range(len(L))) and all(x[1] == '0' for x in st))),
             stage=dict(files=len(m['files']), from_07=len(m['files']) - len(out), outside_07=len(out),
                        dropped=[[f[0], f[1]] for f in m['dropped']],
                        hashed_by_the_run=hashed == {f[0]: f[2] for f in m['files']}),
             outside=sdk, kernel=dict(size=os.path.getsize(k), sha256=sha(k), equal=sha(k) == sha(os.path.join(REPO, IMAGE))),
             inputs={os.path.relpath(p, REPO): sha(p) for p in
                     (os.path.join(REPO, IMAGE), k, os.path.join(run, 'run.cmd'), new.rstrip('/') + '.manifest.json')},
             tool_sha256=sha(os.path.abspath(__file__)))
    r['accepted'] = bool(r['kernel']['equal'] and r['commands']['same_as_base'] and r['commands']['zero_in_order'] and
                         r['stage']['hashed_by_the_run'] and out and
                         all(v['same_as_copy'] and v['lists'] for v in sdk.values()))
    with open(outj, 'x') as f:
        json.dump(r, f, indent=1)
        f.write('\n')
    print('accepted', r['accepted'], r['commands'], {k: v for k, v in r['stage'].items() if k != 'dropped'}, r['kernel'])
    return 0 if r['accepted'] else 1


def main(a):
    if len(a) == 4 and a[0] == 'stage':
        return cmd_stage(*a[1:])
    if len(a) == 4 and a[0] == 'compare':
        return cmd_compare(*a[1:])
    raise SystemExit(__doc__)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
