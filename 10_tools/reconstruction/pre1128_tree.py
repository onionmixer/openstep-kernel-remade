#!/usr/bin/env python3
"""pre1128_tree.py -- plan 1128 (D427): the restored tree for the gates and the regression of the plans before 1128.  Plan 1128 merged pull
request 2: 44 files in 07_kernel/motorola/fpsp, 42 in 07_kernel/v183.34/m68k/generated/fpsp, 86 rows of PROVENANCE.tsv, 3 rows of
MODIFICATIONS.md and a paragraph in two README.md files.  This tool makes OUTDIR as pre1127_tree.py does, without these files and rows, each document checked by its pinned hash
(pre1128.json).  pre1127_tree.py can then be run inside OUTDIR.
  python3 10_tools/reconstruction/pre1128_tree.py OUTDIR
"""
import sys, os, json, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pre1030_tree import shab
from pre1062_tree import undo
from pre1071_tree import undo_lines

TABLE = os.path.join(HERE, 'pre1128.json')
PROV, MODS = '07_kernel/PROVENANCE.tsv', '07_kernel/MODIFICATIONS.md'


def make(out):
    repo = os.getcwd()
    T = json.load(open(TABLE, encoding='utf-8'))
    pairs = {PROV: [(r + '\n', '') for r in T['provenance_rows']] + [(n + '\n', o + '\n') for n, o in T['provenance_changed']], MODS: [(r + '\n', '') for r in T['modifications_rows']]}
    assert not os.path.exists(out) and os.path.isfile(PROV) and T['plan'] == 1128 and sorted(T['documents']) == sorted(pairs) and (len(T['files']), len(T['copied_back']), len(T['changed']), len(T['provenance_changed']), len(T['provenance_rows'])) == (86, 0, 2, 0, 86)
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
    for d in sorted({os.path.dirname(p) for p in T['files']}) + ['07_kernel/motorola']:   # plan 1128: the directories the pull request added
        os.rmdir(os.path.join(out, d))
    for h in T['copied_back']:
        with open(h['copy'], 'rb') as f:
            b = f.read()
        assert shab(b) == h['sha256'], h['copy']
        os.makedirs(os.path.dirname(os.path.join(out, h['file'])), exist_ok=True)
        with open(os.path.join(out, h['file']), 'xb') as f:
            f.write(b)
    return out


def main():
    if len(sys.argv) != 2 or sys.argv[1].startswith('-'):
        sys.exit(__doc__)
    print(make(sys.argv[1]))


if __name__ == '__main__':
    main()
