#!/usr/bin/env python3
"""pre1062_tree.py -- plan 1062 (D396): the restored tree for the gates and the regression of the plans before 1062.  Plan 1062 changed four files of
07 src/driverkit/libDriver (SPARC branches), PROVENANCE.tsv and MODIFICATIONS.md and added four local headers under nextdev_private.  This tool makes
OUTDIR as pre1055_tree.py does (symbolic links, copies of 10_tools/reconstruction and 07_kernel), puts the six files back (each checked by its pinned
hash, pre1062.json) and removes the four headers.  pre1055_tree.py can then be run inside OUTDIR.
  python3 10_tools/reconstruction/pre1062_tree.py OUTDIR
"""
import sys, os, json, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pre1030_tree import shab

TABLE = os.path.join(HERE, 'pre1062.json')
PROV, MODS = '07_kernel/PROVENANCE.tsv', '07_kernel/MODIFICATIONS.md'


def undo(text, pairs):
    for new, old in pairs:
        assert text.count(new) == 1, new[:80]
        text = text.replace(new, old)
    return text


def make(out):
    repo = os.getcwd()
    T = json.load(open(TABLE, encoding='utf-8'))
    pairs = dict(T['texts'])
    pairs[PROV] = T['provenance_rows']
    pairs[MODS] = [(r + '\n', '') for r in T['modifications_rows']]
    assert not os.path.exists(out) and os.path.isfile(PROV) and T['plan'] == 1062 and sorted(T['documents']) == sorted(pairs) and len(pairs) == 6 and len(T['headers']) == 4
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
        b = undo(open(p, encoding='latin1', newline='').read(), [(n.encode('utf-8').decode('latin1'), o.encode('utf-8').decode('latin1')) for n, o in ch] if p in (PROV, MODS) else ch).encode('latin1')
        assert shab(b) == T['documents'][p], p
        q = os.path.join(out, p)
        os.remove(q)
        with open(q, 'xb') as f:
            f.write(b)
        os.chmod(q, 0o644)
    for p in T['headers']:
        os.remove(os.path.join(out, p))
    return out


def main():
    if len(sys.argv) != 2 or sys.argv[1].startswith('-'):
        sys.exit(__doc__)
    print(make(sys.argv[1]))


if __name__ == '__main__':
    main()
