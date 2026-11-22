#!/usr/bin/env python3
"""synthetic test of m5_sparc_mloader.py (plan 903)."""
import os, sys, copy, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_sparc_mloader as U
import m5_sparc_probe3 as R
import m5_sparc_probe as P

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')


class T(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(HERE, U.MAIN), encoding='latin1') as f:
            self.m = f.read()
        self.L = self.m.split('\n')

    def expected(self, vid):                                         # typed here, independent of the tool's lists
        L = list(self.L)
        fat = 'LOAD_SUCCESS' if vid in ('d01', 'd03') else 'error'
        tail = ['\t\t*mach_header = header.mach_header;', '\t\t*file_offset = fat_arch.offset;', '\t\t*macho_size = fat_arch.size;',
                '\t\t*vpp = vp;', '\t\treturn(%s);' % fat, '\t} else {', '\t\t*mach_header = header.mach_header;', '\t\t*file_offset = 0;',
                '\t\t*macho_size = vp->vm_info->vnode_size;', '\t\t*vpp = vp;', '\t\treturn(error);', '\t}']
        L[767:778] = tail
        if vid == 'd04':
            L[755:758] = ['\t\terror = vn_rdwr(UIO_READ, vp, (caddr_t)&header,', '\t\t    sizeof(header.mach_header), fat_arch.offset,',
                          '\t\t    UIO_SYSSPACE, IO_UNIT, (int *)0);', '\t\tif (error) {']
        if vid == 'd03':
            L[718] = '\tint\t\t\terror = 0;'
        else:
            L[724:724] = ['\terror = LOAD_SUCCESS;']
        return '\n'.join(L)

    def test_variants(self):
        self.assertEqual(list(U.VARIANTS903), ['d00', 'd01', 'd02', 'd03', 'd04'])
        self.assertEqual(U.check_text(self.m, 'd00'), self.m)
        for vid, n, bad in (('d01', 785, 782), ('d02', 785, 782), ('d03', 784, 781), ('d04', 786, 783)):
            for arch in R.ARCHS:
                t = U.check_text(self.m, vid, arch)
                self.assertEqual(t, self.expected(vid), (vid, arch))
                N = t.split('\n')
                self.assertEqual((len(N) - 1, N[bad - 1]), (n, 'bad:'))
                self.assertEqual(N.count('\t*vpp = vp;'), 0)
                self.assertEqual(N.count('\t\t*vpp = vp;'), 2)
        self.assertNotEqual(U.check_text(self.m, 'd01'), U.check_text(self.m, 'd02'))

    def test_rejects(self):
        J = '\n'.join
        L = self.L
        for bad in (J(L[:776] + ['\t*vpp  = vp;'] + L[777:]), J(L[:724] + ['\terror = LOAD_SUCCESS;'] + L[724:]), self.m + '\n',
                    J(L[:718] + ['\tint\t\terror;'] + L[719:])):
            with self.assertRaises(AssertionError):
                U.check_text(bad, 'd01')
        moved = J(L[:700] + [''] + L[700:-2] + L[-1:])                   # same text shifted one line: the block line check fails
        with self.assertRaises(AssertionError):
            P.apply_edits(moved, U.VARIANTS903['d01'][1], 'sparc')

    def test_install_isolation(self):
        before = {k: copy.deepcopy(v) for k, v in R.CONF.items() if k != 903}
        cm, rr, bs, prev = dict(R.CMDS), dict(R.REFRUN), dict(R.BASE), (R.PLAN, R.VARIANTS, R.SRC, R.CTRL)
        try:
            p = U.install()
            self.assertEqual(p, prev[0])
            self.assertEqual((R.PLAN, R.SRC, R.CTRL), (903, U.ML, 'd00'))
            self.assertIs(R.VARIANTS, U.VARIANTS903)
            self.assertEqual(U.install(), 903)                          # a second install is the same object
            self.assertEqual(R.rid('x86', 'd02'), 'm5p903-x86-d02')
            self.assertEqual(R.outname('d00', ['-o', 'stage/L2_185__mach_loader.o']), 'p903_d00__L2_185__mach_loader.o')
            self.assertEqual(R.manifest(), os.path.join(R.TOOLS, 'm5p903-stage.manifest.json'))
            self.assertEqual(R.base_of('m68k'), '08_build/runs/tools/m4p848-stage')
            self.assertEqual(R.ref_of('sparc', ['-o', 'x']), '08_build/runs/m3p832-cc/out/V832__L2_185__mach_loader.o')
            self.assertEqual(R.ref_of('x86', ['-o', 'stage/L2_185__mach_loader.o']), '08_build/runs/s6ln-g1a/out/L2_185__mach_loader.o')
            other = dict(U.CONF903)
            R.CONF[903] = other
            with self.assertRaises(AssertionError):
                U.install()
            R.CONF[903] = U.CONF903
        finally:
            R.set_plan(prev[0])
        self.assertEqual((R.PLAN, R.VARIANTS, R.SRC, R.CTRL), prev)
        self.assertEqual({k: v for k, v in R.CONF.items() if k != 903}, before)
        self.assertEqual((dict(R.CMDS), dict(R.REFRUN), dict(R.BASE)), (cm, rr, bs))
        self.assertIs(R.CMDS, P.CMDS)

    def rec(self, sparc_sup=True, names=True, stderr=(True, True, True), x86='preserved', m68k='preserved'):
        res = {a: dict(stderr_equal_to_control=s) for a, s in zip(R.ARCHS, stderr)}
        res['sparc'].update(supported=sparc_sup, functions_same_names=names, l1=dict(verdict='OBJECT_MATCH' if sparc_sup else 'NOT_MATCH'))
        res['x86']['verdict'], res['m68k']['verdict'] = x86, m68k
        from m5_sparc_probe2 import conclude
        c = conclude(sparc_sup, x86, m68k)
        return dict(variants={'d01': dict(results=res, conclusion=c)},
                    summary=dict(variants={'d01': dict(sparc=res['sparc']['l1']['verdict'], x86=x86, m68k=m68k, conclusion=c)}))

    def test_finalize(self):
        f = U.finalize(self.rec(), True)
        self.assertEqual((f['variants']['d01']['conclusion'], f['summary']['variants']['d01']['conclusion'], f['summary']['supported']),
                         ('shared candidate', 'shared candidate', ['d01']))
        self.assertEqual(U.finalize(self.rec(x86='conflict', m68k='changed'), True)['summary']['variants']['d01']['conclusion'],
                         'SPARC only (x86 conflict, m68k changed)')
        for r, fp in ((self.rec(stderr=(True, False, True)), True), (self.rec(), False), (self.rec(sparc_sup=False), True), (self.rec(names=False), True),
                      (self.rec(stderr=(False, True, True)), True)):
            f = U.finalize(r, fp)
            v, s = f['variants']['d01'], f['summary']['variants']['d01']
            self.assertEqual((v['results']['sparc']['supported'], v['conclusion'], s['conclusion'], s['sparc_supported'], f['summary']['supported']),
                             (False, 'not supported', 'not supported', False, []))
            self.assertEqual(v['probe3_conclusion'], r['variants']['d01']['conclusion'])
            self.assertEqual(v['results']['sparc']['probe3_supported'], r['variants']['d01']['results']['sparc']['supported'])
        r = self.rec()
        U.finalize(r, False)
        self.assertNotIn('probe3_supported', r['variants']['d01']['results']['sparc'])     # the input is not changed

    def test_guards(self):
        prev = R.PLAN
        try:
            U.install()
            fs = U.cmd_files()
            self.assertEqual(len(fs), 15)
            self.assertEqual(len(set(fs)), 15)
        finally:
            R.set_plan(prev)
        with self.assertRaises(AssertionError):
            U.cmd_compare(os.path.join(HERE, U.MAIN))                    # not a .json path
        R.set_plan(prev)

    def test_changes_904(self):                                 # plan 904
        import m5_sparc_vfs as VF
        cwd = os.getcwd()
        os.chdir(HERE)
        try:
            c = U.changes_904({})
            self.assertEqual(c, VF.changes_901())
            self.assertEqual(len(c), 18)
            self.assertFalse(any(U.KEY in x for x in c))
            with self.assertRaises(AssertionError):
                U.changes_904({U.KEY: ['NOT_MATCH', 'OBJECT_MATCH']})
        finally:
            os.chdir(cwd)

    def test_provenance_ok904(self):                            # plan 904
        ms, os_ = 'a' * 64, 'b' * 64
        good = [U.OVL_FILE, 'authored', 'D024 (x), through 07 (SHA-256 %s); D024, D027, D225' % ms, U.PROV_CITE, U.PROV_NOTICE,
                '2026-11-16 plan 904 (D225): ...; file SHA-256 %s' % os_, 'records']
        self.assertTrue(U.provenance_ok904([good], ms, os_))
        bads = [[], [good, good], [good[:6]], [good[:1] + ['nextmach+derived'] + good[2:]], [good[:2] + [good[2].replace('D225', 'D224')] + good[3:]],
                [good[:2] + [good[2].replace(', D027', '')] + good[3:]], [good[:3] + ['x'] + good[4:]], [good[:4] + [good[4] + ' '] + good[5:]],
                [good[:5] + [good[5].replace('plan 904 (D225)', 'plan 903')] + good[6:]]]
        for b in bads:
            self.assertFalse(U.provenance_ok904(b, ms, os_), b)
        self.assertFalse(U.provenance_ok904([good], 'c' * 64, os_))
        self.assertFalse(U.provenance_ok904([good], ms, 'c' * 64))

    def test_adopt_guard(self):                                 # plan 904: the record path must be new
        with self.assertRaises(AssertionError):
            U.cmd_adopt_compare(os.path.join(HERE, U.MAIN))


if __name__ == '__main__':
    unittest.main()
