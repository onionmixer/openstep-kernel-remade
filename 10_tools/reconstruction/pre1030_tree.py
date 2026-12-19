#!/usr/bin/env python3
"""pre1030_tree.py -- plan 1030 (D368): the restored tree for the gates and the regression of the plans before 1030.  Plan 1030 changed
machdep/sparc/pmap.h of the SPARC overlay (struct pmap completed), so the earlier stages cannot be made from the present 07_kernel; earlier tools
pin the earlier text and stay unchanged.  This tool makes OUTDIR as pre1020_tree.py does (a symbolic link for every top-level entry of the repository
except 07_kernel and 10_tools, copies of 10_tools/reconstruction and 07_kernel) and takes plan 1030 out of the copy of 07_kernel: pmap.h is turned
back with pre1030.json (pinned hashes before and after), the two files that plan 1030 added are removed, PROVENANCE.tsv and MODIFICATIONS.md lose the
plan 1030 rows (the row of pmap.h gets its old text), README.md loses the plan 1030 sentence.  pre1020_tree.py can then be run inside OUTDIR.
  python3 10_tools/reconstruction/pre1030_tree.py OUTDIR
"""
import sys, os, json, hashlib, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
TABLE = os.path.join(HERE, 'pre1030.json')
PMAP = '07_kernel/v183.34/sparc/src/machdep/sparc/pmap.h'
PROV, MODS, README = '07_kernel/PROVENANCE.tsv', '07_kernel/MODIFICATIONS.md', '07_kernel/v183.34/README.md'
TAG = 'plan 1030 (D368)'


def shab(b):
    return hashlib.sha256(b).hexdigest()


def restore_text(new, e):
    """the old text of a file: e['hunks'] = [[first line, end line, old lines]] in the new text, from 0; new and old bytes are checked by hash."""
    assert shab(new) == e['post_sha256'], 'not the plan 1030 text'
    b, out, at = new.decode('latin1').split('\n'), [], 0
    for start, end, old in e['hunks']:
        assert at <= start <= end <= len(b)
        out += b[at:start] + old
        at = end
    old = '\n'.join(out + b[at:]).encode('latin1')
    assert shab(old) == e['pre_sha256'], 'restored text differs'
    return old


def restore_provenance(text, old_row, added):
    """the row of pmap.h gets its old text, the rows of the added files go; no other row has the plan 1030 tag."""
    out, seen = [], []
    for l in text.split('\n'):
        p = l.split('\t')[0]
        if TAG in l:
            assert p == PMAP or p in added, p
            seen.append(p)
            if p != PMAP:
                continue
            l = old_row
        out.append(l)
    assert sorted(seen) == sorted([PMAP] + list(added)), seen
    return '\n'.join(out)


def restore_modifications(text, n):
    L = text.split('\n')
    out = [l for l in L if not (l.startswith('| ') and TAG in l)]
    assert len(L) - len(out) == n
    return '\n'.join(out)


def restore_readme(text, sentence):
    assert text.count(sentence) == 1
    return text.replace(sentence, '')


def make(out):
    repo = os.getcwd()
    T = json.load(open(TABLE, encoding='utf-8'))
    assert not os.path.exists(out) and os.path.isfile(PROV) and T['plan'] == 1030 and list(T['files']) == [PMAP] and len(T['added']) == 2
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
    put(PMAP, restore_text(open(PMAP, 'rb').read(), T['files'][PMAP]))
    for p in T['added']:
        os.remove(os.path.join(out, p))
    put(PROV, restore_provenance(rd(PROV), T['provenance'][PMAP], T['added']).encode('utf-8'))
    put(MODS, restore_modifications(rd(MODS), 3).encode('utf-8'))
    put(README, restore_readme(rd(README), T['readme_sentence']).encode('utf-8'))
    return out


def main():
    if len(sys.argv) != 2 or sys.argv[1].startswith('-'):
        sys.exit(__doc__)
    print(make(sys.argv[1]))


if __name__ == '__main__':
    main()
