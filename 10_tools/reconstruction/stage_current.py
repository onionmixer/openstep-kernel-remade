#!/usr/bin/env python3
"""stage_current.py -- plan 1102: is a stage made of today's 07_kernel?

  stage_current.py check ARCH STAGE            ARCH: m68k or sparc
      disk = STAGE.manifest.json; every file from 07_kernel has today's text; the lookup order
      07_kernel/v183.34/ARCH, 07_kernel/v183.34/common, 07_kernel picks the file that was staged.
      Exit status 1 and one line per file when something differs.
  stage_current.py refresh ARCH STAGE NEW_STAGE
      copy STAGE to NEW_STAGE (which must not exist) with today's text for every file from 07_kernel that is older in
      STAGE; the new manifest names them.  A file that the lookup order would take from another place is an error.

The stages start from a frozen base, so a later change of a 07 file does not reach them by itself (plans 1099, 1101).
A stage that was used for a run is never changed.  A file that is new in 07_kernel is not reported unless the stage
has its path.  Paths are relative to the repository root.
"""
import hashlib, json, os, shutil, sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# stage path -> the origin that replaces the lookup order
EXCEPT = {'m68k': {'src/mon/global.h': '07_kernel/nextmach/mon/global.h'},     # plan 583 (D132)
          'sparc': {}}


def sha(p):
    with open(p, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def inspect(arch, stage):
    """manifest, and four lists: disk (differs from the manifest), gone (origin missing), old (text), order (path, staged, wanted)"""
    with open(stage + '.manifest.json') as f:
        man = json.load(f)
    want = {e[0]: e[2] for e in man['files']}
    have = {os.path.relpath(os.path.join(d, x), stage) for d, _, fs in os.walk(stage) for x in fs}
    disk = sorted(have ^ set(want)) + sorted(p for p in have & set(want) if sha(os.path.join(stage, p)) != want[p])
    gone, old, order = [], [], []
    for path, origin, h in man['files']:
        if not origin.startswith('07_kernel/'):
            continue
        if not os.path.isfile(origin):
            gone.append(path)
            continue
        if sha(origin) != h:
            old.append(path)
        wanted = EXCEPT[arch].get(path)
        if wanted is None:
            wanted = next((q for q in ('07_kernel/v183.34/%s/%s' % (arch, path), '07_kernel/v183.34/common/' + path,
                                       '07_kernel/' + path) if os.path.isfile(q)), origin)
        if wanted != origin:
            order.append((path, origin, wanted))
    return man, disk, gone, old, order


def report(disk, gone, old, order):
    for p in disk:
        print('disk differs from the manifest:', p)
    for p in gone:
        print('origin is gone:', p)
    for p in old:
        print('older than 07_kernel:', p)
    for p, a, b in order:
        print('lookup order: %s staged from %s, wanted %s' % (p, a, b))


def check(arch, stage):
    man, disk, gone, old, order = inspect(arch, stage)
    report(disk, gone, old, order)
    n = len(disk) + len(gone) + len(old) + len(order)
    print('stage %s: %d files, %d not current' % (stage, len(man['files']), n))
    return 1 if n else 0


def refresh(arch, stage, new):
    if os.path.lexists(new) or os.path.lexists(new + '.manifest.json'):
        sys.exit('exists: ' + new)
    man, disk, gone, old, order = inspect(arch, stage)
    if disk or gone or order:
        report(disk, gone, [], order)
        sys.exit('not refreshed: only an older text can be replaced')
    shutil.copytree(stage, new)
    rows = {e[0]: e for e in man['files']}
    man['refreshed'] = dict(plan=1102, source=stage, source_manifest_sha256=sha(stage + '.manifest.json'),
                            files=[dict(path=p, old_sha256=rows[p][2]) for p in old])
    for p in old:
        q = os.path.join(new, p)
        os.chmod(q, 0o644)
        shutil.copyfile(rows[p][1], q)
        rows[p][2] = sha(q)
    with open(new + '.manifest.json', 'x') as f:
        json.dump(man, f, indent=1)
    print('refreshed %d files: %s' % (len(old), ' '.join(old)))
    return check(arch, new)


def main(a):
    os.chdir(REPO)
    if len(a) == 3 and a[0] == 'check' and a[1] in EXCEPT:
        return check(a[1], a[2].rstrip('/'))
    if len(a) == 4 and a[0] == 'refresh' and a[1] in EXCEPT:
        return refresh(a[1], a[2].rstrip('/'), a[3].rstrip('/'))
    sys.exit(__doc__)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
