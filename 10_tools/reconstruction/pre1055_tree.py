#!/usr/bin/env python3
"""pre1055_tree.py -- plan 1055 (D393): the restored tree for the gates and the regression of the plans before 1055.  Plan 1055 changed the four
callbacks of the 07 main file src/driverkit/libDriver/Kernel/IONetwork.m, its row in PROVENANCE.tsv and added a row to MODIFICATIONS.md.  This tool
makes OUTDIR as pre1049_tree.py does (symbolic links, copies of 10_tools/reconstruction and 07_kernel) and puts the three files back; each is checked by
its pinned hash (pre1055.json).  pre1049_tree.py can then be run inside OUTDIR.
  python3 10_tools/reconstruction/pre1055_tree.py OUTDIR
"""
import sys, os, json, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pre1030_tree import shab

TABLE = os.path.join(HERE, 'pre1055.json')
NET, PROV, MODS = '07_kernel/src/driverkit/libDriver/Kernel/IONetwork.m', '07_kernel/PROVENANCE.tsv', '07_kernel/MODIFICATIONS.md'


def once(text, new, old):
    assert text.count(new) == 1, new[:80]
    return text.replace(new, old)


def restore_net(text, calls):
    for call, other in calls:
        text = once(text, '\tif (!device)\n\t\treturn %s;\n\treturn %s;\n' % (other, call), '\tif (device)\n\t\treturn %s;\n\treturn %s;\n' % (call, other))
    return text


def make(out):
    repo = os.getcwd()
    T = json.load(open(TABLE, encoding='utf-8'))
    assert not os.path.exists(out) and os.path.isfile(PROV) and T['plan'] == 1055 and sorted(T['documents']) == sorted((NET, PROV, MODS))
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
    rd = lambda p: open(p, encoding='utf-8', newline='').read()
    docs = {NET: restore_net(rd(NET), T['callbacks']), PROV: once(rd(PROV), T['provenance_row']['new'], T['provenance_row']['old']),
            MODS: once(rd(MODS), T['modifications_row'] + '\n', '')}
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
