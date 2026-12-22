#!/usr/bin/env python3
"""pre1069_tree.py -- plan 1069 (D398): the restored tree for the gates and the regression of the plans before 1069.  Plan 1069 added three files under
07 src/driverkit/libDriver/sparc and rows to PROVENANCE.tsv and MODIFICATIONS.md.  This tool makes OUTDIR as pre1062_tree.py does (symbolic links,
copies of 10_tools/reconstruction and 07_kernel), puts the two documents back (each checked by its pinned hash, pre1069.json) and removes the three
files with their directory.  pre1062_tree.py can then be run inside OUTDIR.
  python3 10_tools/reconstruction/pre1069_tree.py OUTDIR
"""
import sys, os, json, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pre1030_tree import shab
from pre1062_tree import undo

TABLE = os.path.join(HERE, 'pre1069.json')
PROV, MODS = '07_kernel/PROVENANCE.tsv', '07_kernel/MODIFICATIONS.md'


def make(out):
    repo = os.getcwd()
    T = json.load(open(TABLE, encoding='utf-8'))
    pairs = {PROV: [(r + '\n', '') for r in T['provenance_rows']], MODS: [(r + '\n', '') for r in T['modifications_rows']]}
    assert not os.path.exists(out) and os.path.isfile(PROV) and T['plan'] == 1069 and sorted(T['documents']) == sorted(pairs) and len(T['files']) == 3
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
    for p in T['files']:
        os.remove(os.path.join(out, p))
    os.rmdir(os.path.dirname(os.path.join(out, T['files'][0])))                                           # the directory is new with plan 1069
    return out


def main():
    if len(sys.argv) != 2 or sys.argv[1].startswith('-'):
        sys.exit(__doc__)
    print(make(sys.argv[1]))


if __name__ == '__main__':
    main()
