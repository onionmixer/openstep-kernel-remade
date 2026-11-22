#!/usr/bin/env python3
"""tests of m5_sparc_kprot4.py (plan 917): the SPARC bodies against texts written here, arm stripping, warning-line mapping, anchors,
expected stderr and the choice."""
import os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(os.path.join(HERE, '..', '..'))
import m5_sparc_kprot4 as V

with open(V.MAIN, encoding='latin1') as _f:
    MAIN = _f.read()
U01U = '''	register uid_t uid, svuid, ruid;
	register int nuid;
	struct posix_proc *px;

	ruid = u.u_ruid;
	nuid = uap->uid;
	uid = (uid_t)nuid;
	px = get_posix_proc(u.u_procp->p_pid);
	if (uid < 0) {
		u.u_error = EINVAL;
		return;
	}
	svuid = px->p_svuid;
	if (suser())
		ruid = svuid = nuid;
	else if (uid != ruid && uid != svuid) {
		u.u_error = EPERM;
		return;
	}
	uid = nuid;
	u.u_error = 0;
	u_cred_lock();
	u.u_cred = crcopy(u.u_cred);
	u.u_ruid = px->p_ruid = ruid;	/* plan 212.1: variant s1 (s5p186-v1) */
	u.u_procp->p_uid = u.u_uid = uid;
	u_cred_unlock();
	px->p_svuid = svuid;'''.split('\n')
U01G = '''	register gid_t gid, rgid, svgid;
	register int ngid;
	struct posix_proc *px;

	rgid = u.u_rgid;
	ngid = uap->gid;
	gid = (gid_t)ngid;
	px = get_posix_proc(u.u_procp->p_pid);
	if (gid < 0) {
		u.u_error = EINVAL;
		return;
	}
	svgid = px->p_svgid;
	if (suser())
		rgid = svgid = ngid;
	else if (gid != rgid && gid != svgid) {
		u.u_error = EPERM;
		return;
	}
	gid = ngid;
	u.u_error = 0;
	u_cred_lock();
	u.u_cred = crcopy(u.u_cred);
	u.u_rgid = rgid;
	u.u_gid = gid;
	u_cred_unlock();
	px->p_svgid = svgid;'''.split('\n')


def expected(v, k):
    b = list(U01U if k == 'u' else U01G)
    x, T, r, s = ('uid', 'uid_t', 'ruid', 'svuid') if k == 'u' else ('gid', 'gid_t', 'rgid', 'svgid')
    n = 'n' + x
    early = '\t%s = (%s)%s;' % (x, T, n)
    if v == 'u02':
        b.remove(early)
        b.insert(b.index('\tpx = get_posix_proc(u.u_procp->p_pid);') + 1, early)
    if v == 'u03':
        b[b.index('\t%s = %s;' % (x, n))] = early
    if v == 'u04':
        b[b.index('\t\t%s = %s = %s;' % (r, s, n))] = '\t\t%s = %s = %s;' % (r, s, x)
    if v == 'u05':
        a = b.index('\tif (suser())')
        b[a:a + 6] = ['\tif (!suser()) {', '\t\tif (%s != %s && %s != %s) {' % (x, r, x, s), '\t\t\tu.u_error = EPERM;', '\t\t\treturn;', '\t\t}', '\t} else',
                      '\t\t%s = %s = %s;' % (r, s, n)]
    return b


class T917(unittest.TestCase):
    def test_bodies(self):
        L = MAIN.split('\n')
        for v in V.VIDS:
            self.assertEqual(V.body('u', v, L[266:291]), expected(v, 'u'), v)
            self.assertEqual(V.body('g', v, L[299:324]), expected(v, 'g'), v)

    def test_edit_and_strip(self):
        L = MAIN.split('\n')
        for v in V.VIDS:
            t, m = V.edit(MAIN, v)
            N = t.split('\n')
            self.assertEqual(V.strip_arms(t, 'sparc', V.TAG)[0], MAIN)
            self.assertEqual(sum(1 for l in N if V.TAG in l), 6)
            self.assertEqual(N[m[511] - 1], L[510])
            self.assertEqual(N[:266], L[:266])
            self.assertEqual(N[266], V.IF)
            self.assertEqual(N[267:267 + len(expected(v, 'u'))], expected(v, 'u'))
            s = V.sparc_view(t)
            self.assertEqual(sum(1 for l in s if l == '\tif (suser())'), 0 if v == 'u05' else 2)
            self.assertEqual(sum(1 for l in s if l == '\tif (!suser()) {'), 2 if v == 'u05' else 0)
            self.assertEqual(len(s), len(L) + len(expected(v, 'u')) - 25 + len(expected(v, 'g')) - 25)

    def test_anchor_rejection(self):
        with self.assertRaises(AssertionError):
            V.edit(MAIN.replace('\tuid = (uid_t)uap->uid;', '\tuid = (uid_t) uap->uid;', 1), 'u01')
        with self.assertRaises(AssertionError):
            V.edit(MAIN, 'u06')
        with self.assertRaises(AssertionError):
            V.edit(V.edit(MAIN, 'u01')[0], 'u01')

    def test_expected_stderr(self):
        with open(V.CTRL_ERR, 'rb') as f:
            e = f.read()
        m = V.edit(MAIN, 'u01')[1]
        self.assertEqual(V.expected_stderr(e, m), e.replace(b'kern_prot.c:511:', b'kern_prot.c:%d:' % m[511]))
        with self.assertRaises(AssertionError):
            V.expected_stderr(e + b'src/src/bsd/kern/kern_prot.c:12: warning: x\n', m)

    def test_choose(self):
        self.assertEqual(V.choose({'u01': 'not supported', 'u02': 'supported', 'u03': 'supported', 'u04': 'supported', 'u05': 'supported'}, True), ['u02', 'u05', 'u03'])
        self.assertEqual(V.choose({'u01': 'supported'}, False), [])


if __name__ == '__main__':
    unittest.main()
