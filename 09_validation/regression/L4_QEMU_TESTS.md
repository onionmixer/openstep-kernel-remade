# L4 regression tests in QEMU

These tests boot the reconstructed i386, m68k and SPARC kernels in QEMU and check that the running
system can do ordinary work: files, processes, Mach IPC and memory, loadable drivers, and the network.

**Two results below are limits of QEMU, not faults of the kernels.** They are listed in
"Limits of QEMU", with the cause of each.

## What the tests show, and what they do not

- The m68k and SPARC kernels built from `07_kernel` are byte-identical to the original kernels. The
  i386 kernel used here differs from the original in 12 bytes, a PIC interrupt fix this QEMU needs
  (`HOWTOUSE.md`, section 3.1).
- A result here is therefore what the original kernel would give. The evidence for the reconstructed
  sources is the byte-identical rebuild; these tests check behaviour and give a tool for later changes
  to `07_kernel`.
- They ran in QEMU only. No real machine was booted with these kernels.

## Results (2026-12-23)

| Kernel | SHA-256 | Passed | Not passed |
|---|---|---|---|
| i386 | `304cb696924f4e38…` | 30 of 31 | `N.host` (QEMU limit) |
| m68k | `dff6c51c952add68…` | 30 of 31 | `V.protect` (QEMU limit) |
| sparc | `287ababa091f5f64…` | 31 of 31 | none |

"Passed" counts the 31 tests of `l4test`. In addition, on all three machines:

- both checks that the intended kernel file was the one booted passed;
- all six driver steps passed;
- all four tests that are meant to fail did fail, so a failure is reported as a failure.

The machine-readable record is `l4-qemu-1129-20261223.json`; the guest output of each machine is in
`results-1129/`.

## The tests

`l4test.c` was written for this project. It is one C program, compiled by the OPENSTEP 4.2 compiler
(`cc-744.13`) for all three architectures. Each test runs in its own child process with a time limit, so
a crash or a hang is reported as one failed test.

| Group | Tests | What is checked |
|---|---|---|
| Booted kernel | `K.file` `K.same` | `/mach` (a link the kernel resolves to the file it was booted from) is the kernel file under test, by inode and by content |
| Files | `F.rw1m` `F.sparse` `F.links` `F.dir` `F.attr` `F.truncate` `F.flock` `F.map_fd` `F.errors` | 1 MB written and read back, a file with a hole, hard and symbolic links and rename, a directory of 100 files, mode, owner and times, truncation, locks between two processes, a file mapped into memory, error codes |
| Processes | `P.exit` `P.exec` `P.pipe` `P.signal` `P.itimer` `P.select` `P.many` `P.threads` | exit status, arguments and environment over `execve`, 256 KB through a pipe, signals sent, blocked and delivered, interval timer, `select` timing, 32 children at once, 8 threads with a lock |
| Mach IPC | `I.msg` `I.ool` `I.timeout` `I.process` | message order and content, a dead port, 256 KB of out-of-line memory, receive timeout, a message between two processes |
| Memory | `V.rw` `V.fault` `V.protect` `V.inherit` | `vm_read` and `vm_write`, signals for a forbidden and for a missing page, signal for a write to a read-only page, shared and copied inheritance |
| Network | `N.pair` `N.unix` `N.udp` `N.tcp` `N.refused` `N.host` | socket pair, UNIX-domain stream, UDP and TCP over loopback, refused connection, 1 MB each way between the guest and the host, compared on both sides |
| Drivers | `D.absent` `D.noif` `D.load` `D.if` `D.unload` `D.delete` | the `ppp` kernel server is linked and loaded with `kl_util`, its interface `ppp0` appears, then it is unloaded and deleted |
| Must fail | `X.file` `X.exit` `X.crash` `X.hang` | wrong file content, wrong exit status, a crash and a hang are all reported as failures |

After the guest has finished, the host copies the disk as the guest left it, reads the results from that
copy, checks their length and digest, and checks that the 1 MB test file is on the disk.

## Limits of QEMU

### m68k: `V.protect` (write to a read-only page)

The test expects a signal; in QEMU the write is retried for ever and the time limit ends the test.

- On a 68040, an access fault leaves the pending write in the write-back fields of the exception frame.
  The original kernel relies on them: for a user write fault it cannot resolve, it calls
  `do_writeback()` and returns (`07_kernel/src/machdep/m68k/trap.c`).
- QEMU always stores zero in the write-back status fields (`target/m68k/op_helper.c`, `EXCP_ACCESS`).
  The kernel finds nothing to write back, returns, and the same instruction faults again.
- Read faults do not depend on these fields, and `V.fault` passes on m68k.

### i386: `N.host` (1 MB to and from the host)

The connection times out (`ETIMEDOUT`) because the guest receives nothing from outside.

- The OPENSTEP driver for the Intel 82557 loads, attaches and sends; the host's packet capture shows the
  guest's ARP requests.
- The driver receives in the chip's "flexible" mode, with data going to separate buffers. In a debugger, the
  receive descriptor has command `0x0008` (flexible) and size 0. QEMU's `hw/net/eepro100.c` does not
  implement that mode for receiving and cuts each frame to the descriptor's size, 0 bytes.
- With QEMU's `pcnet` card the OPENSTEP driver also attaches and sends, but no interrupt from the card
  was seen. The cause of that was not determined.
- The network code itself is exercised on i386 by the five other network tests, which pass, and `N.host`
  passes on m68k and SPARC with other network cards.

QEMU was not changed for these tests. The host program accepts exactly these two lines in place of a pass
(`LIMIT` in `l4_qemu.py`) and reports them as emulator limits.

## Behaviour of the original system, for reference

- `shutdown()` on a UNIX-domain stream is not passed on to the other side: `unp_usrclosed()` is empty in
  this kernel. `N.unix` therefore does not expect it.
- At startup the i386 and SPARC systems wait for a NetInfo parent server; the host program presses `c`,
  as the console message asks.

## Running the tests

The test disks, the QEMU builds and the firmware are not in the repository; see `HOWTOUSE.md` and
`11_emulation/README.md`. Compile `l4test.c` with `cc -arch <arch> -O -Wall` under OPENSTEP 4.2, then from
the top of the repository:

```sh
python3 09_validation/regression/l4_qemu.py prep <i386|m68k|sparc> <compiled l4test>
python3 09_validation/regression/l4_qemu.py run  <i386|m68k|sparc> <run-id> <new output directory>
```

- `prep` makes a copy of the test disk; the source disk is only read. It stops if the copy already exists.
- `run` starts QEMU with `--snapshot`, so no disk image is written, and opens no window.
- A run takes about 1 to 6 minutes. Different machines can be tested at the same time.

| File | Purpose |
|---|---|
| `l4test.c` | test program, runs in the guest |
| `l4run.sh` | guest script: checks the booted kernel, runs the tests and the driver steps |
| `l4_qemu.py` | host program: prepares the disk, drives QEMU, judges the results |
