/*
 * l4test.c -- L4 regression test, guest side (plan 1129).
 * Written for this project; runs as an ordinary root program under the
 * kernel being tested.  C89 plus the OPENSTEP 4.2 headers, cc-744.13.
 *
 * l4test -r RUNID [-h HOST PORT]	run every test
 * l4test -neg -r RUNID		run the tests that must fail
 * l4test -seal FILE -r RUNID [-h HOST PORT]
 *	fsync FILE, print its length and FNV-1a digest, report them to HOST
 *
 * One line per test: "PASS name" or "FAIL name line L errno E detail",
 * then "END count passed failed".  Every test runs in its own child with
 * an alarm, so a crash or a hang is one FAIL line.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <libc.h>
#include <sys/types.h>
#include <sys/param.h>
#include <sys/file.h>
#include <sys/stat.h>
#include <sys/dir.h>
#include <sys/time.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <signal.h>
#include <mach/mach.h>
#include <mach/cthreads.h>
#include <mach/task_special_ports.h>

#define MB	(1024 * 1024)
#define K256	(256 * 1024)
#define DIRNAME	"/private/l4/work"

extern int getppid(void);

static char *self, *runid = "none", *host;
static int port, failline, failerrno;
static char detail[80];

#define CHK(c)	do { if (!(c)) { failerrno = errno; failline = __LINE__; \
			return 1; } } while (0)
#define CHKR(e)	do { int r_ = (int)(e); if (r_ != 0) { failerrno = errno; \
			failline = __LINE__; sprintf(detail, "ret %d", r_); \
			return 1; } } while (0)

/* the byte pattern; the host side computes the same one */
static int
pat(i, seed)
	int i, seed;
{
	return (i * 31 + (i >> 8) * 7 + seed) & 0xff;
}

static void
fill(p, off, n, seed)
	char *p;
	int off, n, seed;
{
	int i;

	for (i = 0; i < n; i++)
		p[i] = pat(off + i, seed);
}

static int
same(p, off, n, seed)
	char *p;
	int off, n, seed;
{
	int i;

	for (i = 0; i < n; i++)
		if ((p[i] & 0xff) != pat(off + i, seed))
			return 0;
	return 1;
}

static int
writeall(fd, p, n)
	int fd, n;
	char *p;
{
	int r, done = 0;

	while (done < n) {
		r = write(fd, p + done, n - done);
		if (r <= 0)
			return -1;
		done += r;
	}
	return done;
}

static int
readall(fd, p, n)
	int fd, n;
	char *p;
{
	int r, done = 0;

	while (done < n) {
		r = read(fd, p + done, n - done);
		if (r < 0)
			return -1;
		if (r == 0)
			break;
		done += r;
	}
	return done;
}

/* wait for one child: exit value, or 1000 + signal */
static int
reap(pid)
	int pid;
{
	union wait w;

	if (wait4(pid, &w, 0, (struct rusage *)0) != pid)
		return -1;
	if (w.w_termsig)
		return 1000 + w.w_termsig;
	return w.w_retcode;
}

/* ---- files ---- */

/* pattern.bin stays on the disk; the host checks it in the extracted image */
static int
f_rw1m()
{
	char *b = malloc(MB);
	int fd;
	struct stat st;

	CHK(b != 0);
	fill(b, 0, MB, 1);
	CHK((fd = open("pattern.bin", O_RDWR | O_CREAT | O_TRUNC, 0644)) >= 0);
	CHK(writeall(fd, b, MB) == MB);
	CHK(fsync(fd) == 0);
	CHK(fstat(fd, &st) == 0 && st.st_size == MB);
	bzero(b, MB);
	CHK(lseek(fd, 0, L_SET) == 0);
	CHK(readall(fd, b, MB) == MB);
	CHK(same(b, 0, MB, 1));
	CHK(read(fd, b, 1) == 0);
	CHK(close(fd) == 0);
	return 0;
}

static int
f_sparse()
{
	char b[8192];
	struct stat st;
	int fd, i;

	CHK((fd = open("sparse", O_RDWR | O_CREAT | O_TRUNC, 0644)) >= 0);
	CHK(lseek(fd, 4 * MB, L_SET) == 4 * MB);
	CHK(write(fd, "end", 3) == 3);
	CHK(fsync(fd) == 0);
	CHK(fstat(fd, &st) == 0);
	CHK(st.st_size == 4 * MB + 3);
	CHK(st.st_blocks * 512 < MB);
	CHK(lseek(fd, 2 * MB, L_SET) == 2 * MB);
	CHK(readall(fd, b, sizeof b) == sizeof b);
	for (i = 0; i < sizeof b; i++)
		CHK(b[i] == 0);
	CHK(close(fd) == 0 && unlink("sparse") == 0);
	return 0;
}

static int
f_links()
{
	struct stat a, b;
	char t[64];
	int fd, n;

	CHK((fd = open("one", O_WRONLY | O_CREAT | O_TRUNC, 0644)) >= 0);
	CHK(write(fd, "hello", 5) == 5 && close(fd) == 0);
	CHK(link("one", "two") == 0);
	CHK(stat("one", &a) == 0 && stat("two", &b) == 0);
	CHK(a.st_ino == b.st_ino && a.st_nlink == 2);
	CHK(rename("two", "three") == 0);
	CHK(stat("two", &b) == -1 && errno == ENOENT);
	CHK(symlink("three", "sym") == 0);
	CHK((n = readlink("sym", t, sizeof t)) == 5 && !strncmp(t, "three", 5));
	CHK(lstat("sym", &b) == 0 && (b.st_mode & S_IFMT) == S_IFLNK);
	CHK(stat("sym", &b) == 0 && b.st_ino == a.st_ino);
	CHK(unlink("one") == 0);
	CHK(stat("three", &b) == 0 && b.st_nlink == 1 && b.st_size == 5);
	CHK(unlink("sym") == 0 && unlink("three") == 0);
	return 0;
}

static int
f_dir()
{
	DIR *d;
	struct direct *e;
	char n[64];
	int i, fd, seen = 0;

	CHK(mkdir("dir", 0755) == 0);
	for (i = 0; i < 100; i++) {
		sprintf(n, "dir/file.%03d", i);
		CHK((fd = open(n, O_WRONLY | O_CREAT | O_EXCL, 0644)) >= 0);
		CHK(close(fd) == 0);
	}
	CHK(open("dir/file.000", O_WRONLY | O_CREAT | O_EXCL, 0644) == -1 &&
	    errno == EEXIST);
	CHK((d = opendir("dir")) != 0);
	while ((e = readdir(d)) != 0)
		if (!strncmp(e->d_name, "file.", 5))
			seen++;
	closedir(d);
	sprintf(detail, "seen %d", seen);
	CHK(seen == 100);
	CHK(rmdir("dir") == -1 && errno == ENOTEMPTY);
	for (i = 0; i < 100; i++) {
		sprintf(n, "dir/file.%03d", i);
		CHK(unlink(n) == 0);
	}
	CHK(rmdir("dir") == 0);
	return 0;
}

static int
f_attr()
{
	struct stat st;
	struct timeval tv[2];
	int fd;

	CHK((fd = open("attr", O_WRONLY | O_CREAT | O_TRUNC, 0644)) >= 0);
	CHK(close(fd) == 0);
	CHK(chmod("attr", 0640) == 0);
	tv[0].tv_sec = 800000000; tv[0].tv_usec = 0;
	tv[1].tv_sec = 700000000; tv[1].tv_usec = 0;
	CHK(utimes("attr", tv) == 0);
	CHK(chown("attr", 7, 8) == 0);
	CHK(stat("attr", &st) == 0);
	CHK((st.st_mode & 07777) == 0640);
	CHK(st.st_atime == 800000000 && st.st_mtime == 700000000);
	CHK(st.st_uid == 7 && st.st_gid == 8);
	CHK(unlink("attr") == 0);
	return 0;
}

static int
f_truncate()
{
	char b[16];
	struct stat st;
	int fd;

	CHK((fd = open("tr", O_RDWR | O_CREAT | O_TRUNC, 0644)) >= 0);
	CHK(write(fd, "0123456789", 10) == 10);
	CHK(ftruncate(fd, 4) == 0);
	CHK(fstat(fd, &st) == 0 && st.st_size == 4);
	CHK(lseek(fd, 0, L_SET) == 0);
	CHK(read(fd, b, sizeof b) == 4 && !strncmp(b, "0123", 4));
	CHK(close(fd) == 0);
	CHK(truncate("tr", 0) == 0);
	CHK(stat("tr", &st) == 0 && st.st_size == 0);
	CHK(unlink("tr") == 0);
	return 0;
}

static int
f_flock()
{
	int fd, fd2, pid, r;

	CHK((fd = open("lock", O_RDWR | O_CREAT, 0644)) >= 0);
	CHK(flock(fd, LOCK_EX) == 0);
	if ((pid = fork()) == 0) {
		fd2 = open("lock", O_RDWR, 0);
		r = flock(fd2, LOCK_EX | LOCK_NB);
		_exit(fd2 >= 0 && r == -1 && errno == EWOULDBLOCK ? 11 : 1);
	}
	CHK(pid > 0 && reap(pid) == 11);
	CHK(flock(fd, LOCK_UN) == 0);
	if ((pid = fork()) == 0) {
		fd2 = open("lock", O_RDWR, 0);
		_exit(fd2 >= 0 && flock(fd2, LOCK_EX | LOCK_NB) == 0 ? 12 : 1);
	}
	CHK(pid > 0 && reap(pid) == 12);
	CHK(close(fd) == 0 && unlink("lock") == 0);
	return 0;
}

static int
f_map_fd()
{
	vm_offset_t a = 0;
	int fd;

	CHK((fd = open("pattern.bin", O_RDONLY, 0)) >= 0);
	CHKR(map_fd(fd, (vm_offset_t)0, &a, TRUE, (vm_size_t)MB));
	CHK(same((char *)a, 0, MB, 1));
	CHKR(vm_deallocate(task_self(), a, MB));
	CHK(close(fd) == 0);
	return 0;
}

static int
f_enoent()
{
	CHK(open("no such file", O_RDONLY, 0) == -1 && errno == ENOENT);
	CHK(open("pattern.bin/x", O_RDONLY, 0) == -1 && errno == ENOTDIR);
	CHK(close(63) == -1 && errno == EBADF);
	return 0;
}

/* ---- processes ---- */

static int
p_exit()
{
	int pid;

	if ((pid = fork()) == 0)
		_exit(37);
	CHK(pid > 0 && reap(pid) == 37);
	CHK(wait4(-1, (union wait *)0, 0, (struct rusage *)0) == -1 &&
	    errno == ECHILD);
	return 0;
}

static int
p_exec()
{
	char *av[4], *ev[2];
	int pid;

	av[0] = self; av[1] = "-execed"; av[2] = "two words"; av[3] = 0;
	ev[0] = "L4=yes"; ev[1] = 0;
	if ((pid = fork()) == 0) {
		execve(self, av, ev);
		_exit(1);
	}
	CHK(pid > 0 && reap(pid) == 42);
	return 0;
}

static int
p_pipe()
{
	char *b = malloc(K256);
	int p[2], pid;

	CHK(b != 0 && pipe(p) == 0);
	if ((pid = fork()) == 0) {
		close(p[0]);
		fill(b, 0, K256, 2);
		_exit(writeall(p[1], b, K256) == K256 ? 0 : 1);
	}
	CHK(pid > 0);
	close(p[1]);
	CHK(readall(p[0], b, K256) == K256);
	CHK(same(b, 0, K256, 2));
	CHK(read(p[0], b, 1) == 0);
	CHK(reap(pid) == 0);
	return 0;
}

static volatile int hits;

static void
onsig(s)
	int s;
{
	hits++;
}

static void
nap(ms)
	int ms;
{
	struct timeval tv;

	tv.tv_sec = ms / 1000;
	tv.tv_usec = (ms % 1000) * 1000;
	select(0, (fd_set *)0, (fd_set *)0, (fd_set *)0, &tv);
}

static int
p_signal()
{
	int pid, m, i;

	hits = 0;
	signal(SIGUSR1, onsig);
	CHK(kill(getpid(), SIGUSR1) == 0);
	CHK(hits == 1);
	m = sigblock(sigmask(SIGUSR1));
	CHK(kill(getpid(), SIGUSR1) == 0);
	CHK(hits == 1);
	sigsetmask(m);
	CHK(hits == 2);
	if ((pid = fork()) == 0)
		for (;;)
			nap(1000);
	CHK(pid > 0 && kill(pid, SIGTERM) == 0);
	CHK(reap(pid) == 1000 + SIGTERM);
	if ((pid = fork()) == 0) {
		kill(getppid(), SIGUSR1);
		_exit(0);
	}
	CHK(pid > 0 && reap(pid) == 0);
	for (i = 0; i < 20 && hits < 3; i++)
		nap(100);
	CHK(hits == 3);
	return 0;
}

static int
p_itimer()
{
	struct itimerval it;
	int i;

	hits = 0;
	signal(SIGVTALRM, onsig);
	signal(SIGALRM, onsig);
	it.it_value.tv_sec = 0; it.it_value.tv_usec = 100000;
	it.it_interval = it.it_value;
	CHK(setitimer(ITIMER_REAL, &it, (struct itimerval *)0) == 0);
	for (i = 0; i < 100 && hits < 5; i++)
		nap(200);
	CHK(hits >= 5);
	it.it_value.tv_usec = 0; it.it_interval.tv_usec = 0;
	CHK(setitimer(ITIMER_REAL, &it, (struct itimerval *)0) == 0);
	return 0;
}

static int
p_select()
{
	struct timeval a, b, tv;
	fd_set r;
	int p[2], ms;

	CHK(pipe(p) == 0);
	FD_ZERO(&r); FD_SET(p[0], &r);
	tv.tv_sec = 0; tv.tv_usec = 500000;
	gettimeofday(&a, (struct timezone *)0);
	CHK(select(p[0] + 1, &r, (fd_set *)0, (fd_set *)0, &tv) == 0);
	gettimeofday(&b, (struct timezone *)0);
	ms = (b.tv_sec - a.tv_sec) * 1000 + (b.tv_usec - a.tv_usec) / 1000;
	sprintf(detail, "%d ms", ms);
	CHK(ms >= 450 && ms < 5000);
	CHK(write(p[1], "x", 1) == 1);
	FD_ZERO(&r); FD_SET(p[0], &r);
	tv.tv_sec = 5; tv.tv_usec = 0;
	CHK(select(p[0] + 1, &r, (fd_set *)0, (fd_set *)0, &tv) == 1);
	CHK(FD_ISSET(p[0], &r));
	return 0;
}

static int
p_many()
{
	int pid[32], i;

	for (i = 0; i < 32; i++)
		if ((pid[i] = fork()) == 0) {
			nap(300);
			_exit(i + 1);
		}
	for (i = 0; i < 32; i++)
		CHK(pid[i] > 0 && reap(pid[i]) == i + 1);
	return 0;
}

static struct mutex mx = MUTEX_INITIALIZER;
static int total;

static any_t
adder(a)
	any_t a;
{
	int i, t;

	for (i = 0; i < 2000; i++) {
		mutex_lock(&mx);
		t = total;
		if (i % 100 == 0)
			cthread_yield();
		total = t + 1;
		mutex_unlock(&mx);
	}
	return a;
}

static int
p_threads()
{
	cthread_t t[8];
	int i;

	total = 0;
	for (i = 0; i < 8; i++)
		CHK((t[i] = cthread_fork((cthread_fn_t)adder, (any_t)(i + 1))) != 0);
	for (i = 0; i < 8; i++)
		CHK((int)cthread_join(t[i]) == i + 1);
	sprintf(detail, "total %d", total);
	CHK(total == 16000);
	return 0;
}

/* ---- Mach IPC and memory ---- */

struct imsg {
	msg_header_t h;
	msg_type_t t;
	int v[4];
};

struct omsg {
	msg_header_t h;
	msg_type_long_t t;
	char *p;
	int pad[4];
};

static void
mkimsg(m, to, id)
	struct imsg *m;
	port_t to;
	int id;
{
	bzero((char *)m, sizeof *m);
	m->h.msg_simple = TRUE;
	m->h.msg_size = sizeof *m;
	m->h.msg_type = MSG_TYPE_NORMAL;
	m->h.msg_local_port = PORT_NULL;
	m->h.msg_remote_port = to;
	m->h.msg_id = id;
	m->t.msg_type_name = MSG_TYPE_INTEGER_32;
	m->t.msg_type_size = 32;
	m->t.msg_type_number = 4;
	m->t.msg_type_inline = TRUE;
	m->v[0] = id + 1; m->v[1] = -2; m->v[2] = 0x12345678; m->v[3] = getpid();
}

static int
rcv(m, size, from, ms)
	msg_header_t *m;
	int size, ms;
	port_t from;
{
	m->msg_size = size;
	m->msg_local_port = from;
	return msg_receive(m, RCV_TIMEOUT, ms);
}

static int
i_msg()
{
	port_t p;
	struct imsg m;
	int i;

	CHKR(port_allocate(task_self(), &p));
	for (i = 0; i < 3; i++) {
		mkimsg(&m, p, 700 + i);
		CHKR(msg_send(&m.h, SEND_TIMEOUT, 5000));
	}
	for (i = 0; i < 3; i++) {
		bzero((char *)&m, sizeof m);
		CHKR(rcv(&m.h, sizeof m, p, 5000));
		CHK(m.h.msg_id == 700 + i && m.v[0] == 701 + i && m.v[1] == -2);
		CHK(m.v[2] == 0x12345678 && m.v[3] == getpid());
	}
	CHKR(port_deallocate(task_self(), p));
	mkimsg(&m, p, 1);
	i = msg_send(&m.h, SEND_TIMEOUT, 1000);
	sprintf(detail, "dead port ret %d", i);
	CHK(i == SEND_INVALID_PORT);
	return 0;
}

static int
i_ool()
{
	port_t p;
	struct omsg m;
	vm_address_t a = 0;

	CHKR(port_allocate(task_self(), &p));
	CHKR(vm_allocate(task_self(), &a, K256, TRUE));
	fill((char *)a, 0, K256, 3);
	bzero((char *)&m, sizeof m);
	m.h.msg_simple = FALSE;
	m.h.msg_size = (char *)&m.pad[0] - (char *)&m;
	m.h.msg_type = MSG_TYPE_NORMAL;
	m.h.msg_remote_port = p;
	m.h.msg_id = 800;
	m.t.msg_type_header.msg_type_longform = TRUE;
	m.t.msg_type_header.msg_type_inline = FALSE;
	m.t.msg_type_long_name = MSG_TYPE_BYTE;
	m.t.msg_type_long_size = 8;
	m.t.msg_type_long_number = K256;
	m.p = (char *)a;
	CHKR(msg_send(&m.h, SEND_TIMEOUT, 5000));
	bzero((char *)a, K256);		/* the message keeps the old bytes */
	bzero((char *)&m, sizeof m);
	CHKR(rcv(&m.h, sizeof m, p, 5000));
	CHK(m.h.msg_id == 800 && m.t.msg_type_long_number == K256);
	CHK(m.p != 0 && m.p != (char *)a);
	CHK(same(m.p, 0, K256, 3));
	CHKR(vm_deallocate(task_self(), (vm_address_t)m.p, K256));
	CHKR(vm_deallocate(task_self(), a, K256));
	return 0;
}

static int
i_timeout()
{
	port_t p;
	struct imsg m;
	int r;

	CHKR(port_allocate(task_self(), &p));
	r = rcv(&m.h, sizeof m, p, 300);
	sprintf(detail, "ret %d", r);
	CHK(r == RCV_TIMED_OUT);
	return 0;
}

/*
 * The child finds the parent's port as its exception port (inherited over
 * fork).  Not the bootstrap port: the child's mach_init asks that for the
 * servers' ports, and the parent would receive those requests.
 */
static int
i_process()
{
	port_t p, old, q;
	struct imsg m;
	int pid, kid;

	CHKR(port_allocate(task_self(), &p));
	CHKR(task_get_special_port(task_self(), TASK_EXCEPTION_PORT, &old));
	CHKR(task_set_special_port(task_self(), TASK_EXCEPTION_PORT, p));
	if ((pid = fork()) == 0) {
		if (task_get_special_port(task_self(), TASK_EXCEPTION_PORT, &q))
			_exit(1);
		mkimsg(&m, q, 900);
		_exit(msg_send(&m.h, SEND_TIMEOUT, 5000) ? 2 : 0);
	}
	CHKR(task_set_special_port(task_self(), TASK_EXCEPTION_PORT, old));
	CHK(pid > 0);
	CHKR(rcv(&m.h, sizeof m, p, 20000));
	kid = m.v[3];
	CHK(m.h.msg_id == 900 && kid == pid && kid != getpid());
	CHK(reap(pid) == 0);
	return 0;
}

static int
v_rw()
{
	vm_address_t a = 0, b = 0;
	pointer_t d;
	unsigned int n;
	int i;

	CHKR(vm_allocate(task_self(), &a, K256, TRUE));
	CHKR(vm_allocate(task_self(), &b, K256, TRUE));
	for (i = 0; i < K256; i++)
		CHK(((char *)a)[i] == 0);
	fill((char *)a, 0, K256, 4);
	CHKR(vm_read(task_self(), a, K256, &d, &n));
	CHK(n == K256 && same((char *)d, 0, K256, 4));
	CHKR(vm_write(task_self(), b, d, K256));
	CHK(same((char *)b, 0, K256, 4));
	CHKR(vm_deallocate(task_self(), (vm_address_t)d, n));
	CHKR(vm_deallocate(task_self(), a, K256));
	CHKR(vm_deallocate(task_self(), b, K256));
	return 0;
}

static void
faulted(s)
	int s;
{
	_exit(s == SIGBUS || s == SIGSEGV ? 55 : 1);
}

/* a read of a page without access, and of a page that is not there */
static int
v_fault()
{
	vm_address_t a = 0;
	int pid;

	CHKR(vm_allocate(task_self(), &a, vm_page_size, TRUE));
	*(int *)a = 5;
	CHKR(vm_protect(task_self(), a, vm_page_size, FALSE, VM_PROT_NONE));
	if ((pid = fork()) == 0) {
		signal(SIGBUS, faulted);
		_exit(*(volatile int *)a == 5 ? 2 : 3);
	}
	CHK(pid > 0 && reap(pid) == 55);
	CHKR(vm_deallocate(task_self(), a, vm_page_size));
	if ((pid = fork()) == 0) {
		signal(SIGSEGV, faulted);
		_exit(*(volatile int *)a == 5 ? 2 : 3);
	}
	CHK(pid > 0 && reap(pid) == 55);
	return 0;
}

/*
 * A write to a read-only page.  QEMU's 68040 does not fill in the write-back
 * part of the access fault frame, on which the m68k kernel relies for a write
 * fault it cannot resolve: there the write is retried for ever.
 */
static int
v_protect()
{
	vm_address_t a = 0;
	int pid;

	CHKR(vm_allocate(task_self(), &a, vm_page_size, TRUE));
	*(int *)a = 5;
	CHKR(vm_protect(task_self(), a, vm_page_size, FALSE, VM_PROT_READ));
	CHK(*(volatile int *)a == 5);
	if ((pid = fork()) == 0) {
		signal(SIGBUS, faulted);
		signal(SIGSEGV, faulted);
		*(volatile int *)a = 6;
		_exit(2);
	}
	CHK(pid > 0 && reap(pid) == 55);
	CHKR(vm_protect(task_self(), a, vm_page_size, FALSE,
	    VM_PROT_READ | VM_PROT_WRITE));
	*(volatile int *)a = 7;
	CHK(*(volatile int *)a == 7);
	return 0;
}

static int
v_inherit()
{
	vm_address_t s = 0, c = 0;
	int pid;

	CHKR(vm_allocate(task_self(), &s, vm_page_size, TRUE));
	CHKR(vm_allocate(task_self(), &c, vm_page_size, TRUE));
	*(int *)s = 1; *(int *)c = 1;
	CHKR(vm_inherit(task_self(), s, vm_page_size, VM_INHERIT_SHARE));
	CHKR(vm_inherit(task_self(), c, vm_page_size, VM_INHERIT_COPY));
	if ((pid = fork()) == 0) {
		*(volatile int *)s = 77;
		*(volatile int *)c = 77;
		_exit(*(volatile int *)c == 77 ? 0 : 1);
	}
	CHK(pid > 0 && reap(pid) == 0);
	CHK(*(volatile int *)s == 77);
	CHK(*(volatile int *)c == 1);
	return 0;
}

/* ---- network ---- */

static int
n_pair()
{
	int s[2];
	char b[8];

	CHK(socketpair(AF_UNIX, SOCK_STREAM, 0, s) == 0);
	CHK(write(s[0], "ping", 4) == 4 && read(s[1], b, 8) == 4);
	CHK(!strncmp(b, "ping", 4));
	CHK(write(s[1], "pong!", 5) == 5 && read(s[0], b, 8) == 5);
	CHK(!strncmp(b, "pong!", 5));
	CHK(close(s[0]) == 0 && read(s[1], b, 8) == 0);
	return 0;
}

/*
 * A child connects to the listening socket l and sends 256 KB.  Over TCP it
 * then shuts its side down and the parent must see the end of the data; the
 * UNIX domain of this kernel does not pass a shutdown on (unp_usrclosed is
 * empty, as in 4.3BSD), so there the end comes with the child's exit.
 */
static int
stream(l, to, len)
	int l, len;
	struct sockaddr *to;
{
	char *b = malloc(K256);
	int pid, s, fam = to->sa_family;

	CHK(b != 0);
	if ((pid = fork()) == 0) {
		close(l);
		fill(b, 0, K256, 6);
		s = socket(fam, SOCK_STREAM, 0);
		if (s < 0 || connect(s, to, len) < 0)
			_exit(1);
		if (writeall(s, b, K256) != K256)
			_exit(2);
		if (fam == AF_INET)
			shutdown(s, 1);
		_exit(readall(s, b, 3) == 3 && !strncmp(b, "ack", 3) ? 0 : 3);
	}
	CHK(pid > 0);
	CHK((s = accept(l, (struct sockaddr *)0, (int *)0)) >= 0);
	CHK(readall(s, b, K256) == K256 && same(b, 0, K256, 6));
	if (fam == AF_INET)
		CHK(read(s, b, 1) == 0);
	CHK(write(s, "ack", 3) == 3);
	CHK(reap(pid) == 0);
	CHK(read(s, b, 1) == 0);
	return 0;
}

static int
n_unix()
{
	struct sockaddr_un u;
	int l, len;

	bzero((char *)&u, sizeof u);
	u.sun_family = AF_UNIX;
	strcpy(u.sun_path, "sock");
	len = sizeof u.sun_family + strlen(u.sun_path) + 1;
	CHK((l = socket(AF_UNIX, SOCK_STREAM, 0)) >= 0);
	CHK(bind(l, (struct sockaddr *)&u, len) == 0 && listen(l, 1) == 0);
	if (stream(l, (struct sockaddr *)&u, len))
		return 1;
	CHK(unlink("sock") == 0);
	return 0;
}

static void
inaddr(a, ip, prt)
	struct sockaddr_in *a;
	char *ip;
	int prt;
{
	bzero((char *)a, sizeof *a);
	a->sin_family = AF_INET;
	a->sin_port = htons(prt);
	a->sin_addr.s_addr = inet_addr(ip);
}

static int
n_udp()
{
	struct sockaddr_in a, f;
	struct timeval tv;
	fd_set r;
	char b[1024];
	int s, c, len = sizeof a;

	inaddr(&a, "127.0.0.1", 0);
	CHK((s = socket(AF_INET, SOCK_DGRAM, 0)) >= 0);
	CHK((c = socket(AF_INET, SOCK_DGRAM, 0)) >= 0);
	CHK(bind(s, (struct sockaddr *)&a, sizeof a) == 0);
	CHK(getsockname(s, (struct sockaddr *)&a, &len) == 0);
	fill(b, 0, sizeof b, 8);
	CHK(sendto(c, b, sizeof b, 0, (struct sockaddr *)&a, sizeof a) == sizeof b);
	FD_ZERO(&r); FD_SET(s, &r);
	tv.tv_sec = 10; tv.tv_usec = 0;
	CHK(select(s + 1, &r, (fd_set *)0, (fd_set *)0, &tv) == 1);
	bzero(b, sizeof b);
	len = sizeof f;
	CHK(recvfrom(s, b, sizeof b, 0, (struct sockaddr *)&f, &len) == sizeof b);
	CHK(same(b, 0, sizeof b, 8));
	CHK(f.sin_addr.s_addr == inet_addr("127.0.0.1"));
	return 0;
}

static int
n_tcp()
{
	struct sockaddr_in a;
	int l, len = sizeof a;

	inaddr(&a, "127.0.0.1", 0);
	CHK((l = socket(AF_INET, SOCK_STREAM, 0)) >= 0);
	CHK(bind(l, (struct sockaddr *)&a, sizeof a) == 0 && listen(l, 1) == 0);
	CHK(getsockname(l, (struct sockaddr *)&a, &len) == 0);
	return stream(l, (struct sockaddr *)&a, sizeof a);
}

static int
n_refused()
{
	struct sockaddr_in a;
	int s;

	inaddr(&a, "127.0.0.1", 1);
	CHK((s = socket(AF_INET, SOCK_STREAM, 0)) >= 0);
	CHK(connect(s, (struct sockaddr *)&a, sizeof a) == -1);
	CHK(errno == ECONNREFUSED);
	return 0;
}

static int
dial(word)
	char *word;
{
	struct sockaddr_in a;
	char h[64];
	int s;

	if (host == 0)
		return -1;
	inaddr(&a, host, port);
	if ((s = socket(AF_INET, SOCK_STREAM, 0)) < 0)
		return -1;
	if (connect(s, (struct sockaddr *)&a, sizeof a) < 0)
		return -1;
	bzero(h, sizeof h);
	sprintf(h, "%s %s\n", word, runid);
	return writeall(s, h, sizeof h) == sizeof h ? s : -1;
}

/* 1 MB to the QEMU host, checked there, and another 1 MB back */
static int
n_host()
{
	char *b = malloc(MB);
	int s;

	CHK(b != 0);
	CHK((s = dial("L4DATA")) >= 0);
	fill(b, 0, MB, 5);
	CHK(writeall(s, b, MB) == MB);
	bzero(b, MB);
	CHK(readall(s, b, MB) == MB);
	CHK(same(b, 0, MB, 9));
	CHK(read(s, b, 1) == 0);
	CHK(close(s) == 0);
	return 0;
}

/* ---- tests that must fail ---- */

static int
x_file()
{
	char b[512];
	int fd;

	CHK((fd = open("pattern.bin", O_RDONLY, 0)) >= 0);
	CHK(readall(fd, b, sizeof b) == sizeof b);
	CHK(same(b, 0, sizeof b, 2));	/* the file has seed 1 */
	return 0;
}

static int
x_exit()
{
	int pid;

	if ((pid = fork()) == 0)
		_exit(3);
	CHK(reap(pid) == 4);
	return 0;
}

static int
x_crash()
{
	return *(volatile int *)0 & 0;
}

static int
x_hang()
{
	for (;;)
		nap(1000);
}

static struct test {
	char *name;
	int (*fn)();
	int limit;
} tests[] = {
	{ "F.rw1m", f_rw1m, 180 }, { "F.sparse", f_sparse, 180 },
	{ "F.links", f_links, 60 }, { "F.dir", f_dir, 180 },
	{ "F.attr", f_attr, 60 }, { "F.truncate", f_truncate, 60 },
	{ "F.flock", f_flock, 60 }, { "F.map_fd", f_map_fd, 120 },
	{ "F.errors", f_enoent, 60 },
	{ "P.exit", p_exit, 60 }, { "P.exec", p_exec, 60 },
	{ "P.pipe", p_pipe, 120 }, { "P.signal", p_signal, 60 },
	{ "P.itimer", p_itimer, 60 }, { "P.select", p_select, 60 },
	{ "P.many", p_many, 180 }, { "P.threads", p_threads, 180 },
	{ "I.msg", i_msg, 60 }, { "I.ool", i_ool, 120 },
	{ "I.timeout", i_timeout, 60 }, { "I.process", i_process, 60 },
	{ "V.rw", v_rw, 120 }, { "V.fault", v_fault, 60 },
	{ "V.protect", v_protect, 20 },
	{ "V.inherit", v_inherit, 60 },
	{ "N.pair", n_pair, 60 }, { "N.unix", n_unix, 120 },
	{ "N.udp", n_udp, 60 }, { "N.tcp", n_tcp, 120 },
	{ "N.refused", n_refused, 60 }, { "N.host", n_host, 300 },
	{ 0, 0, 0 }
}, negs[] = {
	{ "X.file", x_file, 60 }, { "X.exit", x_exit, 60 },
	{ "X.crash", x_crash, 60 }, { "X.hang", x_hang, 5 },
	{ 0, 0, 0 }
};

static int
runall(t)
	struct test *t;
{
	char b[160];
	int p[2], pid, r, n, good = 0, bad = 0;

	for (; t->name; t++) {
		if (pipe(p) < 0) {
			printf("ABORT pipe %d\n", errno);
			return 1;
		}
		fflush(stdout);
		if ((pid = fork()) == 0) {
			close(p[0]);
			signal(SIGALRM, SIG_DFL);
			alarm(t->limit);
			r = (*t->fn)();
			sprintf(b, "line %d errno %d %s", failline, failerrno, detail);
			if (r)
				write(p[1], b, strlen(b));
			_exit(r ? 99 : 0);
		}
		close(p[1]);
		if (pid < 0) {
			printf("ABORT fork %d\n", errno);
			return 1;
		}
		r = reap(pid);
		b[0] = 0;
		if (r == 99 && (n = read(p[0], b, sizeof b - 1)) >= 0)
			b[n] = 0;
		close(p[0]);
		if (r == 0) {
			printf("PASS %s\n", t->name);
			good++;
		} else {
			printf("FAIL %s status %d %s\n", t->name, r, b);
			bad++;
		}
		fflush(stdout);
	}
	printf("END %d %d %d\n", good + bad, good, bad);
	fflush(stdout);
	return bad != 0;
}

/* flush FILE to the disk and report its length and digest */
static int
seal(name)
	char *name;
{
	unsigned int h = 2166136261U;
	char b[4096], m[64];
	int fd, n, i, len = 0, s;

	if ((fd = open(name, O_RDWR, 0)) < 0 || fsync(fd) < 0) {
		printf("SEAL failed errno %d\n", errno);
		return 1;
	}
	while ((n = read(fd, b, sizeof b)) > 0) {
		for (i = 0; i < n; i++)
			h = (h ^ (b[i] & 0xff)) * 16777619U;
		len += n;
	}
	close(fd);
	bzero(m, sizeof m);
	sprintf(m, "%d %08x\n", len, h);
	printf("SEAL %s %s", runid, m);
	fflush(stdout);
	if ((s = dial("L4SEAL")) < 0) {
		printf("SEAL not sent errno %d\n", errno);
		return 1;
	}
	writeall(s, m, sizeof m);
	close(s);
	return 0;
}

int
main(argc, argv)
	int argc;
	char **argv;
{
	struct test *t = tests;
	char *file = 0, *e;
	int i;

	self = argv[0];
	if (argc == 3 && !strcmp(argv[1], "-execed"))
		exit(!strcmp(argv[2], "two words") && (e = getenv("L4")) != 0 &&
		    !strcmp(e, "yes") && getenv("PATH") == 0 ? 42 : 1);
	for (i = 1; i < argc; i++)
		if (!strcmp(argv[i], "-neg"))
			t = negs;
		else if (!strcmp(argv[i], "-r") && i + 1 < argc)
			runid = argv[++i];
		else if (!strcmp(argv[i], "-seal") && i + 1 < argc)
			file = argv[++i];
		else if (!strcmp(argv[i], "-h") && i + 2 < argc) {
			host = argv[i + 1];
			port = atoi(argv[i + 2]);
			i += 2;
		} else {
			fprintf(stderr, "l4test: bad argument %s\n", argv[i]);
			exit(2);
		}
	if (file)
		exit(seal(file));
	if (self[0] != '/') {
		fprintf(stderr, "l4test: use the absolute path\n");
		exit(2);
	}
	mkdir(DIRNAME, 0755);
	if (chdir(DIRNAME) < 0) {
		perror(DIRNAME);
		exit(2);
	}
	exit(runall(t));
}
