#!/usr/bin/env python3
"""pre1049_tree.py -- plan 1049 (D387): the restored tree for the gates and the regression of the plans before 1049.  Plan 1049 changed no earlier file
of 07_kernel, but it added four SPARC overlay files, four rows to PROVENANCE.tsv and to MODIFICATIONS.md and a sentence to README.md, and pre1044_tree.py
checks the hashes these three documents had.  This tool makes OUTDIR as pre1044_tree.py does (a symbolic link for every top-level entry of the repository
except 07_kernel and 10_tools, copies of 10_tools/reconstruction and 07_kernel) and takes plan 1049 out of the copy of 07_kernel: the four added files,
their rows and the sentence.  The three documents are checked by their pinned hashes (pre1049.json).  pre1044_tree.py can then be run inside OUTDIR.
  python3 10_tools/reconstruction/pre1049_tree.py OUTDIR
"""
import sys, os, json, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pre1030_tree import restore_readme, shab      # the same rules: one sentence exactly once

TABLE = os.path.join(HERE, 'pre1049.json')
ADDED = ['07_kernel/v183.34/sparc/src/conf/vers.c', '07_kernel/v183.34/sparc/src/bsd/kern/init_sysent.c', '07_kernel/v183.34/sparc/src/bsd/vfs/vfs_conf.c', '07_kernel/v183.34/sparc/src/bsd/dev/sparc/conf.c']
PROV, MODS, README = '07_kernel/PROVENANCE.tsv', '07_kernel/MODIFICATIONS.md', '07_kernel/v183.34/README.md'
TAG = 'plan 1049 (D387)'


def restore_provenance(text):
    """the rows of the four added files go; no other row has the plan 1049 tag."""
    L = text.split('\n')
    gone = [l for l in L if TAG in l or l.split('\t')[0] in ADDED]
    assert sorted(l.split('\t')[0] for l in gone) == sorted(ADDED) and all(TAG in l for l in gone), [l[:80] for l in gone]
    return '\n'.join(l for l in L if l not in gone)


def restore_modifications(text):
    L = text.split('\n')
    gone = [l for l in L if l.startswith('| ') and TAG in l]
    assert len(gone) == 4 and all(sum('`%s`' % p[len('07_kernel/'):] in l for l in gone) == 1 for p in ADDED)
    return '\n'.join(l for l in L if l not in gone)


def make(out):
    repo = os.getcwd()
    T = json.load(open(TABLE, encoding='utf-8'))
    assert not os.path.exists(out) and os.path.isfile(PROV) and T['plan'] == 1049 and T['added'] == ADDED and sorted(T['documents']) == sorted((PROV, MODS, README))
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
    for p in ADDED:
        os.remove(os.path.join(out, p))
    os.rmdir(os.path.join(out, '07_kernel/v183.34/sparc/src/conf'))      # plan 1049: the directory is new with vers.c
    rd = lambda p: open(p, encoding='utf-8', newline='').read()
    docs = {PROV: restore_provenance(rd(PROV)), MODS: restore_modifications(rd(MODS)), README: restore_readme(rd(README), T['readme_sentence'])}
    for p, t in docs.items():
        assert shab(t.encode('utf-8')) == T['documents'][p], p
        q = os.path.join(out, p)
        os.remove(q)
        with open(q, 'xb') as f:
            f.write(t.encode('utf-8'))
        os.chmod(q, 0o644)
    return out


def main():
    if len(sys.argv) != 2 or sys.argv[1].startswith('-'):
        sys.exit(__doc__)
    print(make(sys.argv[1]))


if __name__ == '__main__':
    main()
