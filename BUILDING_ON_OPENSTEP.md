# Building the kernels on an OPENSTEP 4.2 machine

This guide builds the i386, m68k and SPARC kernels from the files of this repository alone, on one
OPENSTEP 4.2 machine with an Intel processor. It needs no second computer, network file system, remote-command tool or
Python. The result is byte-identical to the original `mach_kernel` of each architecture.

`HOWTOCOMPILE.md` (Korean) describes the project's own build, which is driven from a Linux host and
records every input and output. Use that one to work on the sources.

## 1. What you need

- **OPENSTEP 4.2 for Intel with the developer tools** (`cc -v` prints `cc-744.13, gcc version 2.7.2.1`).
  The m68k and SPARC kernels are cross-compiled on the same machine, so `/lib/m68k/cc1obj` and
  `/lib/sparc/cc1obj` must be installed for them.
- **Free disk space**: about 18 MB for the sources, plus the output directory: 64 MB for i386, 38 MB for m68k, 40 MB for SPARC.
- **Root access**, once, to make one symbolic link for the i386 and the SPARC kernel (step 3).

The build was tested with these tools. `sum` is the OPENSTEP command. `build.sh` compares the ones
it uses and prints a warning if one is different.

| Tool | `sum` | Tool | `sum` |
|---|---|---|---|
| `/bin/ld` | 05752 834 | `/bin/strip` | 41870 370 |
| `/lib/i386/cc1obj` | 14150 3948 | `/lib/i386/as` | 42461 443 |
| `/lib/m68k/cc1obj` | 32946 4028 | `/lib/m68k/as` | 28052 515 |
| `/lib/sparc/cc1obj` | 05813 4484 | `/lib/sparc/as` | 25034 419 |

## 2. Copy the sources to the machine

Only the directories `07_kernel` and `08_build/native` are needed. On the computer that has the repository:

```sh
git archive --format=tar --prefix=oskr/ HEAD 07_kernel 08_build/native | gzip > oskr.tar.gz
```

Move `oskr.tar.gz` to the OPENSTEP machine in any way you like (FTP, CD-ROM, disk). There, in a
directory on a local disk:

```sh
gunzip -c oskr.tar.gz | gnutar xf -
cd oskr
```

- Use `gnutar`, not `tar`.
- Keep the files as they are: no line-end conversion, and a file system that distinguishes upper and
  lower case.

## 3. Build

From the top directory (`oskr`), give the architecture and a new output directory:

```sh
sh 08_build/native/build.sh m68k /tmp/k-m68k
```

The m68k kernel builds at once. **The i386 and SPARC kernels need a symbolic link first**, because some of
their object files contain the full path that their source had at NeXT. For these, `build.sh` copies the
sources, prints the two commands to give, and stops:

```sh
sh 08_build/native/build.sh x86 /tmp/k-x86        # stops and prints the commands

# as root (remove an old link of the same name first):
mkdirs /BinarySourceCache_Mario1A/mk
ln -s /tmp/k-x86/g3a/src/src /BinarySourceCache_Mario1A/mk/mk-183.34.4

sh 08_build/native/build.sh x86 /tmp/k-x86        # the same command again: builds
```

For SPARC:

```sh
sh 08_build/native/build.sh sparc /tmp/k-sparc    # stops and prints the commands

# as root:
mkdirs /private/Net/seaport/release/.sources/Sources6/mk_proj
ln -s /tmp/k-sparc/k/src/src /private/Net/seaport/release/.sources/Sources6/mk_proj/mk-183.34

sh 08_build/native/build.sh sparc /tmp/k-sparc
```

The links are used only during the build. Remove them afterwards if you like.

Time on the test machine: about 3 minutes for i386, 2 for m68k and 2 for SPARC. The script prints a line after every 50 commands.
The first command that fails ends the build and is shown with its messages.

## 4. Check the result

The kernel is `mach_kernel` in the output directory. `build.sh` compares its size and `sum` with the
original and ends with `SAME size … and sum …` or `DIFFERENT …`:

| Kernel | Size (bytes) | `sum` | SHA-256 (for another computer) |
|---|---|---|---|
| i386 | 1,117,920 | 44051 1092 | `33469393c0843fc741942c3ae9d91d838467d72abd647dcf2e5bf499a3f14890` |
| m68k | 832,196 | 44939 813 | `dff6c51c952add68ce326d861150df799737b9476bad95e51976b36683ba5d75` |
| SPARC | 1,441,656 | 12670 1408 | `287ababa091f5f64b42cad2d289f0e828d88127cba858ba8fe440f88ae65b8e1` |

`sum` is a weak check. If you have the original kernel, compare every byte:

```sh
cmp /tmp/k-x86/mach_kernel /mach_kernel && echo identical
```

The i386 original is `/mach_kernel` of an Intel installation with the same `sum`. The m68k and SPARC originals
are inside the `mach_kernel` of the OPENSTEP 4.2J install CD, which holds all three; take one out with
`lipo mach_kernel -thin m68k -output original.m68k` (or `sparc`).

## 5. Using the kernel

`build.sh` installs nothing. `HOWTOUSE.md` (Korean) describes the use in QEMU. The i386 kernel, like
the original, needs a 12-byte change to boot in this project's QEMU; the tool for that is a Python script
for the host computer (`HOWTOCOMPILE.md`, section 8). The kernels built here were tested in QEMU, not on
real machines (`09_validation/regression/L4_QEMU_TESTS.md`).

## 6. If something goes wrong

| Message | What to do |
|---|---|
| `no /lib/sparc/cc1obj` (or `m68k`) | Install the developer tools with support for that architecture. |
| `warning: … is not the tool this build was tested with` | The kernel may differ. Check `cc -v` and the table in section 1. |
| `… must be a link to this build` | Make the link as printed, then give the same command again. |
| `… exists; give a new directory` | A build never continues in an old directory. Remove it or choose another. |
| `cannot copy …` | A file is missing. Unpack the archive again with `gnutar`. |
| `DIFFERENT from the original` | If the sources are unchanged, check the tools (section 1). If you changed them, this is expected. |

In the output directory, `commands.log` lists the commands and `messages.log` holds the compiler's messages.
Warnings from the compiler are normal.

## 7. The files

| File in `08_build/native/` | Content |
|---|---|
| `build.sh` | the build script, for the `/bin/sh` of OPENSTEP 4.2 |
| `x86.*`, `m68k.*`, `sparc.*` | `.dirs`: directories to make; `.files`: where each source file goes; `.cmds`: the compile and link commands |
| `headers/` | the m68k and SPARC headers of the OPENSTEP 4.2 SDK that the build reads |
| `PROVENANCE.tsv` | the origin and SHA-256 of each file in `headers/` |

The `.dirs`, `.files` and `.cmds` files are generated by `10_tools/reconstruction/native_build.py`. Each
architecture's list names the exact files of `07_kernel` it uses, so an edit there is picked up by the next
build; a new source file must be added to the lists.

The OPENSTEP SDK headers (`07_kernel/nextdev/`, `08_build/native/headers/`, and parts of
`07_kernel/nextdev_private/`) are the work of NeXT and others and keep the notices they came with. This
project gives no licence for them.
