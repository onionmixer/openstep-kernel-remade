#!/usr/bin/env python3
"""pre1020_tree.py -- plan 1020 (D358): the restored tree for the gates and the regression of the plans before 1020.  Plan 1020 changed the
comments of 23 files of 07_kernel and replaced dihelp.c by dihelp.s; earlier tools pin the earlier texts and stay unchanged.  This tool makes
OUTDIR with a symbolic link for every top-level entry of the repository except 07_kernel and 10_tools, a copy of 10_tools/reconstruction (the
other 10_tools entries are links) so that no tool resolves back into the real tree, and a copy of 07_kernel in which the 23 files are turned back with pre1020.json (pinned hashes before and after), dihelp.s is removed, dihelp.c comes from its frozen probe stage (not in the
repository), and PROVENANCE.tsv and MODIFICATIONS.md lose the plan 1020 rows (changed rows get their old text).  Run earlier tools with
OUTDIR as the current directory and through OUTDIR/10_tools.  Their outputs go through the links into the real tree.
  python3 10_tools/reconstruction/pre1020_tree.py OUTDIR
"""
import sys, os, json, hashlib, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE, 'pre1020.json')
DIHELP_C = '07_kernel/v183.34/sparc/src/machdep/i386/libc/dihelp.c'
DIHELP_S = '07_kernel/v183.34/sparc/src/machdep/i386/libc/dihelp.s'
DIHELP_FROZEN = ('08_build/runs/tools/m4p938-p06-stage/src/machdep/i386/libc/dihelp.c', '776a1bcd88beda99588dbd4b218520cfc562bb5d98114d5a0d985923764ca8bd')
PROV, MODS = '07_kernel/PROVENANCE.tsv', '07_kernel/MODIFICATIONS.md'
TAG = 'plan 1020 (D358)'


def shab(b):
    return hashlib.sha256(b).hexdigest()


def restore_text(new, e):
    """the old text of one file; new and old bytes are checked against the pinned hashes."""
    assert shab(new) == e['post_sha256'], 'not the plan 1020 text'
    b = new.decode('latin1').split('\n')
    old = '\n'.join(b[:e['start']] + e['old'] + b[e['end']:]).encode('latin1')
    assert shab(old) == e['pre_sha256'], 'restored text differs'
    return old


def restore_provenance(text, rows):
    """rows with the plan 1020 tag: the changed ones get their old row (rows: path -> old row), the row of dihelp.s becomes that of dihelp.c."""
    out, used = [], set()
    for l in text.split('\n'):
        p = l.split('\t')[0]
        k = DIHELP_C if p == DIHELP_S else p
        if k in rows:
            assert TAG in l and k not in used, p
            used.add(k)
            l = rows[k]
        else:
            assert TAG not in l, p
        out.append(l)
    assert used == set(rows), sorted(set(rows) - used)
    return '\n'.join(out)


def restore_modifications(text):
    return '\n'.join(l for l in text.split('\n') if not (l.startswith('| ') and TAG in l))


def make(out):
    repo = os.getcwd()
    T = json.load(open(TABLE))
    assert not os.path.exists(out) and os.path.isfile('07_kernel/PROVENANCE.tsv') and len(T['files']) == 23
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
        if os.path.exists(q):
            os.remove(q)
        with open(q, 'wb') as f:
            f.write(data)
    for p, e in T['files'].items():
        put(p, restore_text(open(p, 'rb').read(), e))
    os.remove(os.path.join(out, DIHELP_S))
    d = open(DIHELP_FROZEN[0], 'rb').read()
    assert shab(d) == DIHELP_FROZEN[1] and not os.path.exists(DIHELP_C)
    put(DIHELP_C, d)
    put(PROV, restore_provenance(open(PROV, encoding='utf-8').read(), T['provenance']).encode('utf-8'))
    put(MODS, restore_modifications(open(MODS, encoding='utf-8').read()).encode('utf-8'))
    return out


def main():
    if len(sys.argv) != 2 or sys.argv[1].startswith('-'):
        sys.exit(__doc__)
    print(make(sys.argv[1]))


if __name__ == '__main__':
    main()
