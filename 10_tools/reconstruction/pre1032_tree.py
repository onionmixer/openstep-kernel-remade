#!/usr/bin/env python3
"""pre1032_tree.py -- plan 1032 (D370): the restored tree for the gates and the regression of the plans before 1032.  Plan 1032 changed
machdep/sparc/pmap_srmmu.c of the SPARC overlay (four functions take a structure by value), so the plan 1030 stage cannot be made from the present
07_kernel; earlier tools pin the earlier text and stay unchanged.  This tool makes OUTDIR as pre1030_tree.py does (a symbolic link for every top-level
entry of the repository except 07_kernel and 10_tools, copies of 10_tools/reconstruction and 07_kernel) and takes plan 1032 out of the copy of
07_kernel: pmap_srmmu.c is turned back with pre1032.json (pinned hashes before and after), pmap.c, which plan 1032 added, is removed, PROVENANCE.tsv
and MODIFICATIONS.md lose the plan 1032 rows (the row of pmap_srmmu.c gets its old text), README.md loses the plan 1032 sentence.  The three
documents are checked by their pinned hashes too.  pre1030_tree.py can then be run inside OUTDIR.
  python3 10_tools/reconstruction/pre1032_tree.py OUTDIR
"""
import sys, os, json, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pre1030_tree import restore_text, restore_readme, shab      # the same rules: hunks between two pinned hashes, one sentence exactly once

TABLE = os.path.join(HERE, 'pre1032.json')
SRMMU = '07_kernel/v183.34/sparc/src/machdep/sparc/pmap_srmmu.c'
ADDED = '07_kernel/v183.34/sparc/src/machdep/sparc/pmap.c'
PROV, MODS, README = '07_kernel/PROVENANCE.tsv', '07_kernel/MODIFICATIONS.md', '07_kernel/v183.34/README.md'
TAG = 'plan 1032 (D370)'


def restore_provenance(text, old_row):
    """the row of pmap_srmmu.c gets its old text, the row of pmap.c goes; no other row has the plan 1032 tag."""
    out, seen = [], []
    for l in text.split('\n'):
        p = l.split('\t')[0]
        if TAG in l:
            assert p in (SRMMU, ADDED), p
            seen.append(p)
            if p == ADDED:
                continue
            l = old_row
        out.append(l)
    assert sorted(seen) == sorted((SRMMU, ADDED)), seen
    return '\n'.join(out)


def restore_modifications(text):
    L = text.split('\n')
    out = [l for l in L if not (l.startswith('| ') and TAG in l)]
    assert len(L) - len(out) == 2
    return '\n'.join(out)


def make(out):
    repo = os.getcwd()
    T = json.load(open(TABLE, encoding='utf-8'))
    assert not os.path.exists(out) and os.path.isfile(PROV) and T['plan'] == 1032 and list(T['files']) == [SRMMU] and T['added'] == [ADDED]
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

    def put(rel, data):
        q = os.path.join(out, rel)
        os.remove(q)
        with open(q, 'wb') as f:
            f.write(data)
        os.chmod(q, 0o644)
    rd = lambda p: open(p, encoding='utf-8', newline='').read()
    put(SRMMU, restore_text(open(SRMMU, 'rb').read(), T['files'][SRMMU]))
    os.remove(os.path.join(out, ADDED))
    docs = {PROV: restore_provenance(rd(PROV), T['provenance'][SRMMU]), MODS: restore_modifications(rd(MODS)), README: restore_readme(rd(README), T['readme_sentence'])}
    for p, t in docs.items():
        assert shab(t.encode('utf-8')) == T['documents'][p], p
        put(p, t.encode('utf-8'))
    return out


def main():
    if len(sys.argv) != 2 or sys.argv[1].startswith('-'):
        sys.exit(__doc__)
    print(make(sys.argv[1]))


if __name__ == '__main__':
    main()
