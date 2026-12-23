#!/usr/bin/env python3
"""L4 regression test of the rebuilt kernels in QEMU, host side (plan 1129).

  l4_qemu.py prep ARCH PROGRAM   make openstep42-...l4test.raw from ...l2test.raw and
                                 put PROGRAM, l4run.sh and the settings on it
  l4_qemu.py run ARCH RUNID OUT [KERNEL]
                                 boot it (--snapshot), wait for the guest's report, copy the
                                 disk as the guest left it, read the results, judge, quit;
                                 KERNEL is another kernel file on the disk (control runs)
ARCH is i386, m68k or sparc.  OUT is a new directory for the results.

The l4 disk is changed by prep, and by run before QEMU starts (conf); QEMU itself never writes
it.  Only these QMP commands are sent: send-key, screendump, query-*, human-monitor-command xp,
stop, blockdev-add, blockdev-backup, quit.  No window is opened: it would take the keyboard
focus from whoever works at this machine (sparc has a VNC socket, the others -display none).
"""
import hashlib, json, os, re, socket, struct, subprocess, sys, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, '10_tools', 'runtime'))
import installed_kernel_identity as K
IMG = os.path.join(REPO, '09_validation', 'images')
NUFS = os.path.join(REPO, '11_emulation', 'nextufs', 'nextufs')
VM = os.path.join(REPO, '11_emulation', 'scripts')
MB = 1 << 20
ARCH = {
    'i386': dict(disk='i386/openstep42-i386-hdd', kernel='/mach_kernel.l2.pic', port=47101,
                 launch=['vm-i386.sh', 'boot-nocd'], extra=['--', '-nic', 'user,model=i82557b,id=net0', '-display', 'none', '-object',
                        'filter-dump,id=fd0,netdev=net0,file=net.pcap'],
                 boot='hd()%s -v'),
    'm68k': dict(disk='m68k/openstep42-m68k-hdd', kernel='/sdmachl2', port=47102,
                 launch=['vm-m68k.sh', 'boot'], extra=['--', '-display', 'none'], boot='bsd %s'),
    'sparc': dict(disk='sparc/openstep42-sparc-ss20', kernel='/mach_kernel.l2', port=47103,
                  launch=['vm-sparc20.sh', 'boot'], extra=[], boot='%s -v', sock='sparc20'),
}
# the exact set of results; fixed before the runs
POS = ('K.file K.same F.rw1m F.sparse F.links F.dir F.attr F.truncate F.flock F.map_fd F.errors '
       'P.exit P.exec P.pipe P.signal P.itimer P.select P.many P.threads I.msg I.ool I.timeout '
       'I.process V.rw V.fault V.protect V.inherit N.pair N.unix N.udp N.tcp N.refused N.host').split()
NEG = {'X.file': (99,), 'X.exit': (99,), 'X.crash': (1010, 1011), 'X.hang': (1014,)}
# Emulator limits, not kernel results (plan 1129.6): the line that must stand there instead.
# m68k: see v_protect() in l4test.c.  i386: the driver receives in the 82557's flexible mode,
# which QEMU's eepro100.c does not implement, so nothing comes in; what the guest sends is checked.
LIMIT = {'m68k': {'V.protect': r'FAIL V\.protect status 1014 '},
         'i386': {'N.host': r'FAIL N\.host status 99 line \d+ errno 60 '}}
DRV = 'D.absent D.noif D.load D.if D.unload D.delete'.split()


def pattern(seed, n=MB):
    return bytes((i * 31 + (i >> 8) * 7 + seed) & 0xff for i in range(n))


def fnv(b):
    h = 2166136261
    for c in b:
        h = (h ^ c) * 16777619 & 0xffffffff
    return h


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(MB), b''):
            h.update(b)
    return h.hexdigest()


class Disk:
    """read files by path (read only)"""
    def __init__(self, path):
        img = K.Image(path)
        self.u = K.UFS(img, K.read_label(img))

    def ls(self, path):
        ino = K.ROOTINO
        for n in [x for x in path.split('/') if x]:
            ino = {n_: i for i, n_ in self.u.readdir(self.u.inode(ino))}[n]
        return self.u.inode(ino)

    def read(self, path):
        return self.u.read_regular(self.ls(path))[0]

    def names(self, path):
        return [n for _, n in self.u.readdir(self.ls(path))]


def mk(*a):
    r = subprocess.run([NUFS, 'mkfile'] + list(a), capture_output=True, text=True)
    assert r.returncode == 0 and not r.stderr.strip(), (a[:3], r.returncode, r.stdout[-300:], r.stderr[-300:])


def fsck(p):
    r = subprocess.run([NUFS, 'fsck', '-n', p], capture_output=True, text=True)
    lines = [x for x in r.stdout.split('\n') if x]
    assert not r.stderr.strip() and len(lines) == 8 and ' files, ' in lines[7], (r.stdout, r.stderr)
    return lines[7]


def replace(disk, path, pairs):
    t = Disk(disk).read(path).decode('latin1')
    for a, b in pairs:
        assert t.count(a) == 1, (path, a)
        t = t.replace(a, b)
    mk('--overwrite', disk, path, t)
    assert Disk(disk).read(path) == t.encode('latin1')


def prep(arch, program):
    a = ARCH[arch]
    src, dst = (os.path.join(IMG, a['disk'] + s) for s in ('.l2test.raw', '.l4test.raw'))
    assert not os.path.lexists(dst), dst
    before = sha(src)
    subprocess.run(['cp', '--sparse=always', src, dst], check=True)
    os.chmod(dst, 0o644)
    assert sha(dst) == before
    f0 = fsck(dst)
    mk('--mkdir', dst, '/private/l4')
    for path, host in (('l4test', program), ('run.sh', os.path.join(HERE, 'l4run.sh'))):
        mk('--from-file', dst, '/private/l4/' + path, host)
        mk('--chmod', dst, '/private/l4/' + path, '0755')
    mk(dst, '/private/l4/conf', 'RUNID=none\n')
    replace(dst, '/private/etc/hostconfig', [
        ('HOSTNAME=-AUTOMATIC-', 'HOSTNAME=l4test'), ('INETADDR=-AUTOMATIC-', 'INETADDR=10.0.2.15'),
        ('ROUTER=-ROUTED-', 'ROUTER=10.0.2.2'), ('IPNETMASK=-AUTOMATIC-', 'IPNETMASK=255.255.255.0'),
        ('IPBROADCAST=-AUTOMATIC-', 'IPBROADCAST=10.0.2.255'), ('TIME=-AUTOMATIC-', 'TIME=-NO-')])
    mk('--append', dst, '/private/etc/rc.local', '\nsh /private/l4/run.sh\n')
    if arch == 'i386':      # the card QEMU adds; the table is the driver's own table (with
        # QEMU's pcnet the PCnet32 driver attaches and sends, but no interrupt arrives; plan 1129.6)
        d = '/private/Drivers/i386/'
        t = Disk(dst).read(d + 'Intel82557NetworkDriver.config/Default.table').decode('latin1')
        assert t.count('"Location" = "";') == 1
        mk(dst, d + 'Intel82557NetworkDriver.config/Instance0.table',
           t.replace('"Location" = "";', '"Location" = "Dev:3 Func:0 Bus:0";'))
        replace(dst, d + 'System.config/Instance0.table', [
            ('"PS2Mouse CirrusLogicGD5434DisplayDriver"',
             '"PS2Mouse CirrusLogicGD5434DisplayDriver Intel82557NetworkDriver"')])
    f1 = fsck(dst)
    assert Disk(dst).read('/private/l4/l4test') == open(program, 'rb').read()
    assert sha(src) == before
    print(json.dumps(dict(arch=arch, source=before, program=sha(program), fsck_before=f0, fsck_after=f1), indent=1))


class Qmp:
    KEY = {' ': 'spc', '-': 'minus', '.': 'dot', '/': 'slash', '(': 'shift 9', ')': 'shift 0', '_': 'shift minus'}

    def __init__(self, path):
        self.s = socket.socket(socket.AF_UNIX)
        self.s.settimeout(30)
        self.s.connect(path)
        self.f = self.s.makefile('rwb')
        assert 'QMP' in json.loads(self.f.readline())
        self.events = []
        self('qmp_capabilities')

    def __call__(self, ex, **a):
        self.f.write((json.dumps(dict(execute=ex, arguments=a)) + '\n').encode())
        self.f.flush()
        while True:
            r = json.loads(self.f.readline())
            if 'event' in r:
                self.events.append(r)
                continue
            assert 'error' not in r, (ex, r)
            return r['return']

    def key(self, name):
        self('send-key', keys=[dict(type='qcode', data=k) for k in name.split()], **{'hold-time': 100})
        time.sleep(0.2)

    def line(self, text):
        for c in text:
            self.key(self.KEY.get(c, c))
        self.key('ret')

    def screen(self, path):
        self('screendump', filename=path, format='png')
        return hashlib.md5(open(path, 'rb').read()).hexdigest()


def server(port, runid, log, done):
    """L4DATA: take 1 MB, check it, answer 1 MB.  L4SEAL: length and digest of out.txt."""
    want, back = pattern(5), pattern(9)
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(('127.0.0.1', port))
    s.listen(4)

    def take(c, n):
        b = b''
        while len(b) < n:
            x = c.recv(min(65536, n - len(b)))
            if not x:
                break
            b += x
        return b

    def loop():
        while True:
            c, _ = s.accept()
            c.settimeout(300)
            try:
                word, rid = take(c, 64).rstrip(b'\0').decode('latin1').split()
                if word == 'L4DATA' and rid == runid:
                    ok = take(c, MB) == want
                    log.append(dict(data_ok=ok, bytes=MB if ok else None))
                    if ok:
                        c.sendall(back)
                elif word == 'L4SEAL' and rid == runid:
                    n, d = take(c, 64).rstrip(b'\0').decode('latin1').split()
                    log.append(dict(seal=[int(n), d]))
                    done.set()
                else:
                    log.append(dict(unexpected=[word, rid]))
            except Exception as e:
                log.append(dict(error=repr(e)))
            finally:
                c.close()
    threading.Thread(target=loop, daemon=True).start()


def at_prompt(arch, m, shot, t0):
    """wait for the boot program's prompt"""
    last, since = None, 0
    while time.time() - t0 < 120:
        if arch == 'i386':
            t = m('human-monitor-command', **{'command-line': 'xp /4000bx 0xb8000'})
            b = bytes(int(x, 16) for x in re.findall(r' 0x([0-9a-f]{2})\b', t))
            if len(b) == 4000 and b'boot:' in b[::2]:
                return
        else:               # the screen stays the same for a while: the ROM or boot: waits
            h = m.screen(shot)
            if h != last:
                last, since = h, time.time()
            elif time.time() - since > (4 if arch == 'sparc' else 8) and time.time() - t0 > (9 if arch == 'sparc' else 20):
                return
        time.sleep(0.3)
    raise SystemExit('no boot prompt')


def export(m, disk, out):
    """the stopped guest's disk (overlay merged) as a new raw file.  Not drive-backup: it hands
    the overlay's BDRV_O_TEMPORARY flag to the target, and the file is unlinked."""
    dev = [b for b in m('query-block') if b.get('inserted') and
           disk in (b['inserted']['file'], b['inserted'].get('backing_file'))]
    assert len(dev) == 1, dev
    size = os.path.getsize(disk)
    with open(out, 'xb') as f:
        f.truncate(size)
    m('blockdev-add', **{'node-name': 'l4out', 'driver': 'raw', 'discard': 'unmap', 'detect-zeroes': 'unmap',
                         'file': dict(driver='file', filename=out, discard='unmap')})
    m('blockdev-backup', **{'device': dev[0]['device'], 'target': 'l4out', 'sync': 'full', 'job-id': 'l4'})
    t0 = time.time()
    while time.time() - t0 < 600:
        for e in m.events:
            if e['event'].startswith('BLOCK_JOB_') and e['data'].get('device') == 'l4':
                if e['event'] in ('BLOCK_JOB_COMPLETED', 'BLOCK_JOB_CANCELLED', 'BLOCK_JOB_ERROR'):
                    assert e['event'] == 'BLOCK_JOB_COMPLETED' and 'error' not in e['data'], e
                    assert e['data']['offset'] == e['data']['len'], e
                    return
        m('query-status')
        time.sleep(0.5)
    raise SystemExit('backup did not end')


def asked(pcap):
    """number of ARP requests for 10.0.2.2 that the guest sent"""
    b, i, n = open(pcap, 'rb').read(), 24, 0
    while i + 16 <= len(b):
        c = int.from_bytes(b[i + 8:i + 12], 'little')
        p = b[i + 16:i + 16 + c]
        n += p[6:12] == bytes.fromhex('525400123456') and p[12:14] == b'\x08\x06' and p[20:22] == b'\0\1' and \
            p[28:32] == bytes((10, 0, 2, 15)) and p[38:42] == bytes((10, 0, 2, 2))
        i += 16 + c
    return n


def judge(arch, runid, text, seal, log, patt, sent=0):
    """list of problems; empty when the run passes"""
    bad = []
    lines = [x for x in text.split('\n') if x and not x.startswith('#')]
    if lines[:1] != ['RUN ' + runid] or lines[-1:] != ['COMPLETE ' + runid]:
        bad.append('run id')
    if [len(text), '%08x' % fnv(text.encode('latin1'))] != seal:
        bad.append('digest of out.txt differs from the guest report')
    if lines.count('NEG') != 1 or lines.count('DRV') != 1:
        return bad + ['sections']
    i, j = lines.index('NEG'), lines.index('DRV')
    pos, neg, drv = lines[1:i], lines[i + 1:j], lines[j + 1:-1]
    n, lim = len(POS) - 2, LIMIT.get(arch, {})
    want = [lim.get(x, 'PASS ' + re.escape(x)) for x in POS] + ['END %d %d %d' % (n, n - len(lim), len(lim))]
    if len(pos) != len(want) or not all(re.fullmatch(w, x) for w, x in zip(want, pos)):
        bad.append(dict(positive=[x for x in pos if not x.startswith('PASS ')],
                        missing=[x for x in POS if 'PASS ' + x not in pos]))
    got = [re.match(r'FAIL (\S+) status (\d+)', x) for x in neg[:-1]]
    if neg[-1:] != ['END 4 0 4'] or not all(got) or [g.group(1) for g in got] != list(NEG) or \
            not all(int(g.group(2)) in NEG[g.group(1)] for g in got):
        bad.append(dict(negative=neg))
    if drv != ['PASS ' + x for x in DRV]:
        bad.append(dict(driver=drv))
    if 'N.host' in lim:
        if log or sent < 1:
            bad.append(dict(host=log, sent=sent))
    elif [x for x in log if 'seal' not in x] != [dict(data_ok=True, bytes=MB)]:
        bad.append(dict(host=log))
    if patt != pattern(1):
        bad.append('pattern.bin on the disk')
    return bad


def run(arch, runid, out, kernel=None):
    a = dict(ARCH[arch])
    a['kernel'] = kernel or a['kernel']
    a['extra'] = [x.replace('file=net.pcap', 'file=' + os.path.join(os.path.abspath(out), 'net.pcap')) for x in a['extra']]
    assert re.fullmatch(r'[a-z0-9-]{4,24}', runid)
    out = os.path.abspath(out)
    os.makedirs(out)
    disk = os.path.join(IMG, a['disk'] + '.l4test.raw')
    mk('--overwrite', disk, '/private/l4/conf', 'RUNID=%s\nHOST=10.0.2.2\nPORT=%d\nKERNEL=%s\n' % (runid, a['port'], a['kernel']))
    ksha = hashlib.sha256(Disk(disk).read(a['kernel'])).hexdigest()
    before = sha(disk)
    log, done = [], threading.Event()
    server(a['port'], runid, log, done)
    cmd = ['bash', os.path.join(VM, a['launch'][0]), a['launch'][1], '--disk', disk, '--snapshot']
    if arch == 'sparc':
        cmd += ['--vnc', '/tmp/kr-sparc20-vnc.sock']
    tmp = os.path.join(out, 'tmp')
    os.mkdir(tmp)
    q = subprocess.Popen(cmd + a['extra'], stdin=subprocess.PIPE, stdout=open(os.path.join(out, 'qemu.log'), 'x'),
                         stderr=subprocess.STDOUT, env=dict(os.environ, TMPDIR=tmp), start_new_session=True)
    m, t0 = None, time.time()
    while m is None:
        assert q.poll() is None and time.time() - t0 < 60, 'QEMU did not start'
        try:
            m = Qmp('/tmp/kr-%s-qmp.sock' % a.get('sock', arch))
        except (OSError, AssertionError, ValueError):
            time.sleep(0.2)
    image = os.path.join(out, 'guest.raw')
    notes = []
    try:
        at_prompt(arch, m, os.path.join(out, 'prompt.png'), t0)
        m.screen(os.path.join(out, 'prompt.png'))
        m.line(a['boot'] % a['kernel'][1:])
        t1, last, press = time.time(), None, 30
        while not done.wait(5) and time.time() - t1 < 480 and q.poll() is None:
            p = os.path.join(out, 's%04d.png' % (time.time() - t1))
            h = m.screen(p)
            if h == last:
                os.unlink(p)
            elif arch == 'i386' and struct.unpack('>2I', open(p, 'rb').read()[16:24]) == (800, 600):
                notes.append('login window')    # rc.local has ended; the report cannot arrive
                break
            last = h
            if arch != 'm68k' and press <= 150 and time.time() - t1 > press:
                notes.append('key c at %d s' % (time.time() - t1))  # NetInfo waits for a parent:
                m.key('c')                                         # c goes on without one
                press += 20
        notes.append('report %s at %d s' % (done.is_set(), time.time() - t1))
        assert q.poll() is None, 'QEMU ended'
        time.sleep(15)      # the guest's sync; sleep 3; sync
        m.screen(os.path.join(out, 'end.png'))
        m('stop')
        assert m('query-status')['status'] == 'paused'
        export(m, disk, image)
    finally:
        try:
            m('quit')
        except Exception:
            pass
        try:
            q.wait(30)
        except subprocess.TimeoutExpired:
            q.terminate()
            q.wait(30)
    g, text = Disk(image), ''
    for n in g.names('/private/l4'):
        if n.endswith('.txt'):
            b = g.read('/private/l4/' + n)
            with open(os.path.join(out, n), 'xb') as f:
                f.write(b)
            if n == 'out.txt':
                text = b.decode('latin1')
    try:
        patt = g.read('/private/l4/work/pattern.bin')
    except Exception as e:
        patt = repr(e)
    seal = [x['seal'] for x in log if 'seal' in x]
    if 'N.host' in LIMIT.get(arch, {}):         # no report over the network: the guest's own copy
        s = re.match(r'SEAL (\S+) (\d+) ([0-9a-f]{8})\n', g.read('/private/l4/seal.txt').decode('latin1'))
        seal = [[int(s.group(2)), s.group(3)]] if s and s.group(1) == runid else []
    sent = asked(os.path.join(out, 'net.pcap')) if arch == 'i386' else None
    bad = judge(arch, runid, text, seal[0] if len(seal) == 1 else None, log, patt, sent or 0)
    if sha(disk) != before:
        bad.append('the l4 disk changed')
    r = dict(arch=arch, runid=runid, kernel=a['kernel'], kernel_sha256=ksha, l4_disk=before, host=log, arp_requests_sent=sent, notes=notes,
             out_sha256=hashlib.sha256(text.encode('latin1')).hexdigest(), emulator_limits=sorted(LIMIT.get(arch, {})), problems=bad, result='FAIL' if bad else 'PASS')
    with open(os.path.join(out, 'result.json'), 'x') as f:
        json.dump(r, f, indent=1)
    os.unlink(image)
    os.rmdir(tmp)
    print(json.dumps(r, indent=1))
    return bool(bad)


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == 'prep' and sys.argv[2] in ARCH:
        prep(sys.argv[2], sys.argv[3])
    elif len(sys.argv) in (5, 6) and sys.argv[1] == 'run' and sys.argv[2] in ARCH:
        sys.exit(run(*sys.argv[2:]))
    else:
        sys.exit(__doc__)
