#!/usr/bin/env python3
"""pre1097_tree.py -- plan 1097 (D418): the restored tree for the gates and the regression of the plans before 1097.  Plan 1097 put the missing declarations
into 13 SPARC overlay files, added the overlay header bsd/sys/vmmeter.h, and changed or added their rows in PROVENANCE.tsv and MODIFICATIONS.md.  This tool
makes OUTDIR as pre1093_tree.py does, puts the 13 files and the two documents back (each checked by its pinned hash, pre1097.json) and leaves the new header
out.  pre1093_tree.py can then be run inside OUTDIR.
  python3 10_tools/reconstruction/pre1097_tree.py OUTDIR
"""
import sys, os, json, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pre1030_tree import shab
from pre1062_tree import undo
from pre1071_tree import undo_lines

TABLE = os.path.join(HERE, 'pre1097.json')
PROV, MODS = '07_kernel/PROVENANCE.tsv', '07_kernel/MODIFICATIONS.md'


def make(out):
    repo = os.getcwd()
    T = json.load(open(TABLE, encoding='utf-8'))
    pairs = {PROV: [(r + '\n', '') for r in T['provenance_rows']] + [(n + '\n', o + '\n') for n, o in T['provenance_changed']], MODS: [(r + '\n', '') for r in T['modifications_rows']]}
    assert not os.path.exists(out) and os.path.isfile(PROV) and T['plan'] == 1097 and sorted(T['documents']) == sorted(pairs) and len(T['files']) == 1 and (len(T['changed']), len(T['provenance_changed'])) == (13, 13)
    out = os.path.abspath(out)
    os.makedirs(out)
    for n in sorted(os.listdir(repo)):
        if n not in ('07_kernel', '10_tools', '.git'):
            os.symlink(os.path.join(repo, n), os.path.join(out, n))
    os.makedirs(os.path.join(out, '10_tools'))
    for n in sorted(os.listdir('10_tools')):
        if n != 'reconstruction':
            os.symlink(os.path.join(repo, '10_tools', n), os.path.join(out, '10_tools', n))
    shutil.copytree('10_tools/reconstruction', os.path.join(out, '10_tools/reconstruction'), symlinks=True, ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copytree('07_kernel', os.path.join(out, '07_kernel'), symlinks=True)
    for p, ch in pairs.items():
        b = undo(open(p, encoding='utf-8', newline='').read(), ch).encode('utf-8')
        assert shab(b) == T['documents'][p], p
        q = os.path.join(out, p)
        os.remove(q)
        with open(q, 'xb') as f:
            f.write(b)
        os.chmod(q, 0o644)
    for h in T['changed']:
        with open(h['file'], encoding='utf-8', newline='') as f:
            a = f.read()
        b = undo_lines(a, h['lines']).encode('utf-8')
        assert (shab(a.encode('utf-8')), shab(b)) == (h['after'], h['before']), h['file']
        with open(os.path.join(out, h['file']), 'wb') as f:
            f.write(b)
    for p in T['files']:
        os.remove(os.path.join(out, p))
        if not os.listdir(os.path.dirname(os.path.join(out, p))):
            os.rmdir(os.path.dirname(os.path.join(out, p)))
    return out


def main():
    if len(sys.argv) != 2 or sys.argv[1].startswith('-'):
        sys.exit(__doc__)
    print(make(sys.argv[1]))


if __name__ == '__main__':
    main()
