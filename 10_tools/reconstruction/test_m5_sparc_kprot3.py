#!/usr/bin/env python3
"""tests of m5_sparc_kprot3.py (plan 916): the SPARC bodies against texts written here, arm stripping, warning-line mapping, anchors,
expected stderr and the choice."""
import os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(os.path.join(HERE, '..', '..'))
import m5_sparc_kprot3 as V

with open(V.MAIN, encoding='latin1') as _f:
    MAIN = _f.read()
S01U = '''	register uid_t uid, svuid, ruid;
	register int nuid;
	struct posix_proc *px;

	ruid = u.u_ruid;
	nuid = uap->uid;
	px = get_posix_proc(u.u_procp->p_pid);
	if ((uid_t)nuid < 0) {
		u.u_error = EINVAL;
		return;
	}
	svuid = px->p_svuid;
	if (suser())
		ruid = svuid = nuid;
	else if ((uid_t)nuid != ruid && (uid_t)nuid != svuid) {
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
S01G = '''	register gid_t gid, rgid, svgid;
	register int ngid;
	struct posix_proc *px;

	rgid = u.u_rgid;
	ngid = uap->gid;
	px = get_posix_proc(u.u_procp->p_pid);
	if ((gid_t)ngid < 0) {
		u.u_error = EINVAL;
		return;
	}
	svgid = px->p_svgid;
	if (suser())
		rgid = svgid = ngid;
	else if ((gid_t)ngid != rgid && (gid_t)ngid != svgid) {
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
    b = list(S01U if k == 'u' else S01G)
    x, T = ('uid', 'uid_t') if k == 'u' else ('gid', 'gid_t')
    n, c = 'n' + x, 'c' + x
    if v == 's02':
        b[0] = b[0].replace('%s, ' % x, '', 1)
        b.remove('\t%s = %s;' % (x, n))
        b = [l.replace('u.u_%s = %s;' % (x, x), 'u.u_%s = %s;' % (x, n)) for l in b]
    if v == 's03':
        b[0] = b[0][:-1] + ', %s;' % c
        b.insert(b.index('\t%s = uap->%s;' % (n, x)) + 1, '\t%s = (%s)%s;' % (c, T, n))
        b = [l.replace('(%s)%s' % (T, n), c) if ('if (' in l) else l for l in b]
        b[b.index('\t%s = %s;' % (x, n))] = '\t%s = (%s)%s;' % (x, T, n)
    if v == 's04':
        b.remove('\tregister int %s;' % n)
        b[b.index('\t%s = uap->%s;' % (n, x))] = '\t%s = (%s)uap->%s;' % (x, T, x)
        b = [l.replace('(%s)%s' % (T, n), x) for l in b]
        b = [l.replace('= %s;' % n, '= %s;' % x) for l in b]
        b[b.index('\t%s = %s;' % (x, x))] = '\t%s = (%s)uap->%s;' % (x, T, x)
    return b


class T916(unittest.TestCase):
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
            self.assertEqual(sum(1 for l in s if l == '\tif (suser())'), 2)
            self.assertEqual(sum(1 for l in s if l == '\tif (!suser()) {'), 0)
            self.assertEqual(len(s), len(L) + len(expected(v, 'u')) - 25 + len(expected(v, 'g')) - 25)

    def test_anchor_rejection(self):
        with self.assertRaises(AssertionError):
            V.edit(MAIN.replace('\tuid = (uid_t)uap->uid;', '\tuid = (uid_t) uap->uid;', 1), 's01')
        with self.assertRaises(AssertionError):
            V.edit(MAIN, 's05')
        with self.assertRaises(AssertionError):
            V.edit(V.edit(MAIN, 's01')[0], 's01')

    def test_expected_stderr(self):
        with open(V.CTRL_ERR, 'rb') as f:
            e = f.read()
        m = V.edit(MAIN, 's01')[1]
        self.assertEqual(V.expected_stderr(e, m), e.replace(b'kern_prot.c:511:', b'kern_prot.c:%d:' % m[511]))
        with self.assertRaises(AssertionError):
            V.expected_stderr(e + b'src/src/bsd/kern/kern_prot.c:12: warning: x\n', m)

    def test_choose(self):
        self.assertEqual(V.choose({'s01': 'not supported', 's02': 'supported', 's03': 'supported', 's04': 'supported'}, True), ['s03', 's02'])
        self.assertEqual(V.choose({'s01': 'supported'}, False), [])


if __name__ == '__main__':
    unittest.main()
