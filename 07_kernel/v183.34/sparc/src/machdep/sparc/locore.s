! locore.s -- the SPARC kernel front [0xf0002000, 0xf0005248): the trap table _scb, start, trap and window handling: a
! reconstruction generated from the original SPARC mach_kernel bytes by 10_tools/reconstruction/m4_sparc_locore.py (plan 942,
! D024, D237, D255); project text, not recovered original source.  Canonical instruction forms; L<address> labels name the
! original addresses; the words 0xf0003000-0xf000303f are data.
	.text
	.align 2
	.globl _DVMA
_DVMA = 0xfff00000	! absolute in the original: the DVMA window
	.globl _scb
	.globl _start
	.globl _zeros
	.globl _trapinfo
	.globl _romp
	.globl _dvec
	.globl _bootops
	.globl _nwindows
	.globl entry
	.globl _return_with_state
	.globl _sys_trap
	.globl sys_trap
	.globl st_chk_flt
	.globl sys_rtt
	.globl sr_chk_flt
	.globl syscall
	.globl machcall
	.globl fault
	.globl interrupt
	.globl level10
	.globl _flush_windows
	.globl _reset_windows
	.globl _flush_user_windows
	.globl _trash_user_windows
	.globl _montrap
	.globl _trap_ff_tcode
	.globl _trap_fe_tcode
	.globl mon_breakpoint_vec
	.globl _kadb_tcode
	.globl _set_auxioreg
	.globl _get_mmu_entry
	.globl _get_iommu_entry
_scb:
_start:
Lf0002000:
	ba Lf0003040	! f0002000 10800410
	nop	! f0002004 01000000
	nop	! f0002008 01000000
	nop	! f000200c 01000000
	rd %psr,%l0	! f0002010 a1480000
	sethi %hi(Lf0003170),%l3	! f0002014 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002018 81c4e170
	or %g0,513,%l4	! f000201c a8102201
	rd %psr,%l0	! f0002020 a1480000
	sethi %hi(multiply_check),%l3	! f0002024 273c001b
	jmpl %l3+%lo(multiply_check),%g0	! f0002028 81c4e388
	or %g0,0,%l4	! f000202c a8102000
	rd %psr,%l0	! f0002030 a1480000
	sethi %hi(Lf0003170),%l3	! f0002034 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002038 81c4e170
	or %g0,3,%l4	! f000203c a8102003
	rd %psr,%l0	! f0002040 a1480000
	sethi %hi(Lf0003170),%l3	! f0002044 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002048 81c4e170
	or %g0,4,%l4	! f000204c a8102004
	rd %psr,%l0	! f0002050 a1480000
	sethi %hi(window_overflow),%l3	! f0002054 273c0259
	jmpl %l3+%lo(window_overflow),%g0	! f0002058 81c4e3ac
	or %g0,0,%l4	! f000205c a8102000
	rd %psr,%l0	! f0002060 a1480000
	sethi %hi(window_underflow),%l3	! f0002064 273c025d
	jmpl %l3+%lo(window_underflow),%g0	! f0002068 81c4e11c
	or %g0,0,%l4	! f000206c a8102000
	rd %psr,%l0	! f0002070 a1480000
	sethi %hi(Lf0003170),%l3	! f0002074 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002078 81c4e170
	or %g0,7,%l4	! f000207c a8102007
	rd %psr,%l0	! f0002080 a1480000
	sethi %hi(Lf0003170),%l3	! f0002084 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002088 81c4e170
	or %g0,8,%l4	! f000208c a8102008
	rd %psr,%l0	! f0002090 a1480000
	sethi %hi(Lf0003170),%l3	! f0002094 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002098 81c4e170
	or %g0,521,%l4	! f000209c a8102209
	rd %psr,%l0	! f00020a0 a1480000
	sethi %hi(Lf0003170),%l3	! f00020a4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00020a8 81c4e170
	or %g0,10,%l4	! f00020ac a810200a
	rd %psr,%l0	! f00020b0 a1480000
	sethi %hi(Lf0003170),%l3	! f00020b4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00020b8 81c4e170
	or %g0,11,%l4	! f00020bc a810200b
	rd %psr,%l0	! f00020c0 a1480000
	sethi %hi(Lf0003170),%l3	! f00020c4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00020c8 81c4e170
	or %g0,12,%l4	! f00020cc a810200c
	rd %psr,%l0	! f00020d0 a1480000
	sethi %hi(Lf0003170),%l3	! f00020d4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00020d8 81c4e170
	or %g0,13,%l4	! f00020dc a810200d
	rd %psr,%l0	! f00020e0 a1480000
	sethi %hi(Lf0003170),%l3	! f00020e4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00020e8 81c4e170
	or %g0,14,%l4	! f00020ec a810200e
	rd %psr,%l0	! f00020f0 a1480000
	sethi %hi(Lf0003170),%l3	! f00020f4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00020f8 81c4e170
	or %g0,15,%l4	! f00020fc a810200f
	rd %psr,%l0	! f0002100 a1480000
	sethi %hi(Lf0003170),%l3	! f0002104 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002108 81c4e170
	or %g0,16,%l4	! f000210c a8102010
	rd %psr,%l0	! f0002110 a1480000
	sethi %hi(Lf0003170),%l3	! f0002114 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002118 81c4e170
	or %g0,257,%l4	! f000211c a8102101
	rd %psr,%l0	! f0002120 a1480000
	sethi %hi(Lf0003170),%l3	! f0002124 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002128 81c4e170
	or %g0,258,%l4	! f000212c a8102102
	rd %psr,%l0	! f0002130 a1480000
	sethi %hi(Lf0003170),%l3	! f0002134 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002138 81c4e170
	or %g0,259,%l4	! f000213c a8102103
	rd %psr,%l0	! f0002140 a1480000
	sethi %hi(Lf0003170),%l3	! f0002144 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002148 81c4e170
	or %g0,260,%l4	! f000214c a8102104
	rd %psr,%l0	! f0002150 a1480000
	sethi %hi(Lf0003170),%l3	! f0002154 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002158 81c4e170
	or %g0,261,%l4	! f000215c a8102105
	rd %psr,%l0	! f0002160 a1480000
	sethi %hi(Lf0003170),%l3	! f0002164 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002168 81c4e170
	or %g0,262,%l4	! f000216c a8102106
	rd %psr,%l0	! f0002170 a1480000
	sethi %hi(Lf0003170),%l3	! f0002174 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002178 81c4e170
	or %g0,263,%l4	! f000217c a8102107
	rd %psr,%l0	! f0002180 a1480000
	sethi %hi(Lf0003170),%l3	! f0002184 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002188 81c4e170
	or %g0,264,%l4	! f000218c a8102108
	rd %psr,%l0	! f0002190 a1480000
	sethi %hi(Lf0003170),%l3	! f0002194 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002198 81c4e170
	or %g0,265,%l4	! f000219c a8102109
	rd %psr,%l0	! f00021a0 a1480000
	sethi %hi(Lf0003170),%l3	! f00021a4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00021a8 81c4e170
	or %g0,266,%l4	! f00021ac a810210a
	rd %psr,%l0	! f00021b0 a1480000
	sethi %hi(Lf0003170),%l3	! f00021b4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00021b8 81c4e170
	or %g0,267,%l4	! f00021bc a810210b
	rd %psr,%l0	! f00021c0 a1480000
	sethi %hi(Lf0003170),%l3	! f00021c4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00021c8 81c4e170
	or %g0,268,%l4	! f00021cc a810210c
	rd %psr,%l0	! f00021d0 a1480000
	sethi %hi(Lf0003170),%l3	! f00021d4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00021d8 81c4e170
	or %g0,269,%l4	! f00021dc a810210d
	rd %psr,%l0	! f00021e0 a1480000
	sethi %hi(Lf0003170),%l3	! f00021e4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00021e8 81c4e170
	or %g0,270,%l4	! f00021ec a810210e
	rd %psr,%l0	! f00021f0 a1480000
	sethi %hi(Lf0003170),%l3	! f00021f4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00021f8 81c4e170
	or %g0,271,%l4	! f00021fc a810210f
	rd %psr,%l0	! f0002200 a1480000
	sethi %hi(Lf0003170),%l3	! f0002204 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002208 81c4e170
	or %g0,32,%l4	! f000220c a8102020
	rd %psr,%l0	! f0002210 a1480000
	sethi %hi(Lf0003170),%l3	! f0002214 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002218 81c4e170
	or %g0,545,%l4	! f000221c a8102221
	rd %psr,%l0	! f0002220 a1480000
	sethi %hi(Lf0003170),%l3	! f0002224 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002228 81c4e170
	or %g0,34,%l4	! f000222c a8102022
	rd %psr,%l0	! f0002230 a1480000
	sethi %hi(Lf0003170),%l3	! f0002234 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002238 81c4e170
	or %g0,35,%l4	! f000223c a8102023
	rd %psr,%l0	! f0002240 a1480000
	sethi %hi(Lf0003170),%l3	! f0002244 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002248 81c4e170
	or %g0,36,%l4	! f000224c a8102024
	rd %psr,%l0	! f0002250 a1480000
	sethi %hi(Lf0003170),%l3	! f0002254 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002258 81c4e170
	or %g0,37,%l4	! f000225c a8102025
	rd %psr,%l0	! f0002260 a1480000
	sethi %hi(Lf0003170),%l3	! f0002264 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002268 81c4e170
	or %g0,38,%l4	! f000226c a8102026
	rd %psr,%l0	! f0002270 a1480000
	sethi %hi(Lf0003170),%l3	! f0002274 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002278 81c4e170
	or %g0,39,%l4	! f000227c a8102027
	rd %psr,%l0	! f0002280 a1480000
	sethi %hi(Lf0003170),%l3	! f0002284 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002288 81c4e170
	or %g0,40,%l4	! f000228c a8102028
	rd %psr,%l0	! f0002290 a1480000
	sethi %hi(Lf0003170),%l3	! f0002294 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002298 81c4e170
	or %g0,553,%l4	! f000229c a8102229
	rd %psr,%l0	! f00022a0 a1480000
	sethi %hi(Lf0003170),%l3	! f00022a4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00022a8 81c4e170
	or %g0,42,%l4	! f00022ac a810202a
	rd %psr,%l0	! f00022b0 a1480000
	sethi %hi(Lf0003170),%l3	! f00022b4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00022b8 81c4e170
	or %g0,43,%l4	! f00022bc a810202b
	rd %psr,%l0	! f00022c0 a1480000
	sethi %hi(Lf0003170),%l3	! f00022c4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00022c8 81c4e170
	or %g0,44,%l4	! f00022cc a810202c
	rd %psr,%l0	! f00022d0 a1480000
	sethi %hi(Lf0003170),%l3	! f00022d4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00022d8 81c4e170
	or %g0,45,%l4	! f00022dc a810202d
	rd %psr,%l0	! f00022e0 a1480000
	sethi %hi(Lf0003170),%l3	! f00022e4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00022e8 81c4e170
	or %g0,46,%l4	! f00022ec a810202e
	rd %psr,%l0	! f00022f0 a1480000
	sethi %hi(Lf0003170),%l3	! f00022f4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00022f8 81c4e170
	or %g0,47,%l4	! f00022fc a810202f
	rd %psr,%l0	! f0002300 a1480000
	sethi %hi(Lf0003170),%l3	! f0002304 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002308 81c4e170
	or %g0,48,%l4	! f000230c a8102030
	rd %psr,%l0	! f0002310 a1480000
	sethi %hi(Lf0003170),%l3	! f0002314 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002318 81c4e170
	or %g0,49,%l4	! f000231c a8102031
	rd %psr,%l0	! f0002320 a1480000
	sethi %hi(Lf0003170),%l3	! f0002324 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002328 81c4e170
	or %g0,50,%l4	! f000232c a8102032
	rd %psr,%l0	! f0002330 a1480000
	sethi %hi(Lf0003170),%l3	! f0002334 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002338 81c4e170
	or %g0,51,%l4	! f000233c a8102033
	rd %psr,%l0	! f0002340 a1480000
	sethi %hi(Lf0003170),%l3	! f0002344 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002348 81c4e170
	or %g0,52,%l4	! f000234c a8102034
	rd %psr,%l0	! f0002350 a1480000
	sethi %hi(Lf0003170),%l3	! f0002354 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002358 81c4e170
	or %g0,53,%l4	! f000235c a8102035
	rd %psr,%l0	! f0002360 a1480000
	sethi %hi(Lf0003170),%l3	! f0002364 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002368 81c4e170
	or %g0,54,%l4	! f000236c a8102036
	rd %psr,%l0	! f0002370 a1480000
	sethi %hi(Lf0003170),%l3	! f0002374 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002378 81c4e170
	or %g0,55,%l4	! f000237c a8102037
	rd %psr,%l0	! f0002380 a1480000
	sethi %hi(Lf0003170),%l3	! f0002384 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002388 81c4e170
	or %g0,56,%l4	! f000238c a8102038
	rd %psr,%l0	! f0002390 a1480000
	sethi %hi(Lf0003170),%l3	! f0002394 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002398 81c4e170
	or %g0,57,%l4	! f000239c a8102039
	rd %psr,%l0	! f00023a0 a1480000
	sethi %hi(Lf0003170),%l3	! f00023a4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00023a8 81c4e170
	or %g0,58,%l4	! f00023ac a810203a
	rd %psr,%l0	! f00023b0 a1480000
	sethi %hi(Lf0003170),%l3	! f00023b4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00023b8 81c4e170
	or %g0,59,%l4	! f00023bc a810203b
	rd %psr,%l0	! f00023c0 a1480000
	sethi %hi(Lf0003170),%l3	! f00023c4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00023c8 81c4e170
	or %g0,60,%l4	! f00023cc a810203c
	rd %psr,%l0	! f00023d0 a1480000
	sethi %hi(Lf0003170),%l3	! f00023d4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00023d8 81c4e170
	or %g0,61,%l4	! f00023dc a810203d
	rd %psr,%l0	! f00023e0 a1480000
	sethi %hi(Lf0003170),%l3	! f00023e4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00023e8 81c4e170
	or %g0,62,%l4	! f00023ec a810203e
	rd %psr,%l0	! f00023f0 a1480000
	sethi %hi(Lf0003170),%l3	! f00023f4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00023f8 81c4e170
	or %g0,63,%l4	! f00023fc a810203f
	rd %psr,%l0	! f0002400 a1480000
	sethi %hi(Lf0003170),%l3	! f0002404 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002408 81c4e170
	or %g0,64,%l4	! f000240c a8102040
	rd %psr,%l0	! f0002410 a1480000
	sethi %hi(Lf0003170),%l3	! f0002414 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002418 81c4e170
	or %g0,65,%l4	! f000241c a8102041
	rd %psr,%l0	! f0002420 a1480000
	sethi %hi(Lf0003170),%l3	! f0002424 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002428 81c4e170
	or %g0,66,%l4	! f000242c a8102042
	rd %psr,%l0	! f0002430 a1480000
	sethi %hi(Lf0003170),%l3	! f0002434 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002438 81c4e170
	or %g0,67,%l4	! f000243c a8102043
	rd %psr,%l0	! f0002440 a1480000
	sethi %hi(Lf0003170),%l3	! f0002444 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002448 81c4e170
	or %g0,68,%l4	! f000244c a8102044
	rd %psr,%l0	! f0002450 a1480000
	sethi %hi(Lf0003170),%l3	! f0002454 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002458 81c4e170
	or %g0,69,%l4	! f000245c a8102045
	rd %psr,%l0	! f0002460 a1480000
	sethi %hi(Lf0003170),%l3	! f0002464 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002468 81c4e170
	or %g0,70,%l4	! f000246c a8102046
	rd %psr,%l0	! f0002470 a1480000
	sethi %hi(Lf0003170),%l3	! f0002474 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002478 81c4e170
	or %g0,71,%l4	! f000247c a8102047
	rd %psr,%l0	! f0002480 a1480000
	sethi %hi(Lf0003170),%l3	! f0002484 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002488 81c4e170
	or %g0,72,%l4	! f000248c a8102048
	rd %psr,%l0	! f0002490 a1480000
	sethi %hi(Lf0003170),%l3	! f0002494 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002498 81c4e170
	or %g0,73,%l4	! f000249c a8102049
	rd %psr,%l0	! f00024a0 a1480000
	sethi %hi(Lf0003170),%l3	! f00024a4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00024a8 81c4e170
	or %g0,74,%l4	! f00024ac a810204a
	rd %psr,%l0	! f00024b0 a1480000
	sethi %hi(Lf0003170),%l3	! f00024b4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00024b8 81c4e170
	or %g0,75,%l4	! f00024bc a810204b
	rd %psr,%l0	! f00024c0 a1480000
	sethi %hi(Lf0003170),%l3	! f00024c4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00024c8 81c4e170
	or %g0,76,%l4	! f00024cc a810204c
	rd %psr,%l0	! f00024d0 a1480000
	sethi %hi(Lf0003170),%l3	! f00024d4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00024d8 81c4e170
	or %g0,77,%l4	! f00024dc a810204d
	rd %psr,%l0	! f00024e0 a1480000
	sethi %hi(Lf0003170),%l3	! f00024e4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00024e8 81c4e170
	or %g0,78,%l4	! f00024ec a810204e
	rd %psr,%l0	! f00024f0 a1480000
	sethi %hi(Lf0003170),%l3	! f00024f4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00024f8 81c4e170
	or %g0,79,%l4	! f00024fc a810204f
	rd %psr,%l0	! f0002500 a1480000
	sethi %hi(Lf0003170),%l3	! f0002504 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002508 81c4e170
	or %g0,80,%l4	! f000250c a8102050
	rd %psr,%l0	! f0002510 a1480000
	sethi %hi(Lf0003170),%l3	! f0002514 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002518 81c4e170
	or %g0,81,%l4	! f000251c a8102051
	rd %psr,%l0	! f0002520 a1480000
	sethi %hi(Lf0003170),%l3	! f0002524 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002528 81c4e170
	or %g0,82,%l4	! f000252c a8102052
	rd %psr,%l0	! f0002530 a1480000
	sethi %hi(Lf0003170),%l3	! f0002534 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002538 81c4e170
	or %g0,83,%l4	! f000253c a8102053
	rd %psr,%l0	! f0002540 a1480000
	sethi %hi(Lf0003170),%l3	! f0002544 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002548 81c4e170
	or %g0,84,%l4	! f000254c a8102054
	rd %psr,%l0	! f0002550 a1480000
	sethi %hi(Lf0003170),%l3	! f0002554 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002558 81c4e170
	or %g0,85,%l4	! f000255c a8102055
	rd %psr,%l0	! f0002560 a1480000
	sethi %hi(Lf0003170),%l3	! f0002564 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002568 81c4e170
	or %g0,86,%l4	! f000256c a8102056
	rd %psr,%l0	! f0002570 a1480000
	sethi %hi(Lf0003170),%l3	! f0002574 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002578 81c4e170
	or %g0,87,%l4	! f000257c a8102057
	rd %psr,%l0	! f0002580 a1480000
	sethi %hi(Lf0003170),%l3	! f0002584 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002588 81c4e170
	or %g0,88,%l4	! f000258c a8102058
	rd %psr,%l0	! f0002590 a1480000
	sethi %hi(Lf0003170),%l3	! f0002594 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002598 81c4e170
	or %g0,89,%l4	! f000259c a8102059
	rd %psr,%l0	! f00025a0 a1480000
	sethi %hi(Lf0003170),%l3	! f00025a4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00025a8 81c4e170
	or %g0,90,%l4	! f00025ac a810205a
	rd %psr,%l0	! f00025b0 a1480000
	sethi %hi(Lf0003170),%l3	! f00025b4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00025b8 81c4e170
	or %g0,91,%l4	! f00025bc a810205b
	rd %psr,%l0	! f00025c0 a1480000
	sethi %hi(Lf0003170),%l3	! f00025c4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00025c8 81c4e170
	or %g0,92,%l4	! f00025cc a810205c
	rd %psr,%l0	! f00025d0 a1480000
	sethi %hi(Lf0003170),%l3	! f00025d4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00025d8 81c4e170
	or %g0,93,%l4	! f00025dc a810205d
	rd %psr,%l0	! f00025e0 a1480000
	sethi %hi(Lf0003170),%l3	! f00025e4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00025e8 81c4e170
	or %g0,94,%l4	! f00025ec a810205e
	rd %psr,%l0	! f00025f0 a1480000
	sethi %hi(Lf0003170),%l3	! f00025f4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00025f8 81c4e170
	or %g0,95,%l4	! f00025fc a810205f
	rd %psr,%l0	! f0002600 a1480000
	sethi %hi(Lf0003170),%l3	! f0002604 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002608 81c4e170
	or %g0,96,%l4	! f000260c a8102060
	rd %psr,%l0	! f0002610 a1480000
	sethi %hi(Lf0003170),%l3	! f0002614 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002618 81c4e170
	or %g0,97,%l4	! f000261c a8102061
	rd %psr,%l0	! f0002620 a1480000
	sethi %hi(Lf0003170),%l3	! f0002624 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002628 81c4e170
	or %g0,98,%l4	! f000262c a8102062
	rd %psr,%l0	! f0002630 a1480000
	sethi %hi(Lf0003170),%l3	! f0002634 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002638 81c4e170
	or %g0,99,%l4	! f000263c a8102063
	rd %psr,%l0	! f0002640 a1480000
	sethi %hi(Lf0003170),%l3	! f0002644 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002648 81c4e170
	or %g0,100,%l4	! f000264c a8102064
	rd %psr,%l0	! f0002650 a1480000
	sethi %hi(Lf0003170),%l3	! f0002654 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002658 81c4e170
	or %g0,101,%l4	! f000265c a8102065
	rd %psr,%l0	! f0002660 a1480000
	sethi %hi(Lf0003170),%l3	! f0002664 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002668 81c4e170
	or %g0,102,%l4	! f000266c a8102066
	rd %psr,%l0	! f0002670 a1480000
	sethi %hi(Lf0003170),%l3	! f0002674 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002678 81c4e170
	or %g0,103,%l4	! f000267c a8102067
	rd %psr,%l0	! f0002680 a1480000
	sethi %hi(Lf0003170),%l3	! f0002684 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002688 81c4e170
	or %g0,104,%l4	! f000268c a8102068
	rd %psr,%l0	! f0002690 a1480000
	sethi %hi(Lf0003170),%l3	! f0002694 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002698 81c4e170
	or %g0,105,%l4	! f000269c a8102069
	rd %psr,%l0	! f00026a0 a1480000
	sethi %hi(Lf0003170),%l3	! f00026a4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00026a8 81c4e170
	or %g0,106,%l4	! f00026ac a810206a
	rd %psr,%l0	! f00026b0 a1480000
	sethi %hi(Lf0003170),%l3	! f00026b4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00026b8 81c4e170
	or %g0,107,%l4	! f00026bc a810206b
	rd %psr,%l0	! f00026c0 a1480000
	sethi %hi(Lf0003170),%l3	! f00026c4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00026c8 81c4e170
	or %g0,108,%l4	! f00026cc a810206c
	rd %psr,%l0	! f00026d0 a1480000
	sethi %hi(Lf0003170),%l3	! f00026d4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00026d8 81c4e170
	or %g0,109,%l4	! f00026dc a810206d
	rd %psr,%l0	! f00026e0 a1480000
	sethi %hi(Lf0003170),%l3	! f00026e4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00026e8 81c4e170
	or %g0,110,%l4	! f00026ec a810206e
	rd %psr,%l0	! f00026f0 a1480000
	sethi %hi(Lf0003170),%l3	! f00026f4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00026f8 81c4e170
	or %g0,111,%l4	! f00026fc a810206f
	rd %psr,%l0	! f0002700 a1480000
	sethi %hi(Lf0003170),%l3	! f0002704 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002708 81c4e170
	or %g0,112,%l4	! f000270c a8102070
	rd %psr,%l0	! f0002710 a1480000
	sethi %hi(Lf0003170),%l3	! f0002714 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002718 81c4e170
	or %g0,113,%l4	! f000271c a8102071
	rd %psr,%l0	! f0002720 a1480000
	sethi %hi(Lf0003170),%l3	! f0002724 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002728 81c4e170
	or %g0,114,%l4	! f000272c a8102072
	rd %psr,%l0	! f0002730 a1480000
	sethi %hi(Lf0003170),%l3	! f0002734 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002738 81c4e170
	or %g0,115,%l4	! f000273c a8102073
	rd %psr,%l0	! f0002740 a1480000
	sethi %hi(Lf0003170),%l3	! f0002744 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002748 81c4e170
	or %g0,116,%l4	! f000274c a8102074
	rd %psr,%l0	! f0002750 a1480000
	sethi %hi(Lf0003170),%l3	! f0002754 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002758 81c4e170
	or %g0,117,%l4	! f000275c a8102075
	rd %psr,%l0	! f0002760 a1480000
	sethi %hi(Lf0003170),%l3	! f0002764 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002768 81c4e170
	or %g0,118,%l4	! f000276c a8102076
	rd %psr,%l0	! f0002770 a1480000
	sethi %hi(Lf0003170),%l3	! f0002774 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002778 81c4e170
	or %g0,119,%l4	! f000277c a8102077
	rd %psr,%l0	! f0002780 a1480000
	sethi %hi(Lf0003170),%l3	! f0002784 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002788 81c4e170
	or %g0,120,%l4	! f000278c a8102078
	rd %psr,%l0	! f0002790 a1480000
	sethi %hi(Lf0003170),%l3	! f0002794 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002798 81c4e170
	or %g0,121,%l4	! f000279c a8102079
	rd %psr,%l0	! f00027a0 a1480000
	sethi %hi(Lf0003170),%l3	! f00027a4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00027a8 81c4e170
	or %g0,122,%l4	! f00027ac a810207a
	rd %psr,%l0	! f00027b0 a1480000
	sethi %hi(Lf0003170),%l3	! f00027b4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00027b8 81c4e170
	or %g0,123,%l4	! f00027bc a810207b
	rd %psr,%l0	! f00027c0 a1480000
	sethi %hi(Lf0003170),%l3	! f00027c4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00027c8 81c4e170
	or %g0,124,%l4	! f00027cc a810207c
	rd %psr,%l0	! f00027d0 a1480000
	sethi %hi(Lf0003170),%l3	! f00027d4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00027d8 81c4e170
	or %g0,125,%l4	! f00027dc a810207d
	rd %psr,%l0	! f00027e0 a1480000
	sethi %hi(Lf0003170),%l3	! f00027e4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00027e8 81c4e170
	or %g0,126,%l4	! f00027ec a810207e
	rd %psr,%l0	! f00027f0 a1480000
	sethi %hi(Lf0003170),%l3	! f00027f4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00027f8 81c4e170
	or %g0,127,%l4	! f00027fc a810207f
	rd %psr,%l0	! f0002800 a1480000
	sethi %hi(Lf0003170),%l3	! f0002804 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002808 81c4e170
	or %g0,128,%l4	! f000280c a8102080
	rd %psr,%l0	! f0002810 a1480000
	sethi %hi(Lf0003170),%l3	! f0002814 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002818 81c4e170
	or %g0,129,%l4	! f000281c a8102081
	rd %psr,%l0	! f0002820 a1480000
	sethi %hi(Lf0003170),%l3	! f0002824 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002828 81c4e170
	or %g0,130,%l4	! f000282c a8102082
	rd %psr,%l0	! f0002830 a1480000
	sethi %hi(Lf0003170),%l3	! f0002834 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002838 81c4e170
	or %g0,131,%l4	! f000283c a8102083
	rd %psr,%l0	! f0002840 a1480000
	sethi %hi(Lf0004fdc),%l3	! f0002844 273c0013
	jmpl %l3+%lo(Lf0004fdc),%g0	! f0002848 81c4e3dc
	or %g0,0,%l4	! f000284c a8102000
	rd %psr,%l0	! f0002850 a1480000
	sethi %hi(Lf0003170),%l3	! f0002854 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002858 81c4e170
	or %g0,133,%l4	! f000285c a8102085
	rd %psr,%l0	! f0002860 a1480000
	sethi %hi(Lf0005140),%l3	! f0002864 273c0014
	jmpl %l3+%lo(Lf0005140),%g0	! f0002868 81c4e140
	or %g0,0,%l4	! f000286c a8102000
	rd %psr,%l0	! f0002870 a1480000
	sethi %hi(Lf0003170),%l3	! f0002874 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002878 81c4e170
	or %g0,135,%l4	! f000287c a8102087
	rd %psr,%l0	! f0002880 a1480000
	sethi %hi(Lf0003170),%l3	! f0002884 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002888 81c4e170
	or %g0,136,%l4	! f000288c a8102088
	rd %psr,%l0	! f0002890 a1480000
	sethi %hi(Lf0003170),%l3	! f0002894 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002898 81c4e170
	or %g0,137,%l4	! f000289c a8102089
	rd %psr,%l0	! f00028a0 a1480000
	sethi %hi(Lf0003170),%l3	! f00028a4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00028a8 81c4e170
	or %g0,138,%l4	! f00028ac a810208a
	rd %psr,%l0	! f00028b0 a1480000
	sethi %hi(Lf0003170),%l3	! f00028b4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00028b8 81c4e170
	or %g0,139,%l4	! f00028bc a810208b
	rd %psr,%l0	! f00028c0 a1480000
	sethi %hi(Lf0003170),%l3	! f00028c4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00028c8 81c4e170
	or %g0,140,%l4	! f00028cc a810208c
	rd %psr,%l0	! f00028d0 a1480000
	sethi %hi(Lf0003170),%l3	! f00028d4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00028d8 81c4e170
	or %g0,141,%l4	! f00028dc a810208d
	rd %psr,%l0	! f00028e0 a1480000
	sethi %hi(Lf0003170),%l3	! f00028e4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00028e8 81c4e170
	or %g0,142,%l4	! f00028ec a810208e
	rd %psr,%l0	! f00028f0 a1480000
	sethi %hi(Lf0003170),%l3	! f00028f4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00028f8 81c4e170
	or %g0,143,%l4	! f00028fc a810208f
	rd %psr,%l0	! f0002900 a1480000
	sethi %hi(Lf0003170),%l3	! f0002904 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002908 81c4e170
	or %g0,144,%l4	! f000290c a8102090
	rd %psr,%l0	! f0002910 a1480000
	sethi %hi(Lf0003170),%l3	! f0002914 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002918 81c4e170
	or %g0,145,%l4	! f000291c a8102091
	rd %psr,%l0	! f0002920 a1480000
	sethi %hi(Lf0003170),%l3	! f0002924 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002928 81c4e170
	or %g0,146,%l4	! f000292c a8102092
	rd %psr,%l0	! f0002930 a1480000
	sethi %hi(Lf0003170),%l3	! f0002934 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002938 81c4e170
	or %g0,147,%l4	! f000293c a8102093
	rd %psr,%l0	! f0002940 a1480000
	sethi %hi(Lf0003170),%l3	! f0002944 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002948 81c4e170
	or %g0,148,%l4	! f000294c a8102094
	rd %psr,%l0	! f0002950 a1480000
	sethi %hi(Lf0003170),%l3	! f0002954 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002958 81c4e170
	or %g0,149,%l4	! f000295c a8102095
	rd %psr,%l0	! f0002960 a1480000
	sethi %hi(Lf0003170),%l3	! f0002964 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002968 81c4e170
	or %g0,150,%l4	! f000296c a8102096
	rd %psr,%l0	! f0002970 a1480000
	sethi %hi(Lf0003170),%l3	! f0002974 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002978 81c4e170
	or %g0,151,%l4	! f000297c a8102097
	rd %psr,%l0	! f0002980 a1480000
	sethi %hi(Lf0003170),%l3	! f0002984 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002988 81c4e170
	or %g0,152,%l4	! f000298c a8102098
	rd %psr,%l0	! f0002990 a1480000
	sethi %hi(Lf0003170),%l3	! f0002994 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002998 81c4e170
	or %g0,153,%l4	! f000299c a8102099
	rd %psr,%l0	! f00029a0 a1480000
	sethi %hi(Lf0003170),%l3	! f00029a4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00029a8 81c4e170
	or %g0,154,%l4	! f00029ac a810209a
	rd %psr,%l0	! f00029b0 a1480000
	sethi %hi(Lf0003170),%l3	! f00029b4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00029b8 81c4e170
	or %g0,155,%l4	! f00029bc a810209b
	rd %psr,%l0	! f00029c0 a1480000
	sethi %hi(Lf0003170),%l3	! f00029c4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00029c8 81c4e170
	or %g0,156,%l4	! f00029cc a810209c
	rd %psr,%l0	! f00029d0 a1480000
	sethi %hi(Lf0003170),%l3	! f00029d4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00029d8 81c4e170
	or %g0,157,%l4	! f00029dc a810209d
	rd %psr,%l0	! f00029e0 a1480000
	sethi %hi(Lf0003170),%l3	! f00029e4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00029e8 81c4e170
	or %g0,158,%l4	! f00029ec a810209e
	rd %psr,%l0	! f00029f0 a1480000
	sethi %hi(Lf0003170),%l3	! f00029f4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00029f8 81c4e170
	or %g0,159,%l4	! f00029fc a810209f
	rd %psr,%l0	! f0002a00 a1480000
	sethi %hi(Lf0005108),%l3	! f0002a04 273c0014
	jmpl %l3+%lo(Lf0005108),%g0	! f0002a08 81c4e108
	or %g0,0,%l4	! f0002a0c a8102000
	rd %psr,%l0	! f0002a10 a1480000
	sethi %hi(Lf0005118),%l3	! f0002a14 273c0014
	jmpl %l3+%lo(Lf0005118),%g0	! f0002a18 81c4e118
	or %g0,0,%l4	! f0002a1c a8102000
	rd %psr,%l0	! f0002a20 a1480000
	sethi %hi(Lf0003170),%l3	! f0002a24 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002a28 81c4e170
	or %g0,162,%l4	! f0002a2c a81020a2
	rd %psr,%l0	! f0002a30 a1480000
	sethi %hi(Lf0003170),%l3	! f0002a34 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002a38 81c4e170
	or %g0,163,%l4	! f0002a3c a81020a3
	rd %psr,%l0	! f0002a40 a1480000
	sethi %hi(Lf0003170),%l3	! f0002a44 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002a48 81c4e170
	or %g0,164,%l4	! f0002a4c a81020a4
	rd %psr,%l0	! f0002a50 a1480000
	sethi %hi(Lf0003170),%l3	! f0002a54 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002a58 81c4e170
	or %g0,165,%l4	! f0002a5c a81020a5
	rd %psr,%l0	! f0002a60 a1480000
	sethi %hi(Lf0003170),%l3	! f0002a64 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002a68 81c4e170
	or %g0,166,%l4	! f0002a6c a81020a6
	rd %psr,%l0	! f0002a70 a1480000
	sethi %hi(Lf0003170),%l3	! f0002a74 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002a78 81c4e170
	or %g0,167,%l4	! f0002a7c a81020a7
	rd %psr,%l0	! f0002a80 a1480000
	sethi %hi(Lf0003170),%l3	! f0002a84 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002a88 81c4e170
	or %g0,168,%l4	! f0002a8c a81020a8
	rd %psr,%l0	! f0002a90 a1480000
	sethi %hi(Lf0003170),%l3	! f0002a94 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002a98 81c4e170
	or %g0,169,%l4	! f0002a9c a81020a9
	rd %psr,%l0	! f0002aa0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002aa4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002aa8 81c4e170
	or %g0,170,%l4	! f0002aac a81020aa
	rd %psr,%l0	! f0002ab0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002ab4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002ab8 81c4e170
	or %g0,171,%l4	! f0002abc a81020ab
	rd %psr,%l0	! f0002ac0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002ac4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002ac8 81c4e170
	or %g0,172,%l4	! f0002acc a81020ac
	rd %psr,%l0	! f0002ad0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002ad4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002ad8 81c4e170
	or %g0,173,%l4	! f0002adc a81020ad
	rd %psr,%l0	! f0002ae0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002ae4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002ae8 81c4e170
	or %g0,174,%l4	! f0002aec a81020ae
	rd %psr,%l0	! f0002af0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002af4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002af8 81c4e170
	or %g0,175,%l4	! f0002afc a81020af
	rd %psr,%l0	! f0002b00 a1480000
	sethi %hi(Lf0003170),%l3	! f0002b04 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002b08 81c4e170
	or %g0,176,%l4	! f0002b0c a81020b0
	rd %psr,%l0	! f0002b10 a1480000
	sethi %hi(Lf0003170),%l3	! f0002b14 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002b18 81c4e170
	or %g0,177,%l4	! f0002b1c a81020b1
	rd %psr,%l0	! f0002b20 a1480000
	sethi %hi(Lf0003170),%l3	! f0002b24 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002b28 81c4e170
	or %g0,178,%l4	! f0002b2c a81020b2
	rd %psr,%l0	! f0002b30 a1480000
	sethi %hi(Lf0003170),%l3	! f0002b34 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002b38 81c4e170
	or %g0,179,%l4	! f0002b3c a81020b3
	rd %psr,%l0	! f0002b40 a1480000
	sethi %hi(Lf0003170),%l3	! f0002b44 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002b48 81c4e170
	or %g0,180,%l4	! f0002b4c a81020b4
	rd %psr,%l0	! f0002b50 a1480000
	sethi %hi(Lf0003170),%l3	! f0002b54 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002b58 81c4e170
	or %g0,181,%l4	! f0002b5c a81020b5
	rd %psr,%l0	! f0002b60 a1480000
	sethi %hi(Lf0003170),%l3	! f0002b64 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002b68 81c4e170
	or %g0,182,%l4	! f0002b6c a81020b6
	rd %psr,%l0	! f0002b70 a1480000
	sethi %hi(Lf0003170),%l3	! f0002b74 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002b78 81c4e170
	or %g0,183,%l4	! f0002b7c a81020b7
	rd %psr,%l0	! f0002b80 a1480000
	sethi %hi(Lf0003170),%l3	! f0002b84 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002b88 81c4e170
	or %g0,184,%l4	! f0002b8c a81020b8
	rd %psr,%l0	! f0002b90 a1480000
	sethi %hi(Lf0003170),%l3	! f0002b94 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002b98 81c4e170
	or %g0,185,%l4	! f0002b9c a81020b9
	rd %psr,%l0	! f0002ba0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002ba4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002ba8 81c4e170
	or %g0,186,%l4	! f0002bac a81020ba
	rd %psr,%l0	! f0002bb0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002bb4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002bb8 81c4e170
	or %g0,187,%l4	! f0002bbc a81020bb
	rd %psr,%l0	! f0002bc0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002bc4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002bc8 81c4e170
	or %g0,188,%l4	! f0002bcc a81020bc
	rd %psr,%l0	! f0002bd0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002bd4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002bd8 81c4e170
	or %g0,189,%l4	! f0002bdc a81020bd
	rd %psr,%l0	! f0002be0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002be4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002be8 81c4e170
	or %g0,190,%l4	! f0002bec a81020be
	rd %psr,%l0	! f0002bf0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002bf4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002bf8 81c4e170
	or %g0,191,%l4	! f0002bfc a81020bf
	rd %psr,%l0	! f0002c00 a1480000
	sethi %hi(Lf0003170),%l3	! f0002c04 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002c08 81c4e170
	or %g0,192,%l4	! f0002c0c a81020c0
	rd %psr,%l0	! f0002c10 a1480000
	sethi %hi(Lf0003170),%l3	! f0002c14 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002c18 81c4e170
	or %g0,193,%l4	! f0002c1c a81020c1
	rd %psr,%l0	! f0002c20 a1480000
	sethi %hi(Lf0003170),%l3	! f0002c24 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002c28 81c4e170
	or %g0,194,%l4	! f0002c2c a81020c2
	rd %psr,%l0	! f0002c30 a1480000
	sethi %hi(Lf0003170),%l3	! f0002c34 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002c38 81c4e170
	or %g0,195,%l4	! f0002c3c a81020c3
	rd %psr,%l0	! f0002c40 a1480000
	sethi %hi(Lf0003170),%l3	! f0002c44 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002c48 81c4e170
	or %g0,196,%l4	! f0002c4c a81020c4
	rd %psr,%l0	! f0002c50 a1480000
	sethi %hi(Lf0003170),%l3	! f0002c54 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002c58 81c4e170
	or %g0,197,%l4	! f0002c5c a81020c5
	rd %psr,%l0	! f0002c60 a1480000
	sethi %hi(Lf0003170),%l3	! f0002c64 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002c68 81c4e170
	or %g0,198,%l4	! f0002c6c a81020c6
	rd %psr,%l0	! f0002c70 a1480000
	sethi %hi(Lf0003170),%l3	! f0002c74 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002c78 81c4e170
	or %g0,199,%l4	! f0002c7c a81020c7
	rd %psr,%l0	! f0002c80 a1480000
	sethi %hi(Lf0003170),%l3	! f0002c84 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002c88 81c4e170
	or %g0,200,%l4	! f0002c8c a81020c8
	rd %psr,%l0	! f0002c90 a1480000
	sethi %hi(Lf0003170),%l3	! f0002c94 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002c98 81c4e170
	or %g0,201,%l4	! f0002c9c a81020c9
	rd %psr,%l0	! f0002ca0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002ca4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002ca8 81c4e170
	or %g0,202,%l4	! f0002cac a81020ca
	rd %psr,%l0	! f0002cb0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002cb4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002cb8 81c4e170
	or %g0,203,%l4	! f0002cbc a81020cb
	rd %psr,%l0	! f0002cc0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002cc4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002cc8 81c4e170
	or %g0,204,%l4	! f0002ccc a81020cc
	rd %psr,%l0	! f0002cd0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002cd4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002cd8 81c4e170
	or %g0,205,%l4	! f0002cdc a81020cd
	rd %psr,%l0	! f0002ce0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002ce4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002ce8 81c4e170
	or %g0,206,%l4	! f0002cec a81020ce
	rd %psr,%l0	! f0002cf0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002cf4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002cf8 81c4e170
	or %g0,207,%l4	! f0002cfc a81020cf
	rd %psr,%l0	! f0002d00 a1480000
	sethi %hi(Lf0003170),%l3	! f0002d04 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002d08 81c4e170
	or %g0,208,%l4	! f0002d0c a81020d0
	rd %psr,%l0	! f0002d10 a1480000
	sethi %hi(Lf0003170),%l3	! f0002d14 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002d18 81c4e170
	or %g0,209,%l4	! f0002d1c a81020d1
	rd %psr,%l0	! f0002d20 a1480000
	sethi %hi(Lf0003170),%l3	! f0002d24 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002d28 81c4e170
	or %g0,210,%l4	! f0002d2c a81020d2
	rd %psr,%l0	! f0002d30 a1480000
	sethi %hi(Lf0003170),%l3	! f0002d34 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002d38 81c4e170
	or %g0,211,%l4	! f0002d3c a81020d3
	rd %psr,%l0	! f0002d40 a1480000
	sethi %hi(Lf0003170),%l3	! f0002d44 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002d48 81c4e170
	or %g0,212,%l4	! f0002d4c a81020d4
	rd %psr,%l0	! f0002d50 a1480000
	sethi %hi(Lf0003170),%l3	! f0002d54 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002d58 81c4e170
	or %g0,213,%l4	! f0002d5c a81020d5
	rd %psr,%l0	! f0002d60 a1480000
	sethi %hi(Lf0003170),%l3	! f0002d64 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002d68 81c4e170
	or %g0,214,%l4	! f0002d6c a81020d6
	rd %psr,%l0	! f0002d70 a1480000
	sethi %hi(Lf0003170),%l3	! f0002d74 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002d78 81c4e170
	or %g0,215,%l4	! f0002d7c a81020d7
	rd %psr,%l0	! f0002d80 a1480000
	sethi %hi(Lf0003170),%l3	! f0002d84 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002d88 81c4e170
	or %g0,216,%l4	! f0002d8c a81020d8
	rd %psr,%l0	! f0002d90 a1480000
	sethi %hi(Lf0003170),%l3	! f0002d94 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002d98 81c4e170
	or %g0,217,%l4	! f0002d9c a81020d9
	rd %psr,%l0	! f0002da0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002da4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002da8 81c4e170
	or %g0,218,%l4	! f0002dac a81020da
	rd %psr,%l0	! f0002db0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002db4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002db8 81c4e170
	or %g0,219,%l4	! f0002dbc a81020db
	rd %psr,%l0	! f0002dc0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002dc4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002dc8 81c4e170
	or %g0,220,%l4	! f0002dcc a81020dc
	rd %psr,%l0	! f0002dd0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002dd4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002dd8 81c4e170
	or %g0,221,%l4	! f0002ddc a81020dd
	rd %psr,%l0	! f0002de0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002de4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002de8 81c4e170
	or %g0,222,%l4	! f0002dec a81020de
	rd %psr,%l0	! f0002df0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002df4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002df8 81c4e170
	or %g0,223,%l4	! f0002dfc a81020df
	rd %psr,%l0	! f0002e00 a1480000
	sethi %hi(Lf0003170),%l3	! f0002e04 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002e08 81c4e170
	or %g0,224,%l4	! f0002e0c a81020e0
	rd %psr,%l0	! f0002e10 a1480000
	sethi %hi(Lf0003170),%l3	! f0002e14 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002e18 81c4e170
	or %g0,225,%l4	! f0002e1c a81020e1
	rd %psr,%l0	! f0002e20 a1480000
	sethi %hi(Lf0003170),%l3	! f0002e24 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002e28 81c4e170
	or %g0,226,%l4	! f0002e2c a81020e2
	rd %psr,%l0	! f0002e30 a1480000
	sethi %hi(Lf0003170),%l3	! f0002e34 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002e38 81c4e170
	or %g0,227,%l4	! f0002e3c a81020e3
	rd %psr,%l0	! f0002e40 a1480000
	sethi %hi(Lf0003170),%l3	! f0002e44 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002e48 81c4e170
	or %g0,228,%l4	! f0002e4c a81020e4
	rd %psr,%l0	! f0002e50 a1480000
	sethi %hi(Lf0003170),%l3	! f0002e54 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002e58 81c4e170
	or %g0,229,%l4	! f0002e5c a81020e5
	rd %psr,%l0	! f0002e60 a1480000
	sethi %hi(Lf0003170),%l3	! f0002e64 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002e68 81c4e170
	or %g0,230,%l4	! f0002e6c a81020e6
	rd %psr,%l0	! f0002e70 a1480000
	sethi %hi(Lf0003170),%l3	! f0002e74 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002e78 81c4e170
	or %g0,231,%l4	! f0002e7c a81020e7
	rd %psr,%l0	! f0002e80 a1480000
	sethi %hi(Lf0003170),%l3	! f0002e84 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002e88 81c4e170
	or %g0,232,%l4	! f0002e8c a81020e8
	rd %psr,%l0	! f0002e90 a1480000
	sethi %hi(Lf0003170),%l3	! f0002e94 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002e98 81c4e170
	or %g0,233,%l4	! f0002e9c a81020e9
	rd %psr,%l0	! f0002ea0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002ea4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002ea8 81c4e170
	or %g0,234,%l4	! f0002eac a81020ea
	rd %psr,%l0	! f0002eb0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002eb4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002eb8 81c4e170
	or %g0,235,%l4	! f0002ebc a81020eb
	rd %psr,%l0	! f0002ec0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002ec4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002ec8 81c4e170
	or %g0,236,%l4	! f0002ecc a81020ec
	rd %psr,%l0	! f0002ed0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002ed4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002ed8 81c4e170
	or %g0,237,%l4	! f0002edc a81020ed
	rd %psr,%l0	! f0002ee0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002ee4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002ee8 81c4e170
	or %g0,238,%l4	! f0002eec a81020ee
	rd %psr,%l0	! f0002ef0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002ef4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002ef8 81c4e170
	or %g0,239,%l4	! f0002efc a81020ef
	rd %psr,%l0	! f0002f00 a1480000
	sethi %hi(Lf0003170),%l3	! f0002f04 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002f08 81c4e170
	or %g0,240,%l4	! f0002f0c a81020f0
	rd %psr,%l0	! f0002f10 a1480000
	sethi %hi(Lf0003170),%l3	! f0002f14 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002f18 81c4e170
	or %g0,241,%l4	! f0002f1c a81020f1
	rd %psr,%l0	! f0002f20 a1480000
	sethi %hi(Lf0003170),%l3	! f0002f24 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002f28 81c4e170
	or %g0,242,%l4	! f0002f2c a81020f2
	rd %psr,%l0	! f0002f30 a1480000
	sethi %hi(Lf0003170),%l3	! f0002f34 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002f38 81c4e170
	or %g0,243,%l4	! f0002f3c a81020f3
	rd %psr,%l0	! f0002f40 a1480000
	sethi %hi(Lf0003170),%l3	! f0002f44 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002f48 81c4e170
	or %g0,244,%l4	! f0002f4c a81020f4
	rd %psr,%l0	! f0002f50 a1480000
	sethi %hi(Lf0003170),%l3	! f0002f54 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002f58 81c4e170
	or %g0,245,%l4	! f0002f5c a81020f5
	rd %psr,%l0	! f0002f60 a1480000
	sethi %hi(Lf0003170),%l3	! f0002f64 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002f68 81c4e170
	or %g0,246,%l4	! f0002f6c a81020f6
	rd %psr,%l0	! f0002f70 a1480000
	sethi %hi(Lf0003170),%l3	! f0002f74 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002f78 81c4e170
	or %g0,247,%l4	! f0002f7c a81020f7
	rd %psr,%l0	! f0002f80 a1480000
	sethi %hi(Lf0003170),%l3	! f0002f84 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002f88 81c4e170
	or %g0,248,%l4	! f0002f8c a81020f8
	rd %psr,%l0	! f0002f90 a1480000
	sethi %hi(Lf0003170),%l3	! f0002f94 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002f98 81c4e170
	or %g0,249,%l4	! f0002f9c a81020f9
	rd %psr,%l0	! f0002fa0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002fa4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002fa8 81c4e170
	or %g0,250,%l4	! f0002fac a81020fa
	rd %psr,%l0	! f0002fb0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002fb4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002fb8 81c4e170
	or %g0,251,%l4	! f0002fbc a81020fb
	rd %psr,%l0	! f0002fc0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002fc4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002fc8 81c4e170
	or %g0,252,%l4	! f0002fcc a81020fc
	rd %psr,%l0	! f0002fd0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002fd4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002fd8 81c4e170
	or %g0,253,%l4	! f0002fdc a81020fd
	rd %psr,%l0	! f0002fe0 a1480000
	sethi %hi(Lf0003170),%l3	! f0002fe4 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f0002fe8 81c4e170
	or %g0,254,%l4	! f0002fec a81020fe
	rd %psr,%l0	! f0002ff0 a1480000
	sethi %hi(Lf0005180),%l3	! f0002ff4 273c0014
	jmpl %l3+%lo(Lf0005180),%g0	! f0002ff8 81c4e180
	or %g0,255,%l4	! f0002ffc a81020ff
_zeros:
	.long 0x0	! f0003000 data
	.long 0x0	! f0003004 data
	.long 0x0	! f0003008 data
	.long 0x0	! f000300c data
	.long 0x0	! f0003010 data
	.long 0x0	! f0003014 data
	.long 0x0	! f0003018 data
	.long 0x0	! f000301c data
_trapinfo:
	.long 0x0	! f0003020 data
	.long 0x0	! f0003024 data
	.long 0x0	! f0003028 data
	.long 0x0	! f000302c data
_romp:
Lf0003030:
	.long 0x0	! f0003030 data
_dvec:
Lf0003034:
	.long 0x0	! f0003034 data
_bootops:
Lf0003038:
	.long 0x0	! f0003038 data
_nwindows:
Lf000303c:
	.long 0x8	! f000303c data
entry:
Lf0003040:
	or %g0,%o0,%g7	! f0003040 8e100008
	or %g0,%o1,%g6	! f0003044 8c100009
	or %g0,%o2,%g5	! f0003048 8a10000a
	wr %g0,2,%wim	! f000304c 81902002
	or %g0,4000,%g1	! f0003050 82102fa0
	wr %g1,%g0,%psr	! f0003054 81884000
	nop	! f0003058 01000000
	nop	! f000305c 01000000
	nop	! f0003060 01000000
	sethi %hi(Lf0003030),%g1	! f0003064 033c000c
	st %g7,[%g1+%lo(Lf0003030)]	! f0003068 ce206030
	sethi %hi(Lf0003034),%g1	! f000306c 033c000c
	st %g6,[%g1+%lo(Lf0003034)]	! f0003070 cc206034
	sethi %hi(Lf0003038),%g1	! f0003074 033c000c
	st %g5,[%g1+%lo(Lf0003038)]	! f0003078 ca206038
	sethi %hi(Lf0002000),%g2	! f000307c 053c0008
	or %g2,%lo(Lf0002000),%g2	! f0003080 8410a000
	ldd [%g2+240],%o2	! f0003084 d418a0f0
	ldd [%g2+248],%o4	! f0003088 d818a0f8
	andn %o5,255,%o5	! f000308c 9a2b60ff
	std %o2,[%g2+0]	! f0003090 d438a000
	std %o4,[%g2+8]	! f0003094 d838a008
	wr %g0,%g0,%wim	! f0003098 81900000
	save %g0,%g0,%g0	! f000309c 81e00000
	rd %psr,%g1	! f00030a0 83480000
	and %g1,31,%g1	! f00030a4 8208601f
	restore %g0,%g0,%g0	! f00030a8 81e80000
	wr %g0,2,%wim	! f00030ac 81902002
	add %g1,1,%g1	! f00030b0 82006001
	sethi %hi(Lf000303c),%g4	! f00030b4 093c000c
	st %g1,[%g4+%lo(Lf000303c)]	! f00030b8 c221203c
	rd %tbr,%l4	! f00030bc a9580000
	andn %l4,4095,%l4	! f00030c0 a82d2fff
	sethi %hi(_mon_clock14_vec),%o1	! f00030c4 133c0428
	or %o1,%lo(_mon_clock14_vec),%o1	! f00030c8 92126010
	ldd [%l4+480],%o2	! f00030cc d41d21e0
	ldd [%l4+488],%o4	! f00030d0 d81d21e8
	std %o2,[%o1+%g0]	! f00030d4 d43a4000
	std %o4,[%o1+8]	! f00030d8 d83a6008
	sethi %hi(Lf00051c8),%o1	! f00030dc 133c0014
	or %o1,%lo(Lf00051c8),%o1	! f00030e0 921261c8
	ldd [%l4+4080],%o2	! f00030e4 d41d2ff0
	ldd [%l4+4088],%o4	! f00030e8 d81d2ff8
	std %o2,[%o1+%g0]	! f00030ec d43a4000
	std %o4,[%o1+8]	! f00030f0 d83a6008
	std %o2,[%g2+4080]	! f00030f4 d438aff0
	std %o4,[%g2+4088]	! f00030f8 d838aff8
	wr %g2,%g0,%tbr	! f00030fc 81988000
	sethi %hi(_eintstack+16216),%g1	! f0003100 033c0427
	or %g1,%lo(_eintstack+16216),%g1	! f0003104 82106358
	or %g0,%g1,%sp	! f0003108 9c100001
	or %g0,0,%fp	! f000310c bc102000
	call _module_setup	! f0003110 40025d5d
	lda [%g0+%g0]4,%o0	! f0003114 d0800080
	call _sparc_init	! f0003118 40028088
	nop	! f000311c 01000000
	sethi %hi(0xfeff8000),%g1	! f0003120 033fbfe0
	sub %g0,1,%g2	! f0003124 84202001
	st %g2,[%g1+8]	! f0003128 c4206008
	call _setup_main	! f000312c 40019cf0
	nop	! f0003130 01000000
	call _start_initial_context	! f0003134 400263c6
	nop	! f0003138 01000000
Lf000313c:
	ba Lf000313c	! f000313c 10800000
	nop	! f0003140 01000000
_return_with_state:
	call Lf0004efc	! f0003144 4000076e
	nop	! f0003148 01000000
	call Lf0004ecc	! f000314c 40000760
	nop	! f0003150 01000000
	sethi %hi(_active_pcb),%l7	! f0003154 2f3c0428
	or %l7,%lo(_active_pcb),%l7	! f0003158 ae15e024
	ld [%l7+%g0],%l7	! f000315c ee05c000
	ld [%l7+564],%l0	! f0003160 e005e234
	ld [%l7+672],%sp	! f0003164 dc05e2a0
	ba Lf00034a0	! f0003168 108000ce
	st %l0,[%sp+92]	! f000316c e023a05c
_sys_trap:
sys_trap:
Lf0003170:
	sethi %hi(Lf000303c),%l6	! f0003170 2d3c000c
	ld [%l6+%lo(Lf000303c)],%l6	! f0003174 ec05a03c
	sub %l6,1,%l6	! f0003178 ac25a001
	or %g0,1,%l5	! f000317c aa102001
	sll %l5,%l0,%l5	! f0003180 ab2d4010
	rd %wim,%l3	! f0003184 a7500000
	andcc %l0,64,%g0	! f0003188 808c2040
	be Lf0003238	! f000318c 0280002b
	andcc %l5,%l3,%g0	! f0003190 808d4013
	sub %fp,168,%l7	! f0003194 ae27a0a8
	st %g1,[%l7+108]	! f0003198 c225e06c
	std %g2,[%l7+112]	! f000319c c43de070
	std %g4,[%l7+120]	! f00031a0 c83de078
	std %g6,[%l7+128]	! f00031a4 cc3de080
	rd %y,%g1	! f00031a8 83400000
	st %g1,[%l7+104]	! f00031ac c225e068
	andcc %l4,512,%g0	! f00031b0 808d2200
	be,a Lf000321c	! f00031b4 2280001a
	or %g0,%g0,%g6	! f00031b8 8c100000
	or %g0,%o7,%g3	! f00031bc 8610000f
	call _mmu_getsyncflt	! f00031c0 4002494e
	or %g0,%l4,%g6	! f00031c4 8c100014
	or %g0,%g3,%o7	! f00031c8 9e100003
	sethi %hi(_do_work_arounds),%g1	! f00031cc 033c045d
	or %g1,%lo(_do_work_arounds),%g1	! f00031d0 821062dc
	ld [%g1+%g0],%g1	! f00031d4 c2004000
	subcc %g1,%g0,%g0	! f00031d8 80a04000
	be Lf000321c	! f00031dc 02800010
	nop	! f00031e0 01000000
	andcc %g6,2,%g0	! f00031e4 8089a002
	be Lf000321c	! f00031e8 0280000d
	srl %g6,2,%g1	! f00031ec 8331a002
	and %g1,28,%g1	! f00031f0 8208601c
	subcc %g1,8,%g0	! f00031f4 80a06008
	be Lf000320c	! f00031f8 02800005
	nop	! f00031fc 01000000
	subcc %g1,12,%g0	! f0003200 80a0600c
	bne Lf000321c	! f0003204 12800006
	nop	! f0003208 01000000
Lf000320c:
	std %i0,[%l7+136]	! f000320c f03de088
	std %i2,[%l7+144]	! f0003210 f43de090
	std %i4,[%l7+152]	! f0003214 f83de098
	std %fp,[%l7+160]	! f0003218 fc3de0a0
Lf000321c:
	st %fp,[%l7+160]	! f000321c fc25e0a0
	st %l0,[%l7+92]	! f0003220 e025e05c
	st %l1,[%l7+96]	! f0003224 e225e060
	andcc %l5,%l3,%g0	! f0003228 808d4013
	be Lf00032f8	! f000322c 02800033
	st %l2,[%l7+100]	! f0003230 e425e064
	ba,a Lf0003398	! f0003234 30800059
Lf0003238:
	sethi %hi(_active_pcb),%l7	! f0003238 2f3c0428
	or %l7,%lo(_active_pcb),%l7	! f000323c ae15e024
	ld [%l7+%g0],%l7	! f0003240 ee05c000
	st %g1,[%l7+580]	! f0003244 c225e244
	std %g2,[%l7+584]	! f0003248 c43de248
	std %g4,[%l7+592]	! f000324c c83de250
	std %g6,[%l7+600]	! f0003250 cc3de258
	rd %y,%g1	! f0003254 83400000
	st %g1,[%l7+576]	! f0003258 c225e240
	std %i0,[%l7+608]	! f000325c f03de260
	std %i2,[%l7+616]	! f0003260 f43de268
	std %i4,[%l7+624]	! f0003264 f83de270
	std %fp,[%l7+632]	! f0003268 fc3de278
	st %l0,[%l7+564]	! f000326c e025e234
	st %l1,[%l7+568]	! f0003270 e225e238
	st %l2,[%l7+572]	! f0003274 e425e23c
	andcc %l4,512,%g0	! f0003278 808d2200
	be,a Lf0003294	! f000327c 22800006
	or %g0,%g0,%g6	! f0003280 8c100000
	or %g0,%o7,%g3	! f0003284 8610000f
	call _mmu_getsyncflt	! f0003288 4002491c
	or %g0,%l4,%g6	! f000328c 8c100014
	or %g0,%g3,%o7	! f0003290 9e100003
Lf0003294:
	ld [%l7+672],%l7	! f0003294 ee05e2a0
	st %l0,[%l7+92]	! f0003298 e025e05c
	sethi %hi(_active_pcb),%g5	! f000329c 0b3c0428
	or %g5,%lo(_active_pcb),%g5	! f00032a0 8a116024
	ld [%g5+%g0],%g5	! f00032a4 ca014000
	andcc %l5,%l3,%g0	! f00032a8 808d4013
	be Lf00032cc	! f00032ac 02800008
	st %g0,[%g5+560]	! f00032b0 c0216230
	xnor %l5,%g0,%g2	! f00032b4 843d4000
	or %g0,-2,%g3	! f00032b8 86103ffe
	sll %g3,%l6,%g3	! f00032bc 8728c016
	andn %g2,%g3,%g2	! f00032c0 84288003
	ba Lf00033ec	! f00032c4 1080004a
	srl %l3,1,%g1	! f00032c8 8334e001
Lf00032cc:
	subcc %l3,%l5,%g1	! f00032cc 82a4c015
	bneg,a Lf00032d8	! f00032d0 2c800002
	sub %g1,1,%g1	! f00032d4 82206001
Lf00032d8:
	andn %g1,%l5,%g1	! f00032d8 82284015
	or %g0,-2,%g3	! f00032dc 86103ffe
	sll %g3,%l6,%g3	! f00032e0 8728c016
	andn %g1,%g3,%g1	! f00032e4 82284003
	sethi %hi(_active_pcb),%g5	! f00032e8 0b3c0428
	or %g5,%lo(_active_pcb),%g5	! f00032ec 8a116024
	ld [%g5+%g0],%g5	! f00032f0 ca014000
	st %g1,[%g5+12]	! f00032f4 c221600c
Lf00032f8:
	or %g0,%l7,%sp	! f00032f8 9c100017
	andcc %l4,256,%g0	! f00032fc 808d2100
	bne Lf00039bc	! f0003300 128001af
	subcc %l4,128,%g0	! f0003304 80a52080
	be Lf00038c4	! f0003308 0280016f
	subcc %l4,144,%g0	! f000330c 80a52090
	be Lf00038ec	! f0003310 02800177
	andcc %l4,512,%g0	! f0003314 808d2200
	bne,a Lf0003914	! f0003318 3280017f
	andn %l4,512,%l4	! f000331c a82d2200
	subcc %l4,8,%g0	! f0003320 80a52008
	be _fp_exception	! f0003324 0282479a
	subcc %l4,4,%g0	! f0003328 80a52004
	be _fp_disabled	! f000332c 02824895
	subcc %l4,131,%g0	! f0003330 80a52083
	bne Lf0003364	! f0003334 1280000c
	wr %l0,32,%psr	! f0003338 818c2020
	nop	! f000333c 01000000
	nop	! f0003340 01000000
	nop	! f0003344 01000000
	call Lf0004efc	! f0003348 400006ed
	nop	! f000334c 01000000
	ld [%g5+572],%g1	! f0003350 c201623c
	st %g1,[%g5+568]	! f0003354 c2216238
	add %g1,4,%g1	! f0003358 82006004
	ba Lf00034a0	! f000335c 10800051
	st %g1,[%g5+572]	! f0003360 c221623c
Lf0003364:
	or %g0,%l4,%o0	! f0003364 90100014
	or %g0,%g0,%o2	! f0003368 94100000
	or %g0,%g0,%o3	! f000336c 96100000
	andcc %l0,64,%g0	! f0003370 808c2040
	bne,a Lf000338c	! f0003374 32800006
	add %sp,92,%o1	! f0003378 9203a05c
	sethi %hi(_active_pcb),%g5	! f000337c 0b3c0428
	or %g5,%lo(_active_pcb),%g5	! f0003380 8a116024
	ld [%g5+%g0],%g5	! f0003384 ca014000
	add %g5,564,%o1	! f0003388 92016234
Lf000338c:
	call _trap	! f000338c 40029561
	or %g0,0,%o4	! f0003390 98102000
	ba,a Lf00034a0	! f0003394 30800043
Lf0003398:
	sethi %hi(_active_pcb),%g5	! f0003398 0b3c0428
	or %g5,%lo(_active_pcb),%g5	! f000339c 8a116024
	ld [%g5+%g0],%g5	! f00033a0 ca014000
	ld [%g5+12],%g2	! f00033a4 c401600c
	orcc %g2,%g0,%g0	! f00033a8 80908000
	bne Lf00033ec	! f00033ac 12800010
	srl %l3,1,%g1	! f00033b0 8334e001
	sll %l3,%l6,%l3	! f00033b4 a72cc016
	or %l3,%g1,%g1	! f00033b8 8214c001
	save %g0,%g0,%g0	! f00033bc 81e00000
	wr %g1,%g0,%wim	! f00033c0 81904000
	std %l0,[%sp+0]	! f00033c4 e03ba000
	std %l2,[%sp+8]	! f00033c8 e43ba008
	std %l4,[%sp+16]	! f00033cc e83ba010
	std %l6,[%sp+24]	! f00033d0 ec3ba018
	std %i0,[%sp+32]	! f00033d4 f03ba020
	std %i2,[%sp+40]	! f00033d8 f43ba028
	std %i4,[%sp+48]	! f00033dc f83ba030
	std %fp,[%sp+56]	! f00033e0 fc3ba038
	ba Lf00032f8	! f00033e4 10bfffc5
	restore %g0,%g0,%g0	! f00033e8 81e80000
Lf00033ec:
	sll %l3,%l6,%l3	! f00033ec a72cc016
	or %l3,%g1,%g1	! f00033f0 8214c001
	andn %g2,%g1,%g2	! f00033f4 84288001
	sethi %hi(_active_pcb),%g5	! f00033f8 0b3c0428
	or %g5,%lo(_active_pcb),%g5	! f00033fc 8a116024
	ld [%g5+%g0],%g5	! f0003400 ca014000
	st %g2,[%g5+12]	! f0003404 c421600c
	save %g0,%g0,%g0	! f0003408 81e00000
	wr %g1,%g0,%wim	! f000340c 81904000
	andcc %sp,7,%g0	! f0003410 808ba007
	bne Lf0003440	! f0003414 1280000b
	sethi %hi(0xf0000000),%g1	! f0003418 033c0000
	subcc %g1,%sp,%g0	! f000341c 80a0400e
	bgu _mmu_sys_ovf	! f0003420 188248ca
	nop	! f0003424 01000000
	or %g0,142,%g1	! f0003428 8210208e
	ba Lf0003440	! f000342c 10800005
	or %g0,%sp,%g2	! f0003430 8410000e
st_chk_flt:
	andcc %g1,2,%g0	! f0003434 80886002
	be,a Lf00032f8	! f0003438 22bfffb0
	restore %g0,%g0,%g0	! f000343c 81e80000
Lf0003440:
	sethi %hi(_active_pcb),%g5	! f0003440 0b3c0428
	or %g5,%lo(_active_pcb),%g5	! f0003444 8a116024
	ld [%g5+%g0],%g5	! f0003448 ca014000
	ld [%g5+560],%g1	! f000344c c2016230
	sll %g1,2,%g1	! f0003450 83286002
	add %g1,%g5,%g2	! f0003454 84004005
	st %sp,[%g2+528]	! f0003458 dc20a210
	sll %g1,4,%g1	! f000345c 83286004
	add %g1,%g5,%g2	! f0003460 84004005
	or %g0,16,%g4	! f0003464 88102010
	add %g4,%g2,%g2	! f0003468 84010002
	std %l0,[%g2+0]	! f000346c e038a000
	std %l2,[%g2+8]	! f0003470 e438a008
	std %l4,[%g2+16]	! f0003474 e838a010
	std %l6,[%g2+24]	! f0003478 ec38a018
	std %i0,[%g2+32]	! f000347c f038a020
	std %i2,[%g2+40]	! f0003480 f438a028
	std %i4,[%g2+48]	! f0003484 f838a030
	std %fp,[%g2+56]	! f0003488 fc38a038
	srl %g1,6,%g1	! f000348c 83306006
	add %g1,1,%g1	! f0003490 82006001
	st %g1,[%g5+560]	! f0003494 c2216230
	ba Lf00032f8	! f0003498 10bfff98
	restore %g0,%g0,%g0	! f000349c 81e80000
sys_rtt:
Lf00034a0:
	ld [%sp+92],%l0	! f00034a0 e003a05c
	andcc %l0,64,%g0	! f00034a4 808c2040
	bne Lf0003780	! f00034a8 128000b6
	rd %psr,%g1	! f00034ac 83480000
	sethi %hi(_active_pcb),%g5	! f00034b0 0b3c0428
	or %g5,%lo(_active_pcb),%g5	! f00034b4 8a116024
	ld [%g5+%g0],%g5	! f00034b8 ca014000
	ld [%g5+564],%l0	! f00034bc e0016234
	and %g1,31,%g1	! f00034c0 8208601f
	andn %l0,31,%l0	! f00034c4 a02c201f
	or %l0,%g1,%l0	! f00034c8 a0140001
	wr %l0,%g0,%psr	! f00034cc 818c0000
	nop	! f00034d0 01000000
	nop	! f00034d4 01000000
	nop	! f00034d8 01000000
	sethi %hi(_need_ast),%g2	! f00034dc 053c04cf
	ld [%g2+%lo(_need_ast)],%g2	! f00034e0 c400a160
	orcc %g2,%g0,%g0	! f00034e4 80908000
	be Lf0003510	! f00034e8 0280000a
	nop	! f00034ec 01000000
	wr %l0,32,%psr	! f00034f0 818c2020
	nop	! f00034f4 01000000
	nop	! f00034f8 01000000
	nop	! f00034fc 01000000
	call _check_for_ast	! f0003500 40029ad8
	add %g5,564,%o0	! f0003504 90016234
	ba Lf00034a0	! f0003508 10bfffe6
	nop	! f000350c 01000000
Lf0003510:
	ld [%g5+560],%g3	! f0003510 c6016230
	orcc %g3,%g0,%g0	! f0003514 8090c000
	be,a Lf0003544	! f0003518 2280000b
	ld [%g5+12],%l4	! f000351c e801600c
	wr %l0,%g0,%psr	! f0003520 818c0000
	wr %l0,32,%psr	! f0003524 818c2020
	nop	! f0003528 01000000
	nop	! f000352c 01000000
	nop	! f0003530 01000000
	or %g0,5,%o0	! f0003534 90102005
	call _trap	! f0003538 400294f6
	add %g5,564,%o1	! f000353c 92016234
	ba,a Lf00034a0	! f0003540 30bfffd8
Lf0003544:
	ldd [%g5+608],%i0	! f0003544 f0196260
	ldd [%g5+616],%i2	! f0003548 f4196268
	ldd [%g5+624],%i4	! f000354c f8196270
	ldd [%g5+632],%fp	! f0003550 fc196278
	orcc %l4,%g0,%g0	! f0003554 80950000
	bne Lf0003638	! f0003558 12800038
	ld [%g5+568],%l1	! f000355c e2016238
	sethi %hi(Lf000303c),%l6	! f0003560 2d3c000c
	ld [%l6+%lo(Lf000303c)],%l6	! f0003564 ec05a03c
	sub %l6,1,%l6	! f0003568 ac25a001
	rd %wim,%l3	! f000356c a7500000
	sll %l3,1,%l4	! f0003570 a92ce001
	srl %l3,%l6,%l5	! f0003574 ab34c016
	or %l5,%l4,%l5	! f0003578 aa154014
	wr %l5,%g0,%wim	! f000357c 81954000
	andcc %fp,7,%g0	! f0003580 808fa007
	be Lf00035b4	! f0003584 0280000c
	nop	! f0003588 01000000
	wr %l3,%g0,%wim	! f000358c 8194c000
Lf0003590:
	wr %l0,%g0,%psr	! f0003590 818c0000
	wr %l0,32,%psr	! f0003594 818c2020
	nop	! f0003598 01000000
	nop	! f000359c 01000000
	nop	! f00035a0 01000000
	or %g0,7,%o0	! f00035a4 90102007
	call _trap	! f00035a8 400294da
	add %g5,564,%o1	! f00035ac 92016234
	ba,a Lf00034a0	! f00035b0 30bfffbc
Lf00035b4:
	sethi %hi(0xf0000000),%g1	! f00035b4 033c0000
	subcc %g1,%fp,%g0	! f00035b8 80a0401e
	bgu Lf00035d0	! f00035bc 18800005
	nop	! f00035c0 01000000
	or %g0,14,%g1	! f00035c4 8210200e
	ba Lf00035ec	! f00035c8 10800009
	or %g0,%fp,%g2	! f00035cc 8410001e
Lf00035d0:
	sethi %hi(_v_mmu_sys_unf),%g1	! f00035d0 033c045c
	ld [%g1+%lo(_v_mmu_sys_unf)],%g1	! f00035d4 c20062e4
	jmpl %g1+%g0,%g0	! f00035d8 81c04000
	nop	! f00035dc 01000000
sr_chk_flt:
	andcc %g1,2,%g0	! f00035e0 80886002
	be Lf0003638	! f00035e4 02800015
	nop	! f00035e8 01000000
Lf00035ec:
	wr %l3,%g0,%wim	! f00035ec 8194c000
	nop	! f00035f0 01000000
	nop	! f00035f4 01000000
	nop	! f00035f8 01000000
	or %g0,9,%o0	! f00035fc 90102009
	sethi %hi(_active_pcb),%g5	! f0003600 0b3c0428
	or %g5,%lo(_active_pcb),%g5	! f0003604 8a116024
	ld [%g5+%g0],%g5	! f0003608 ca014000
	add %g5,564,%o1	! f000360c 92016234
	or %g0,%g2,%o2	! f0003610 94100002
	wr %l0,%g0,%psr	! f0003614 818c0000
	wr %l0,32,%psr	! f0003618 818c2020
	nop	! f000361c 01000000
	nop	! f0003620 01000000
	nop	! f0003624 01000000
	or %g0,%g1,%o3	! f0003628 96100001
	call _trap	! f000362c 400294b9
	or %g0,2,%o4	! f0003630 98102002
	ba,a Lf00034a0	! f0003634 30bfff9b
Lf0003638:
	sethi %hi(_active_pcb),%g5	! f0003638 0b3c0428
	or %g5,%lo(_active_pcb),%g5	! f000363c 8a116024
	ld [%g5+%g0],%g5	! f0003640 ca014000
	ld [%g5+572],%l2	! f0003644 e401623c
	ld [%g5+660],%l3	! f0003648 e6016294
	or %l1,%l2,%g2	! f000364c 84144012
	andcc %g2,3,%g0	! f0003650 8088a003
	bne Lf0003590	! f0003654 12bfffcf
	nop	! f0003658 01000000
	andcc %l3,1,%g0	! f000365c 808ce001
	be,a Lf000375c	! f0003660 2280003f
	wr %l0,%g0,%psr	! f0003664 818c0000
	nop	! f0003668 01000000
	nop	! f000366c 01000000
	nop	! f0003670 01000000
	rd %wim,%g2	! f0003674 85500000
	wr %g0,0,%wim	! f0003678 81902000
	or %g0,%l0,%g3	! f000367c 86100010
	ba Lf00036c8	! f0003680 10800012
	save %g0,%g0,%g0	! f0003684 81e00000
Lf0003688:
	or %g0,%g0,%l1	! f0003688 a2100000
	or %g0,%g0,%l2	! f000368c a4100000
	or %g0,%g0,%l3	! f0003690 a6100000
	or %g0,%g0,%l4	! f0003694 a8100000
	or %g0,%g0,%l5	! f0003698 aa100000
	or %g0,%g0,%l6	! f000369c ac100000
	or %g0,%g0,%l7	! f00036a0 ae100000
	or %g0,%g0,%o0	! f00036a4 90100000
	or %g0,%g0,%o1	! f00036a8 92100000
	or %g0,%g0,%o2	! f00036ac 94100000
	or %g0,%g0,%o3	! f00036b0 96100000
	or %g0,%g0,%o4	! f00036b4 98100000
	or %g0,%g0,%o5	! f00036b8 9a100000
	or %g0,%g0,%sp	! f00036bc 9c100000
	or %g0,%g0,%o7	! f00036c0 9e100000
	save %g0,%g0,%g0	! f00036c4 81e00000
Lf00036c8:
	rd %psr,%g1	! f00036c8 83480000
	nop	! f00036cc 01000000
	nop	! f00036d0 01000000
	nop	! f00036d4 01000000
	srl %g2,%g1,%g1	! f00036d8 83308001
	andcc %g1,1,%g0	! f00036dc 80886001
	be,a Lf0003688	! f00036e0 22bfffea
	or %g0,%g0,%l0	! f00036e4 a0100000
	wr %g3,%g0,%psr	! f00036e8 8188c000
	wr %g2,%g0,%wim	! f00036ec 81908000
	nop	! f00036f0 01000000
	nop	! f00036f4 01000000
	or %g0,%g5,%o0	! f00036f8 90100005
	ld [%o0+576],%g1	! f00036fc c2022240
	wr %g1,%g0,%y	! f0003700 81804000
	ld [%o0+580],%g1	! f0003704 c2022244
	ldd [%o0+584],%g2	! f0003708 c41a2248
	ldd [%o0+592],%g4	! f000370c c81a2250
	ldd [%o0+600],%g6	! f0003710 cc1a2258
	or %g0,%l1,%sp	! f0003714 9c100011
	or %g0,%l2,%o7	! f0003718 9e100012
	or %g0,%g0,%l0	! f000371c a0100000
	or %g0,%g0,%l1	! f0003720 a2100000
	or %g0,%g0,%l2	! f0003724 a4100000
	or %g0,%g0,%l3	! f0003728 a6100000
	or %g0,%g0,%l4	! f000372c a8100000
	or %g0,%g0,%l5	! f0003730 aa100000
	or %g0,%g0,%l6	! f0003734 ac100000
	or %g0,%g0,%l7	! f0003738 ae100000
	or %g0,%g0,%o0	! f000373c 90100000
	or %g0,%g0,%o1	! f0003740 92100000
	or %g0,%g0,%o2	! f0003744 94100000
	or %g0,%g0,%o3	! f0003748 96100000
	or %g0,%g0,%o4	! f000374c 98100000
	or %g0,%g0,%o5	! f0003750 9a100000
	jmpl %sp+%g0,%g0	! f0003754 81c38000
	rett %o7+%g0	! f0003758 81cbc000
Lf000375c:
	or %g0,%g5,%o0	! f000375c 90100005
	ld [%o0+576],%g1	! f0003760 c2022240
	wr %g1,%g0,%y	! f0003764 81804000
	ld [%o0+580],%g1	! f0003768 c2022244
	ldd [%o0+584],%g2	! f000376c c41a2248
	ldd [%o0+592],%g4	! f0003770 c81a2250
	ldd [%o0+600],%g6	! f0003774 cc1a2258
	jmpl %l1+%g0,%g0	! f0003778 81c44000
	rett %l2+%g0	! f000377c 81cc8000
Lf0003780:
	sethi %hi(Lf000303c),%g5	! f0003780 0b3c000c
	ld [%g5+%lo(Lf000303c)],%g5	! f0003784 ca01603c
	ld [%sp+160],%fp	! f0003788 fc03a0a0
	xor %g1,%l0,%g1	! f000378c 82184010
	andcc %g1,31,%g0	! f0003790 8088601f
	be,a Lf0003824	! f0003794 22800024
	wr %l0,%g0,%psr	! f0003798 818c0000
	nop	! f000379c 01000000
	nop	! f00037a0 01000000
	nop	! f00037a4 01000000
	or %g0,%l0,%g3	! f00037a8 86100010
	or %g0,%sp,%g4	! f00037ac 8810000e
	std %i0,[%sp+32]	! f00037b0 f03ba020
	std %i2,[%sp+40]	! f00037b4 f43ba028
	std %i4,[%sp+48]	! f00037b8 f83ba030
	std %fp,[%sp+56]	! f00037bc fc3ba038
	wr %g3,%g0,%psr	! f00037c0 8188c000
	nop	! f00037c4 01000000
	nop	! f00037c8 01000000
	nop	! f00037cc 01000000
	or %g0,4,%g1	! f00037d0 82102004
	sll %g1,%g3,%g1	! f00037d4 83284003
	srl %g1,%g5,%g2	! f00037d8 85304005
	or %g1,%g2,%g1	! f00037dc 82104002
	wr %g1,%g0,%wim	! f00037e0 81904000
	or %g0,%g4,%sp	! f00037e4 9c100004
	ldd [%sp+32],%i0	! f00037e8 f01ba020
	ldd [%sp+40],%i2	! f00037ec f41ba028
	ldd [%sp+48],%i4	! f00037f0 f81ba030
	ldd [%sp+56],%fp	! f00037f4 fc1ba038
	restore %g0,%g0,%g0	! f00037f8 81e80000
	ldd [%sp+0],%l0	! f00037fc e01ba000
	ldd [%sp+8],%l2	! f0003800 e41ba008
	ldd [%sp+16],%l4	! f0003804 e81ba010
	ldd [%sp+24],%l6	! f0003808 ec1ba018
	ldd [%sp+32],%i0	! f000380c f01ba020
	ldd [%sp+40],%i2	! f0003810 f41ba028
	ldd [%sp+48],%i4	! f0003814 f81ba030
	ldd [%sp+56],%fp	! f0003818 fc1ba038
	ba Lf0003898	! f000381c 1080001f
	save %g0,%g0,%g0	! f0003820 81e00000
Lf0003824:
	or %g0,2,%g1	! f0003824 82102002
	sll %g1,%l0,%g1	! f0003828 83284010
	srl %g1,%g5,%g2	! f000382c 85304005
	or %g1,%g2,%g1	! f0003830 82104002
	rd %wim,%g2	! f0003834 85500000
	andcc %g1,%g2,%g0	! f0003838 80884002
	be Lf0003898	! f000383c 02800017
	wr %l0,%g0,%psr	! f0003840 818c0000
	nop	! f0003844 01000000
	nop	! f0003848 01000000
	nop	! f000384c 01000000
	sll %g2,1,%g1	! f0003850 8328a001
	sub %g5,1,%g5	! f0003854 8a216001
	srl %g2,%g5,%g2	! f0003858 85308005
	or %g1,%g2,%g1	! f000385c 82104002
	wr %g1,%g0,%wim	! f0003860 81904000
	nop	! f0003864 01000000
	nop	! f0003868 01000000
	nop	! f000386c 01000000
	restore %g0,%g0,%g0	! f0003870 81e80000
	ldd [%sp+0],%l0	! f0003874 e01ba000
	ldd [%sp+8],%l2	! f0003878 e41ba008
	ldd [%sp+16],%l4	! f000387c e81ba010
	ldd [%sp+24],%l6	! f0003880 ec1ba018
	ldd [%sp+32],%i0	! f0003884 f01ba020
	ldd [%sp+40],%i2	! f0003888 f41ba028
	ldd [%sp+48],%i4	! f000388c f81ba030
	ldd [%sp+56],%fp	! f0003890 fc1ba038
	save %g0,%g0,%g0	! f0003894 81e00000
Lf0003898:
	ld [%sp+104],%g1	! f0003898 c203a068
	wr %g1,%g0,%y	! f000389c 81804000
	ld [%sp+108],%g1	! f00038a0 c203a06c
	ldd [%sp+112],%g2	! f00038a4 c41ba070
	ldd [%sp+120],%g4	! f00038a8 c81ba078
	ldd [%sp+128],%g6	! f00038ac cc1ba080
	ld [%sp+96],%l1	! f00038b0 e203a060
	ld [%sp+100],%l2	! f00038b4 e403a064
	or %g0,%l2,%l2	! f00038b8 a4100012
	jmpl %l1+%g0,%g0	! f00038bc 81c44000
	rett %l2+%g0	! f00038c0 81cc8000
syscall:
Lf00038c4:
	wr %l0,32,%psr	! f00038c4 818c2020
	nop	! f00038c8 01000000
	nop	! f00038cc 01000000
	nop	! f00038d0 01000000
	sethi %hi(_active_pcb),%g5	! f00038d4 0b3c0428
	or %g5,%lo(_active_pcb),%g5	! f00038d8 8a116024
	ld [%g5+%g0],%g5	! f00038dc ca014000
	call _syscall	! f00038e0 40029420
	add %g5,564,%o0	! f00038e4 90016234
	ba,a Lf00034a0	! f00038e8 30bffeee
machcall:
Lf00038ec:
	wr %l0,32,%psr	! f00038ec 818c2020
	nop	! f00038f0 01000000
	nop	! f00038f4 01000000
	nop	! f00038f8 01000000
	sethi %hi(_active_pcb),%g5	! f00038fc 0b3c0428
	or %g5,%lo(_active_pcb),%g5	! f0003900 8a116024
	ld [%g5+%g0],%g5	! f0003904 ca014000
	call _machcall	! f0003908 40029542
	add %g5,564,%o0	! f000390c 90016234
	ba,a Lf00034a0	! f0003910 30bffee4
fault:
Lf0003914:
	or %g0,%g6,%o3	! f0003914 96100006
	subcc %l4,1,%g0	! f0003918 80a52001
	be,a Lf0003928	! f000391c 22800003
	or %g0,%l1,%o2	! f0003920 94100011
	or %g0,%g7,%o2	! f0003924 94100007
Lf0003928:
	srl %o3,2,%g2	! f0003928 8532e002
	and %g2,7,%g2	! f000392c 8408a007
	subcc %g2,%g0,%g0	! f0003930 80a08000
	be Lf00034a0	! f0003934 02bffedb
	nop	! f0003938 01000000
	srl %o3,5,%g2	! f000393c 8532e005
	and %g2,7,%g2	! f0003940 8408a007
	or %g0,1,%o4	! f0003944 98102001
	subcc %g2,0,%g0	! f0003948 80a0a000
	be Lf0003984	! f000394c 0280000e
	nop	! f0003950 01000000
	subcc %g2,1,%g0	! f0003954 80a0a001
	be Lf0003984	! f0003958 0280000b
	nop	! f000395c 01000000
	add %o4,1,%o4	! f0003960 98032001
	subcc %g2,4,%g0	! f0003964 80a0a004
	be Lf0003984	! f0003968 02800007
	nop	! f000396c 01000000
	subcc %g2,5,%g0	! f0003970 80a0a005
	be Lf0003984	! f0003974 02800004
	nop	! f0003978 01000000
	add %o4,1,%o4	! f000397c 98032001
	or %g0,%l1,%o2	! f0003980 94100011
Lf0003984:
	wr %l0,32,%psr	! f0003984 818c2020
	nop	! f0003988 01000000
	nop	! f000398c 01000000
	nop	! f0003990 01000000
	andcc %l0,64,%g0	! f0003994 808c2040
	bne,a Lf00039b0	! f0003998 32800006
	add %sp,92,%o1	! f000399c 9203a05c
	sethi %hi(_active_pcb),%g5	! f00039a0 0b3c0428
	or %g5,%lo(_active_pcb),%g5	! f00039a4 8a116024
	ld [%g5+%g0],%g5	! f00039a8 ca014000
	add %g5,564,%o1	! f00039ac 92016234
Lf00039b0:
	call _trap	! f00039b0 400293d8
	or %g0,%l4,%o0	! f00039b4 90100014
	ba,a Lf00034a0	! f00039b8 30bffeba
interrupt:
Lf00039bc:
	sethi %hi(_eintstack),%g1	! f00039bc 033c0418
	or %g1,%lo(_eintstack),%g1	! f00039c0 82106000
	subcc %sp,%g1,%g0	! f00039c4 80a38001
	bgu,a Lf00039d0	! f00039c8 38800002
	sub %g1,96,%sp	! f00039cc 9c206060
Lf00039d0:
	andn %l0,3840,%l5	! f00039d0 aa2c2f00
	and %l4,15,%l4	! f00039d4 a80d200f
	sll %l4,8,%g1	! f00039d8 832d2008
	or %l5,%g1,%l0	! f00039dc a0154001
	subcc %g1,3840,%g0	! f00039e0 80a06f00
	bne Lf00039f8	! f00039e4 12800005
	sll %l4,2,%l6	! f00039e8 ad2d2002
	sethi %hi(0x80000000),%o0	! f00039ec 11200000
	call _set_intmask	! f00039f0 40024d3e
	or %g0,0,%o1	! f00039f4 92102000
Lf00039f8:
	or %g0,%g0,%o0	! f00039f8 90100000
	sll %o0,12,%o0	! f00039fc 912a200c
	sethi %hi(0xfeff4000),%g1	! f0003a00 033fbfd0
	add %g1,%o0,%g1	! f0003a04 82004008
	ld [%g1+%g0],%o0	! f0003a08 d0004000
	sethi %hi(0x10000),%o1	! f0003a0c 13000040
	sll %o1,%l4,%o1	! f0003a10 932a4014
	andcc %o0,%o1,%g0	! f0003a14 808a0009
	bne,a Lf0003a30	! f0003a18 32800006
	add %l6,64,%l6	! f0003a1c ac05a040
	srl %o1,16,%o1	! f0003a20 93326010
	andcc %o0,%o1,%g0	! f0003a24 808a0009
	be,a Lf00034a0	! f0003a28 22bffe9e
	or %g0,%l7,%sp	! f0003a2c 9c100017
Lf0003a30:
	sethi %hi(0xffff8000),%l3	! f0003a30 273fffe0
	andcc %o1,%l3,%g0	! f0003a34 808a4013
	bne,a Lf0003a40	! f0003a38 32800002
	st %o1,[%g1+4]	! f0003a3c d2206004
Lf0003a40:
	bne,a Lf0003a48	! f0003a40 32800002
	ld [%g1+%g0],%g0	! f0003a44 c0004000
Lf0003a48:
	sethi %hi(_int_vector),%g1	! f0003a48 033c0428
	or %g1,%lo(_int_vector),%g1	! f0003a4c 821062e8
	ld [%g1+%l6],%l3	! f0003a50 e6004016
	sethi %hi(0xfeff8000),%l4	! f0003a54 293fbfe0
	ld [%l4+0],%l4	! f0003a58 e8052000
	wr %l0,%g0,%psr	! f0003a5c 818c0000
	wr %l0,32,%psr	! f0003a60 818c2020
	nop	! f0003a64 01000000
	nop	! f0003a68 01000000
	nop	! f0003a6c 01000000
	andcc %l0,64,%g0	! f0003a70 808c2040
	bne,a Lf0003a8c	! f0003a74 32800006
	add %l7,92,%l6	! f0003a78 ac05e05c
	sethi %hi(_active_pcb),%g5	! f0003a7c 0b3c0428
	or %g5,%lo(_active_pcb),%g5	! f0003a80 8a116024
	ld [%g5+%g0],%g5	! f0003a84 ca014000
	add %g5,564,%l6	! f0003a88 ac016234
Lf0003a8c:
	jmpl %l3+%g0,%o7	! f0003a8c 9fc4c000
	nop	! f0003a90 01000000
Lf0003a94:
	call _flush_poke_writebuffers	! f0003a94 40024db8
	nop	! f0003a98 01000000
	ba Lf00034a0	! f0003a9c 10bffe81
	or %g0,%l7,%sp	! f0003aa0 9c100017
Lf0003aa4:
	sethi %hi(_eintrnames),%o0	! f0003aa4 113c0429
	or %o0,%lo(_eintrnames),%o0	! f0003aa8 90122384
	call _printf	! f0003aac 400042eb
	nop	! f0003ab0 01000000
	ba,a Lf0003a94	! f0003ab4 30bffff8
Lf0003ab8:
	sethi %hi(_xlvl1),%l5	! f0003ab8 2b3c0454
	or %l5,%lo(_xlvl1),%l5	! f0003abc aa1560b4
Lf0003ac0:
	ld [%l5+0],%g1	! f0003ac0 c2056000
	orcc %g1,%g0,%g0	! f0003ac4 80904000
	be Lf0003afc	! f0003ac8 0280000d
	nop	! f0003acc 01000000
	ld [%l5+16],%o0	! f0003ad0 d0056010
	ld [%l5+20],%o2	! f0003ad4 d4056014
	jmpl %g1+%g0,%o7	! f0003ad8 9fc04000
	or %g0,%l6,%o1	! f0003adc 92100016
	add %l5,24,%l5	! f0003ae0 aa056018
	orcc %o0,%g0,%g0	! f0003ae4 80920000
	be Lf0003ac0	! f0003ae8 02bffff6
	ld [%l5+4],%g1	! f0003aec c2056004
	st %g1,[%l5+4]	! f0003af0 c2256004
	ba Lf0003ac0	! f0003af4 10bffff3
	nop	! f0003af8 01000000
Lf0003afc:
	sethi %hi(_level1),%l5	! f0003afc 2b3c0457
	or %l5,%lo(_level1),%l5	! f0003b00 aa1562c4
Lf0003b04:
	ld [%l5+0],%g1	! f0003b04 c2056000
	orcc %g1,%g0,%g0	! f0003b08 80904000
	be Lf0003b34	! f0003b0c 0280000a
	nop	! f0003b10 01000000
	jmpl %g1+%g0,%o7	! f0003b14 9fc04000
	add %l5,24,%l5	! f0003b18 aa056018
	orcc %o0,%g0,%g0	! f0003b1c 80920000
	be Lf0003b04	! f0003b20 02bffff9
	ld [%l5+4],%g1	! f0003b24 c2056004
	st %g1,[%l5+4]	! f0003b28 c2256004
	ba Lf0003b04	! f0003b2c 10bffff6
	nop	! f0003b30 01000000
Lf0003b34:
	sethi %hi(_level1_spurious),%g1	! f0003b34 033c04cf
	st %g0,[%g1+%lo(_level1_spurious)]	! f0003b38 c0206118
	ba,a Lf0003a94	! f0003b3c 30bfffd6
Lf0003b40:
	sethi %hi(_xlvl2),%l5	! f0003b40 2b3c0454
	or %l5,%lo(_xlvl2),%l5	! f0003b44 aa1561a4
Lf0003b48:
	ld [%l5+0],%g1	! f0003b48 c2056000
	orcc %g1,%g0,%g0	! f0003b4c 80904000
	be Lf0003b84	! f0003b50 0280000d
	nop	! f0003b54 01000000
	ld [%l5+16],%o0	! f0003b58 d0056010
	ld [%l5+20],%o2	! f0003b5c d4056014
	jmpl %g1+%g0,%o7	! f0003b60 9fc04000
	or %g0,%l6,%o1	! f0003b64 92100016
	add %l5,24,%l5	! f0003b68 aa056018
	orcc %o0,%g0,%g0	! f0003b6c 80920000
	be Lf0003b48	! f0003b70 02bffff6
	ld [%l5+4],%g1	! f0003b74 c2056004
	st %g1,[%l5+4]	! f0003b78 c2256004
	ba Lf0003b48	! f0003b7c 10bffff3
	nop	! f0003b80 01000000
Lf0003b84:
	sethi %hi(_level2),%l5	! f0003b84 2b3c0457
	or %l5,%lo(_level2),%l5	! f0003b88 aa1563b4
Lf0003b8c:
	ld [%l5+0],%g1	! f0003b8c c2056000
	orcc %g1,%g0,%g0	! f0003b90 80904000
	be Lf0003bbc	! f0003b94 0280000a
	nop	! f0003b98 01000000
	jmpl %g1+%g0,%o7	! f0003b9c 9fc04000
	add %l5,24,%l5	! f0003ba0 aa056018
	orcc %o0,%g0,%g0	! f0003ba4 80920000
	be Lf0003b8c	! f0003ba8 02bffff9
	ld [%l5+4],%g1	! f0003bac c2056004
	st %g1,[%l5+4]	! f0003bb0 c2256004
	ba Lf0003b8c	! f0003bb4 10bffff6
	nop	! f0003bb8 01000000
Lf0003bbc:
	sethi %hi(_level2_spurious),%g1	! f0003bbc 033c04cf
	st %g0,[%g1+%lo(_level2_spurious)]	! f0003bc0 c0206120
	ba,a Lf0003a94	! f0003bc4 30bfffb4
Lf0003bc8:
	sethi %hi(_xlvl3),%l5	! f0003bc8 2b3c0454
	or %l5,%lo(_xlvl3),%l5	! f0003bcc aa156294
Lf0003bd0:
	ld [%l5+0],%g1	! f0003bd0 c2056000
	orcc %g1,%g0,%g0	! f0003bd4 80904000
	be Lf0003c0c	! f0003bd8 0280000d
	nop	! f0003bdc 01000000
	ld [%l5+16],%o0	! f0003be0 d0056010
	ld [%l5+20],%o2	! f0003be4 d4056014
	jmpl %g1+%g0,%o7	! f0003be8 9fc04000
	or %g0,%l6,%o1	! f0003bec 92100016
	add %l5,24,%l5	! f0003bf0 aa056018
	orcc %o0,%g0,%g0	! f0003bf4 80920000
	be Lf0003bd0	! f0003bf8 02bffff6
	ld [%l5+4],%g1	! f0003bfc c2056004
	st %g1,[%l5+4]	! f0003c00 c2256004
	ba Lf0003bd0	! f0003c04 10bffff3
	nop	! f0003c08 01000000
Lf0003c0c:
	sethi %hi(_level3),%l5	! f0003c0c 2b3c0458
	or %l5,%lo(_level3),%l5	! f0003c10 aa1560a4
Lf0003c14:
	ld [%l5+0],%g1	! f0003c14 c2056000
	orcc %g1,%g0,%g0	! f0003c18 80904000
	be Lf0003c44	! f0003c1c 0280000a
	nop	! f0003c20 01000000
	jmpl %g1+%g0,%o7	! f0003c24 9fc04000
	add %l5,24,%l5	! f0003c28 aa056018
	orcc %o0,%g0,%g0	! f0003c2c 80920000
	be Lf0003c14	! f0003c30 02bffff9
	ld [%l5+4],%g1	! f0003c34 c2056004
	st %g1,[%l5+4]	! f0003c38 c2256004
	ba Lf0003c14	! f0003c3c 10bffff6
	nop	! f0003c40 01000000
Lf0003c44:
	sethi %hi(_level3_spurious),%g1	! f0003c44 033c04cf
	st %g0,[%g1+%lo(_level3_spurious)]	! f0003c48 c0206128
	ba,a Lf0003a94	! f0003c4c 30bfff92
Lf0003c50:
	sethi %hi(_xlvl4),%l5	! f0003c50 2b3c0454
	or %l5,%lo(_xlvl4),%l5	! f0003c54 aa156384
Lf0003c58:
	ld [%l5+0],%g1	! f0003c58 c2056000
	orcc %g1,%g0,%g0	! f0003c5c 80904000
	be Lf0003c94	! f0003c60 0280000d
	nop	! f0003c64 01000000
	ld [%l5+16],%o0	! f0003c68 d0056010
	ld [%l5+20],%o2	! f0003c6c d4056014
	jmpl %g1+%g0,%o7	! f0003c70 9fc04000
	or %g0,%l6,%o1	! f0003c74 92100016
	add %l5,24,%l5	! f0003c78 aa056018
	orcc %o0,%g0,%g0	! f0003c7c 80920000
	be Lf0003c58	! f0003c80 02bffff6
	ld [%l5+4],%g1	! f0003c84 c2056004
	st %g1,[%l5+4]	! f0003c88 c2256004
	ba Lf0003c58	! f0003c8c 10bffff3
	nop	! f0003c90 01000000
Lf0003c94:
	sethi %hi(_level4),%l5	! f0003c94 2b3c0458
	or %l5,%lo(_level4),%l5	! f0003c98 aa156194
Lf0003c9c:
	ld [%l5+0],%g1	! f0003c9c c2056000
	orcc %g1,%g0,%g0	! f0003ca0 80904000
	be Lf0003ccc	! f0003ca4 0280000a
	nop	! f0003ca8 01000000
	jmpl %g1+%g0,%o7	! f0003cac 9fc04000
	add %l5,24,%l5	! f0003cb0 aa056018
	orcc %o0,%g0,%g0	! f0003cb4 80920000
	be Lf0003c9c	! f0003cb8 02bffff9
	ld [%l5+4],%g1	! f0003cbc c2056004
	st %g1,[%l5+4]	! f0003cc0 c2256004
	ba Lf0003c9c	! f0003cc4 10bffff6
	nop	! f0003cc8 01000000
Lf0003ccc:
	sethi %hi(_level4_spurious),%g1	! f0003ccc 033c04cf
	st %g0,[%g1+%lo(_level4_spurious)]	! f0003cd0 c0206130
	ba,a Lf0003a94	! f0003cd4 30bfff70
Lf0003cd8:
	sethi %hi(_xlvl5),%l5	! f0003cd8 2b3c0455
	or %l5,%lo(_xlvl5),%l5	! f0003cdc aa156074
Lf0003ce0:
	ld [%l5+0],%g1	! f0003ce0 c2056000
	orcc %g1,%g0,%g0	! f0003ce4 80904000
	be Lf0003d1c	! f0003ce8 0280000d
	nop	! f0003cec 01000000
	ld [%l5+16],%o0	! f0003cf0 d0056010
	ld [%l5+20],%o2	! f0003cf4 d4056014
	jmpl %g1+%g0,%o7	! f0003cf8 9fc04000
	or %g0,%l6,%o1	! f0003cfc 92100016
	add %l5,24,%l5	! f0003d00 aa056018
	orcc %o0,%g0,%g0	! f0003d04 80920000
	be Lf0003ce0	! f0003d08 02bffff6
	ld [%l5+4],%g1	! f0003d0c c2056004
	st %g1,[%l5+4]	! f0003d10 c2256004
	ba Lf0003ce0	! f0003d14 10bffff3
	nop	! f0003d18 01000000
Lf0003d1c:
	sethi %hi(_level5),%l5	! f0003d1c 2b3c0458
	or %l5,%lo(_level5),%l5	! f0003d20 aa156284
Lf0003d24:
	ld [%l5+0],%g1	! f0003d24 c2056000
	orcc %g1,%g0,%g0	! f0003d28 80904000
	be Lf0003d54	! f0003d2c 0280000a
	nop	! f0003d30 01000000
	jmpl %g1+%g0,%o7	! f0003d34 9fc04000
	add %l5,24,%l5	! f0003d38 aa056018
	orcc %o0,%g0,%g0	! f0003d3c 80920000
	be Lf0003d24	! f0003d40 02bffff9
	ld [%l5+4],%g1	! f0003d44 c2056004
	st %g1,[%l5+4]	! f0003d48 c2256004
	ba Lf0003d24	! f0003d4c 10bffff6
	nop	! f0003d50 01000000
Lf0003d54:
	sethi %hi(_level5_spurious),%g1	! f0003d54 033c04cf
	st %g0,[%g1+%lo(_level5_spurious)]	! f0003d58 c0206138
	ba,a Lf0003a94	! f0003d5c 30bfff4e
Lf0003d60:
	sethi %hi(_xlvl6),%l5	! f0003d60 2b3c0455
	or %l5,%lo(_xlvl6),%l5	! f0003d64 aa156164
Lf0003d68:
	ld [%l5+0],%g1	! f0003d68 c2056000
	orcc %g1,%g0,%g0	! f0003d6c 80904000
	be Lf0003da4	! f0003d70 0280000d
	nop	! f0003d74 01000000
	ld [%l5+16],%o0	! f0003d78 d0056010
	ld [%l5+20],%o2	! f0003d7c d4056014
	jmpl %g1+%g0,%o7	! f0003d80 9fc04000
	or %g0,%l6,%o1	! f0003d84 92100016
	add %l5,24,%l5	! f0003d88 aa056018
	orcc %o0,%g0,%g0	! f0003d8c 80920000
	be Lf0003d68	! f0003d90 02bffff6
	ld [%l5+4],%g1	! f0003d94 c2056004
	st %g1,[%l5+4]	! f0003d98 c2256004
	ba Lf0003d68	! f0003d9c 10bffff3
	nop	! f0003da0 01000000
Lf0003da4:
	sethi %hi(_level6),%l5	! f0003da4 2b3c0458
	or %l5,%lo(_level6),%l5	! f0003da8 aa156374
Lf0003dac:
	ld [%l5+0],%g1	! f0003dac c2056000
	orcc %g1,%g0,%g0	! f0003db0 80904000
	be Lf0003ddc	! f0003db4 0280000a
	nop	! f0003db8 01000000
	jmpl %g1+%g0,%o7	! f0003dbc 9fc04000
	add %l5,24,%l5	! f0003dc0 aa056018
	orcc %o0,%g0,%g0	! f0003dc4 80920000
	be Lf0003dac	! f0003dc8 02bffff9
	ld [%l5+4],%g1	! f0003dcc c2056004
	st %g1,[%l5+4]	! f0003dd0 c2256004
	ba Lf0003dac	! f0003dd4 10bffff6
	nop	! f0003dd8 01000000
Lf0003ddc:
	sethi %hi(_level6_spurious),%g1	! f0003ddc 033c04cf
	st %g0,[%g1+%lo(_level6_spurious)]	! f0003de0 c0206140
	ba,a Lf0003a94	! f0003de4 30bfff2c
Lf0003de8:
	sethi %hi(_xlvl7),%l5	! f0003de8 2b3c0455
	or %l5,%lo(_xlvl7),%l5	! f0003dec aa156254
Lf0003df0:
	ld [%l5+0],%g1	! f0003df0 c2056000
	orcc %g1,%g0,%g0	! f0003df4 80904000
	be Lf0003e2c	! f0003df8 0280000d
	nop	! f0003dfc 01000000
	ld [%l5+16],%o0	! f0003e00 d0056010
	ld [%l5+20],%o2	! f0003e04 d4056014
	jmpl %g1+%g0,%o7	! f0003e08 9fc04000
	or %g0,%l6,%o1	! f0003e0c 92100016
	add %l5,24,%l5	! f0003e10 aa056018
	orcc %o0,%g0,%g0	! f0003e14 80920000
	be Lf0003df0	! f0003e18 02bffff6
	ld [%l5+4],%g1	! f0003e1c c2056004
	st %g1,[%l5+4]	! f0003e20 c2256004
	ba Lf0003df0	! f0003e24 10bffff3
	nop	! f0003e28 01000000
Lf0003e2c:
	sethi %hi(_level7),%l5	! f0003e2c 2b3c0459
	or %l5,%lo(_level7),%l5	! f0003e30 aa156064
Lf0003e34:
	ld [%l5+0],%g1	! f0003e34 c2056000
	orcc %g1,%g0,%g0	! f0003e38 80904000
	be Lf0003e64	! f0003e3c 0280000a
	nop	! f0003e40 01000000
	jmpl %g1+%g0,%o7	! f0003e44 9fc04000
	add %l5,24,%l5	! f0003e48 aa056018
	orcc %o0,%g0,%g0	! f0003e4c 80920000
	be Lf0003e34	! f0003e50 02bffff9
	ld [%l5+4],%g1	! f0003e54 c2056004
	st %g1,[%l5+4]	! f0003e58 c2256004
	ba Lf0003e34	! f0003e5c 10bffff6
	nop	! f0003e60 01000000
Lf0003e64:
	sethi %hi(_level7_spurious),%g1	! f0003e64 033c04cf
	st %g0,[%g1+%lo(_level7_spurious)]	! f0003e68 c0206148
	ba,a Lf0003a94	! f0003e6c 30bfff0a
Lf0003e70:
	sethi %hi(_xlvl8),%l5	! f0003e70 2b3c0455
	or %l5,%lo(_xlvl8),%l5	! f0003e74 aa156344
Lf0003e78:
	ld [%l5+0],%g1	! f0003e78 c2056000
	orcc %g1,%g0,%g0	! f0003e7c 80904000
	be Lf0003eb4	! f0003e80 0280000d
	nop	! f0003e84 01000000
	ld [%l5+16],%o0	! f0003e88 d0056010
	ld [%l5+20],%o2	! f0003e8c d4056014
	jmpl %g1+%g0,%o7	! f0003e90 9fc04000
	or %g0,%l6,%o1	! f0003e94 92100016
	add %l5,24,%l5	! f0003e98 aa056018
	orcc %o0,%g0,%g0	! f0003e9c 80920000
	be Lf0003e78	! f0003ea0 02bffff6
	ld [%l5+4],%g1	! f0003ea4 c2056004
	st %g1,[%l5+4]	! f0003ea8 c2256004
	ba Lf0003e78	! f0003eac 10bffff3
	nop	! f0003eb0 01000000
Lf0003eb4:
	sethi %hi(_level8),%l5	! f0003eb4 2b3c0459
	or %l5,%lo(_level8),%l5	! f0003eb8 aa156154
Lf0003ebc:
	ld [%l5+0],%g1	! f0003ebc c2056000
	orcc %g1,%g0,%g0	! f0003ec0 80904000
	be Lf0003eec	! f0003ec4 0280000a
	nop	! f0003ec8 01000000
	jmpl %g1+%g0,%o7	! f0003ecc 9fc04000
	add %l5,24,%l5	! f0003ed0 aa056018
	orcc %o0,%g0,%g0	! f0003ed4 80920000
	be Lf0003ebc	! f0003ed8 02bffff9
	ld [%l5+4],%g1	! f0003edc c2056004
	st %g1,[%l5+4]	! f0003ee0 c2256004
	ba Lf0003ebc	! f0003ee4 10bffff6
	nop	! f0003ee8 01000000
Lf0003eec:
	sethi %hi(_level8_spurious),%g1	! f0003eec 033c04cf
	st %g0,[%g1+%lo(_level8_spurious)]	! f0003ef0 c0206150
	ba,a Lf0003a94	! f0003ef4 30bffee8
Lf0003ef8:
	sethi %hi(_xlvl9),%l5	! f0003ef8 2b3c0456
	or %l5,%lo(_xlvl9),%l5	! f0003efc aa156034
Lf0003f00:
	ld [%l5+0],%g1	! f0003f00 c2056000
	orcc %g1,%g0,%g0	! f0003f04 80904000
	be Lf0003f3c	! f0003f08 0280000d
	nop	! f0003f0c 01000000
	ld [%l5+16],%o0	! f0003f10 d0056010
	ld [%l5+20],%o2	! f0003f14 d4056014
	jmpl %g1+%g0,%o7	! f0003f18 9fc04000
	or %g0,%l6,%o1	! f0003f1c 92100016
	add %l5,24,%l5	! f0003f20 aa056018
	orcc %o0,%g0,%g0	! f0003f24 80920000
	be Lf0003f00	! f0003f28 02bffff6
	ld [%l5+4],%g1	! f0003f2c c2056004
	st %g1,[%l5+4]	! f0003f30 c2256004
	ba Lf0003f00	! f0003f34 10bffff3
	nop	! f0003f38 01000000
Lf0003f3c:
	sethi %hi(_level9),%l5	! f0003f3c 2b3c0459
	or %l5,%lo(_level9),%l5	! f0003f40 aa156244
Lf0003f44:
	ld [%l5+0],%g1	! f0003f44 c2056000
	orcc %g1,%g0,%g0	! f0003f48 80904000
	be Lf0003f74	! f0003f4c 0280000a
	nop	! f0003f50 01000000
	jmpl %g1+%g0,%o7	! f0003f54 9fc04000
	add %l5,24,%l5	! f0003f58 aa056018
	orcc %o0,%g0,%g0	! f0003f5c 80920000
	be Lf0003f44	! f0003f60 02bffff9
	ld [%l5+4],%g1	! f0003f64 c2056004
	st %g1,[%l5+4]	! f0003f68 c2256004
	ba Lf0003f44	! f0003f6c 10bffff6
	nop	! f0003f70 01000000
Lf0003f74:
	sethi %hi(_level9_spurious),%g1	! f0003f74 033c04cf
	st %g0,[%g1+%lo(_level9_spurious)]	! f0003f78 c0206158
	ba,a Lf0003a94	! f0003f7c 30bffec6
Lf0003f80:
	sethi %hi(_xlvl10),%l5	! f0003f80 2b3c0456
	or %l5,%lo(_xlvl10),%l5	! f0003f84 aa156124
Lf0003f88:
	ld [%l5+0],%g1	! f0003f88 c2056000
	orcc %g1,%g0,%g0	! f0003f8c 80904000
	be Lf0003fc4	! f0003f90 0280000d
	nop	! f0003f94 01000000
	ld [%l5+16],%o0	! f0003f98 d0056010
	ld [%l5+20],%o2	! f0003f9c d4056014
	jmpl %g1+%g0,%o7	! f0003fa0 9fc04000
	or %g0,%l6,%o1	! f0003fa4 92100016
	add %l5,24,%l5	! f0003fa8 aa056018
	orcc %o0,%g0,%g0	! f0003fac 80920000
	be Lf0003f88	! f0003fb0 02bffff6
	ld [%l5+4],%g1	! f0003fb4 c2056004
	st %g1,[%l5+4]	! f0003fb8 c2256004
	ba Lf0003f88	! f0003fbc 10bffff3
	nop	! f0003fc0 01000000
Lf0003fc4:
	sethi %hi(_level10),%l5	! f0003fc4 2b3c0459
	or %l5,%lo(_level10),%l5	! f0003fc8 aa156334
Lf0003fcc:
	ld [%l5+0],%g1	! f0003fcc c2056000
	orcc %g1,%g0,%g0	! f0003fd0 80904000
	be Lf0003ffc	! f0003fd4 0280000a
	nop	! f0003fd8 01000000
	jmpl %g1+%g0,%o7	! f0003fdc 9fc04000
	add %l5,24,%l5	! f0003fe0 aa056018
	orcc %o0,%g0,%g0	! f0003fe4 80920000
	be Lf0003fcc	! f0003fe8 02bffff9
	ld [%l5+4],%g1	! f0003fec c2056004
	st %g1,[%l5+4]	! f0003ff0 c2256004
	ba Lf0003fcc	! f0003ff4 10bffff6
	nop	! f0003ff8 01000000
Lf0003ffc:
	sethi %hi(_level10_spurious),%g1	! f0003ffc 033c04cf
	st %g0,[%g1+%lo(_level10_spurious)]	! f0004000 c02060f0
	ba,a Lf0003a94	! f0004004 30bffea4
Lf0004008:
	sethi %hi(_xlvl11),%l5	! f0004008 2b3c0456
	or %l5,%lo(_xlvl11),%l5	! f000400c aa156214
Lf0004010:
	ld [%l5+0],%g1	! f0004010 c2056000
	orcc %g1,%g0,%g0	! f0004014 80904000
	be Lf000404c	! f0004018 0280000d
	nop	! f000401c 01000000
	ld [%l5+16],%o0	! f0004020 d0056010
	ld [%l5+20],%o2	! f0004024 d4056014
	jmpl %g1+%g0,%o7	! f0004028 9fc04000
	or %g0,%l6,%o1	! f000402c 92100016
	add %l5,24,%l5	! f0004030 aa056018
	orcc %o0,%g0,%g0	! f0004034 80920000
	be Lf0004010	! f0004038 02bffff6
	ld [%l5+4],%g1	! f000403c c2056004
	st %g1,[%l5+4]	! f0004040 c2256004
	ba Lf0004010	! f0004044 10bffff3
	nop	! f0004048 01000000
Lf000404c:
	sethi %hi(_level11),%l5	! f000404c 2b3c045a
	or %l5,%lo(_level11),%l5	! f0004050 aa156024
Lf0004054:
	ld [%l5+0],%g1	! f0004054 c2056000
	orcc %g1,%g0,%g0	! f0004058 80904000
	be Lf0004084	! f000405c 0280000a
	nop	! f0004060 01000000
	jmpl %g1+%g0,%o7	! f0004064 9fc04000
	add %l5,24,%l5	! f0004068 aa056018
	orcc %o0,%g0,%g0	! f000406c 80920000
	be Lf0004054	! f0004070 02bffff9
	ld [%l5+4],%g1	! f0004074 c2056004
	st %g1,[%l5+4]	! f0004078 c2256004
	ba Lf0004054	! f000407c 10bffff6
	nop	! f0004080 01000000
Lf0004084:
	sethi %hi(_level11_spurious),%g1	! f0004084 033c04cf
	st %g0,[%g1+%lo(_level11_spurious)]	! f0004088 c02060f8
	ba,a Lf0003a94	! f000408c 30bffe82
Lf0004090:
	sethi %hi(_xlvl12),%l5	! f0004090 2b3c0456
	or %l5,%lo(_xlvl12),%l5	! f0004094 aa156304
Lf0004098:
	ld [%l5+0],%g1	! f0004098 c2056000
	orcc %g1,%g0,%g0	! f000409c 80904000
	be Lf00040d4	! f00040a0 0280000d
	nop	! f00040a4 01000000
	ld [%l5+16],%o0	! f00040a8 d0056010
	ld [%l5+20],%o2	! f00040ac d4056014
	jmpl %g1+%g0,%o7	! f00040b0 9fc04000
	or %g0,%l6,%o1	! f00040b4 92100016
	add %l5,24,%l5	! f00040b8 aa056018
	orcc %o0,%g0,%g0	! f00040bc 80920000
	be Lf0004098	! f00040c0 02bffff6
	ld [%l5+4],%g1	! f00040c4 c2056004
	st %g1,[%l5+4]	! f00040c8 c2256004
	ba Lf0004098	! f00040cc 10bffff3
	nop	! f00040d0 01000000
Lf00040d4:
	sethi %hi(_level12),%l5	! f00040d4 2b3c045a
	or %l5,%lo(_level12),%l5	! f00040d8 aa156114
Lf00040dc:
	ld [%l5+0],%g1	! f00040dc c2056000
	orcc %g1,%g0,%g0	! f00040e0 80904000
	be Lf000410c	! f00040e4 0280000a
	nop	! f00040e8 01000000
	jmpl %g1+%g0,%o7	! f00040ec 9fc04000
	add %l5,24,%l5	! f00040f0 aa056018
	orcc %o0,%g0,%g0	! f00040f4 80920000
	be Lf00040dc	! f00040f8 02bffff9
	ld [%l5+4],%g1	! f00040fc c2056004
	st %g1,[%l5+4]	! f0004100 c2256004
	ba Lf00040dc	! f0004104 10bffff6
	nop	! f0004108 01000000
Lf000410c:
	sethi %hi(_level12_spurious),%g1	! f000410c 033c04cf
	st %g0,[%g1+%lo(_level12_spurious)]	! f0004110 c0206100
	ba,a Lf0003a94	! f0004114 30bffe60
Lf0004118:
	sethi %hi(_xlvl13),%l5	! f0004118 2b3c0456
	or %l5,%lo(_xlvl13),%l5	! f000411c aa1563f4
Lf0004120:
	ld [%l5+0],%g1	! f0004120 c2056000
	orcc %g1,%g0,%g0	! f0004124 80904000
	be Lf000415c	! f0004128 0280000d
	nop	! f000412c 01000000
	ld [%l5+16],%o0	! f0004130 d0056010
	ld [%l5+20],%o2	! f0004134 d4056014
	jmpl %g1+%g0,%o7	! f0004138 9fc04000
	or %g0,%l6,%o1	! f000413c 92100016
	add %l5,24,%l5	! f0004140 aa056018
	orcc %o0,%g0,%g0	! f0004144 80920000
	be Lf0004120	! f0004148 02bffff6
	ld [%l5+4],%g1	! f000414c c2056004
	st %g1,[%l5+4]	! f0004150 c2256004
	ba Lf0004120	! f0004154 10bffff3
	nop	! f0004158 01000000
Lf000415c:
	sethi %hi(_level13),%l5	! f000415c 2b3c045a
	or %l5,%lo(_level13),%l5	! f0004160 aa156204
Lf0004164:
	ld [%l5+0],%g1	! f0004164 c2056000
	orcc %g1,%g0,%g0	! f0004168 80904000
	be Lf0004194	! f000416c 0280000a
	nop	! f0004170 01000000
	jmpl %g1+%g0,%o7	! f0004174 9fc04000
	add %l5,24,%l5	! f0004178 aa056018
	orcc %o0,%g0,%g0	! f000417c 80920000
	be Lf0004164	! f0004180 02bffff9
	ld [%l5+4],%g1	! f0004184 c2056004
	st %g1,[%l5+4]	! f0004188 c2256004
	ba Lf0004164	! f000418c 10bffff6
	nop	! f0004190 01000000
Lf0004194:
	sethi %hi(_level13_spurious),%g1	! f0004194 033c04cf
	st %g0,[%g1+%lo(_level13_spurious)]	! f0004198 c0206108
	ba,a Lf0003a94	! f000419c 30bffe3e
Lf00041a0:
	sethi %hi(_xlvl14),%l5	! f00041a0 2b3c0457
	or %l5,%lo(_xlvl14),%l5	! f00041a4 aa1560e4
Lf00041a8:
	ld [%l5+0],%g1	! f00041a8 c2056000
	orcc %g1,%g0,%g0	! f00041ac 80904000
	be Lf00041e4	! f00041b0 0280000d
	nop	! f00041b4 01000000
	ld [%l5+16],%o0	! f00041b8 d0056010
	ld [%l5+20],%o2	! f00041bc d4056014
	jmpl %g1+%g0,%o7	! f00041c0 9fc04000
	or %g0,%l6,%o1	! f00041c4 92100016
	add %l5,24,%l5	! f00041c8 aa056018
	orcc %o0,%g0,%g0	! f00041cc 80920000
	be Lf00041a8	! f00041d0 02bffff6
	ld [%l5+4],%g1	! f00041d4 c2056004
	st %g1,[%l5+4]	! f00041d8 c2256004
	ba Lf00041a8	! f00041dc 10bffff3
	nop	! f00041e0 01000000
Lf00041e4:
	sethi %hi(_level14),%l5	! f00041e4 2b3c045a
	or %l5,%lo(_level14),%l5	! f00041e8 aa1562f4
Lf00041ec:
	ld [%l5+0],%g1	! f00041ec c2056000
	orcc %g1,%g0,%g0	! f00041f0 80904000
	be Lf000421c	! f00041f4 0280000a
	nop	! f00041f8 01000000
	jmpl %g1+%g0,%o7	! f00041fc 9fc04000
	add %l5,24,%l5	! f0004200 aa056018
	orcc %o0,%g0,%g0	! f0004204 80920000
	be Lf00041ec	! f0004208 02bffff9
	ld [%l5+4],%g1	! f000420c c2056004
	st %g1,[%l5+4]	! f0004210 c2256004
	ba Lf00041ec	! f0004214 10bffff6
	nop	! f0004218 01000000
Lf000421c:
	sethi %hi(_level14_spurious),%g1	! f000421c 033c04cf
	st %g0,[%g1+%lo(_level14_spurious)]	! f0004220 c0206110
	ba,a Lf0003a94	! f0004224 30bffe1c
Lf0004228:
	ba Lf00034a0	! f0004228 10bffc9e
	or %g0,%l7,%sp	! f000422c 9c100017
Lf0004230:
	call _flush_writebuffers	! f0004230 40024bcd
	nop	! f0004234 01000000
	sethi %hi(_level1_spurious),%l0	! f0004238 213c04cf
	or %l0,%lo(_level1_spurious),%l0	! f000423c a0142118
	or %g0,1,%l1	! f0004240 a2102001
	sethi %hi(_busname_vec),%l2	! f0004244 253c044d
	or %l2,%lo(_busname_vec),%l2	! f0004248 a414a180
	sethi %hi(_level1),%l5	! f000424c 2b3c0457
	or %l5,%lo(_level1),%l5	! f0004250 aa1562c4
Lf0004254:
	ld [%l5+0],%g1	! f0004254 c2056000
	orcc %g1,%g0,%g0	! f0004258 80904000
	be Lf0004298	! f000425c 0280000f
	nop	! f0004260 01000000
	ld [%l5+16],%o0	! f0004264 d0056010
	ld [%l5+20],%o2	! f0004268 d4056014
	jmpl %g1+%g0,%o7	! f000426c 9fc04000
	or %g0,%l6,%o1	! f0004270 92100016
	orcc %o0,%g0,%g0	! f0004274 80920000
	be,a Lf0004254	! f0004278 22bffff7
	add %l5,24,%l5	! f000427c aa056018
	ld [%l5+4],%g1	! f0004280 c2056004
	add %g1,1,%g1	! f0004284 82006001
	st %g1,[%l5+4]	! f0004288 c2256004
	sethi %hi(_level1_spurious),%g1	! f000428c 033c04cf
	ba Lf0003a94	! f0004290 10bffe01
	st %g0,[%g1+%lo(_level1_spurious)]	! f0004294 c0206118
Lf0004298:
	or %g0,%l0,%o0	! f0004298 90100010
	or %g0,%l1,%o1	! f000429c 92100011
	call _not_serviced	! f00042a0 40025360
	or %g0,%l2,%o2	! f00042a4 94100012
	ba,a Lf0003a94	! f00042a8 30bffdfb
Lf00042ac:
	call _flush_writebuffers	! f00042ac 40024bae
	nop	! f00042b0 01000000
	sethi %hi(_level2_spurious),%l0	! f00042b4 213c04cf
	or %l0,%lo(_level2_spurious),%l0	! f00042b8 a0142120
	or %g0,2,%l1	! f00042bc a2102002
	sethi %hi(_busname_vec),%l2	! f00042c0 253c044d
	or %l2,%lo(_busname_vec),%l2	! f00042c4 a414a180
	srl %l4,7,%g1	! f00042c8 83352007
	andcc %g1,1,%g0	! f00042cc 80886001
	be Lf0004334	! f00042d0 02800019
	sethi %hi(_slvl1),%l5	! f00042d4 2b3c0450
	or %l5,%lo(_slvl1),%l5	! f00042d8 aa156394
Lf00042dc:
	ld [%l5+0],%g1	! f00042dc c2056000
	orcc %g1,%g0,%g0	! f00042e0 80904000
	be Lf0004320	! f00042e4 0280000f
	nop	! f00042e8 01000000
	ld [%l5+16],%o0	! f00042ec d0056010
	ld [%l5+20],%o2	! f00042f0 d4056014
	jmpl %g1+%g0,%o7	! f00042f4 9fc04000
	or %g0,%l6,%o1	! f00042f8 92100016
	orcc %o0,%g0,%g0	! f00042fc 80920000
	be,a Lf00042dc	! f0004300 22bffff7
	add %l5,24,%l5	! f0004304 aa056018
	ld [%l5+4],%g1	! f0004308 c2056004
	add %g1,1,%g1	! f000430c 82006001
	st %g1,[%l5+4]	! f0004310 c2256004
	sethi %hi(_slvl1_spurious),%g1	! f0004314 033c04cf
	ba Lf0003a94	! f0004318 10bffddf
	st %g0,[%g1+%lo(_slvl1_spurious)]	! f000431c c02061a0
Lf0004320:
	sethi %hi(_slvl1_spurious),%l0	! f0004320 213c04cf
	or %l0,%lo(_slvl1_spurious),%l0	! f0004324 a01421a0
	or %g0,1,%l1	! f0004328 a2102001
	sethi %hi(_busname_svec),%l2	! f000432c 253c044d
	or %l2,%lo(_busname_svec),%l2	! f0004330 a414a170
Lf0004334:
	sethi %hi(_level2),%l5	! f0004334 2b3c0457
	or %l5,%lo(_level2),%l5	! f0004338 aa1563b4
Lf000433c:
	ld [%l5+0],%g1	! f000433c c2056000
	orcc %g1,%g0,%g0	! f0004340 80904000
	be Lf0004380	! f0004344 0280000f
	nop	! f0004348 01000000
	ld [%l5+16],%o0	! f000434c d0056010
	ld [%l5+20],%o2	! f0004350 d4056014
	jmpl %g1+%g0,%o7	! f0004354 9fc04000
	or %g0,%l6,%o1	! f0004358 92100016
	orcc %o0,%g0,%g0	! f000435c 80920000
	be,a Lf000433c	! f0004360 22bffff7
	add %l5,24,%l5	! f0004364 aa056018
	ld [%l5+4],%g1	! f0004368 c2056004
	add %g1,1,%g1	! f000436c 82006001
	st %g1,[%l5+4]	! f0004370 c2256004
	sethi %hi(_level2_spurious),%g1	! f0004374 033c04cf
	ba Lf0003a94	! f0004378 10bffdc7
	st %g0,[%g1+%lo(_level2_spurious)]	! f000437c c0206120
Lf0004380:
	or %g0,%l0,%o0	! f0004380 90100010
	or %g0,%l1,%o1	! f0004384 92100011
	call _not_serviced	! f0004388 40025326
	or %g0,%l2,%o2	! f000438c 94100012
	ba,a Lf0003a94	! f0004390 30bffdc1
Lf0004394:
	call _flush_writebuffers	! f0004394 40024b74
	nop	! f0004398 01000000
	sethi %hi(_level3_spurious),%l0	! f000439c 213c04cf
	or %l0,%lo(_level3_spurious),%l0	! f00043a0 a0142128
	or %g0,3,%l1	! f00043a4 a2102003
	sethi %hi(_busname_vec),%l2	! f00043a8 253c044d
	or %l2,%lo(_busname_vec),%l2	! f00043ac a414a180
	srl %l4,7,%g1	! f00043b0 83352007
	andcc %g1,2,%g0	! f00043b4 80886002
	be Lf000441c	! f00043b8 02800019
	sethi %hi(_slvl2),%l5	! f00043bc 2b3c0451
	or %l5,%lo(_slvl2),%l5	! f00043c0 aa156084
Lf00043c4:
	ld [%l5+0],%g1	! f00043c4 c2056000
	orcc %g1,%g0,%g0	! f00043c8 80904000
	be Lf0004408	! f00043cc 0280000f
	nop	! f00043d0 01000000
	ld [%l5+16],%o0	! f00043d4 d0056010
	ld [%l5+20],%o2	! f00043d8 d4056014
	jmpl %g1+%g0,%o7	! f00043dc 9fc04000
	or %g0,%l6,%o1	! f00043e0 92100016
	orcc %o0,%g0,%g0	! f00043e4 80920000
	be,a Lf00043c4	! f00043e8 22bffff7
	add %l5,24,%l5	! f00043ec aa056018
	ld [%l5+4],%g1	! f00043f0 c2056004
	add %g1,1,%g1	! f00043f4 82006001
	st %g1,[%l5+4]	! f00043f8 c2256004
	sethi %hi(_slvl2_spurious),%g1	! f00043fc 033c04cf
	ba Lf0003a94	! f0004400 10bffda5
	st %g0,[%g1+%lo(_slvl2_spurious)]	! f0004404 c02061a8
Lf0004408:
	sethi %hi(_slvl2_spurious),%l0	! f0004408 213c04cf
	or %l0,%lo(_slvl2_spurious),%l0	! f000440c a01421a8
	or %g0,2,%l1	! f0004410 a2102002
	sethi %hi(_busname_svec),%l2	! f0004414 253c044d
	or %l2,%lo(_busname_svec),%l2	! f0004418 a414a170
Lf000441c:
	sethi %hi(_level3),%l5	! f000441c 2b3c0458
	or %l5,%lo(_level3),%l5	! f0004420 aa1560a4
Lf0004424:
	ld [%l5+0],%g1	! f0004424 c2056000
	orcc %g1,%g0,%g0	! f0004428 80904000
	be Lf0004468	! f000442c 0280000f
	nop	! f0004430 01000000
	ld [%l5+16],%o0	! f0004434 d0056010
	ld [%l5+20],%o2	! f0004438 d4056014
	jmpl %g1+%g0,%o7	! f000443c 9fc04000
	or %g0,%l6,%o1	! f0004440 92100016
	orcc %o0,%g0,%g0	! f0004444 80920000
	be,a Lf0004424	! f0004448 22bffff7
	add %l5,24,%l5	! f000444c aa056018
	ld [%l5+4],%g1	! f0004450 c2056004
	add %g1,1,%g1	! f0004454 82006001
	st %g1,[%l5+4]	! f0004458 c2256004
	sethi %hi(_level3_spurious),%g1	! f000445c 033c04cf
	ba Lf0003a94	! f0004460 10bffd8d
	st %g0,[%g1+%lo(_level3_spurious)]	! f0004464 c0206128
Lf0004468:
	or %g0,%l0,%o0	! f0004468 90100010
	or %g0,%l1,%o1	! f000446c 92100011
	call _not_serviced	! f0004470 400252ec
	or %g0,%l2,%o2	! f0004474 94100012
	ba,a Lf0003a94	! f0004478 30bffd87
Lf000447c:
	call _flush_writebuffers	! f000447c 40024b3a
	nop	! f0004480 01000000
	sethi %hi(_level4_spurious),%l0	! f0004484 213c04cf
	or %l0,%lo(_level4_spurious),%l0	! f0004488 a0142130
	or %g0,4,%l1	! f000448c a2102004
	sethi %hi(_busname_vec),%l2	! f0004490 253c044d
	or %l2,%lo(_busname_vec),%l2	! f0004494 a414a180
	sethi %hi(0x40000),%l5	! f0004498 2b000100
	andcc %l4,%l5,%g0	! f000449c 808d0015
	be Lf0004504	! f00044a0 02800019
	sethi %hi(_olvl4),%l5	! f00044a4 2b3c044e
	or %l5,%lo(_olvl4),%l5	! f00044a8 aa156054
Lf00044ac:
	ld [%l5+0],%g1	! f00044ac c2056000
	orcc %g1,%g0,%g0	! f00044b0 80904000
	be Lf00044f0	! f00044b4 0280000f
	nop	! f00044b8 01000000
	ld [%l5+16],%o0	! f00044bc d0056010
	ld [%l5+20],%o2	! f00044c0 d4056014
	jmpl %g1+%g0,%o7	! f00044c4 9fc04000
	or %g0,%l6,%o1	! f00044c8 92100016
	orcc %o0,%g0,%g0	! f00044cc 80920000
	be,a Lf00044ac	! f00044d0 22bffff7
	add %l5,24,%l5	! f00044d4 aa056018
	ld [%l5+4],%g1	! f00044d8 c2056004
	add %g1,1,%g1	! f00044dc 82006001
	st %g1,[%l5+4]	! f00044e0 c2256004
	sethi %hi(_olvl4_spurious),%g1	! f00044e4 033c04cf
	ba Lf0003a94	! f00044e8 10bffd6b
	st %g0,[%g1+%lo(_olvl4_spurious)]	! f00044ec c0206180
Lf00044f0:
	sethi %hi(_olvl4_spurious),%l0	! f00044f0 213c04cf
	or %l0,%lo(_olvl4_spurious),%l0	! f00044f4 a0142180
	or %g0,4,%l1	! f00044f8 a2102004
	sethi %hi(_busname_ovec),%l2	! f00044fc 253c044d
	or %l2,%lo(_busname_ovec),%l2	! f0004500 a414a160
Lf0004504:
	sethi %hi(_level4),%l5	! f0004504 2b3c0458
	or %l5,%lo(_level4),%l5	! f0004508 aa156194
Lf000450c:
	ld [%l5+0],%g1	! f000450c c2056000
	orcc %g1,%g0,%g0	! f0004510 80904000
	be Lf0004550	! f0004514 0280000f
	nop	! f0004518 01000000
	ld [%l5+16],%o0	! f000451c d0056010
	ld [%l5+20],%o2	! f0004520 d4056014
	jmpl %g1+%g0,%o7	! f0004524 9fc04000
	or %g0,%l6,%o1	! f0004528 92100016
	orcc %o0,%g0,%g0	! f000452c 80920000
	be,a Lf000450c	! f0004530 22bffff7
	add %l5,24,%l5	! f0004534 aa056018
	ld [%l5+4],%g1	! f0004538 c2056004
	add %g1,1,%g1	! f000453c 82006001
	st %g1,[%l5+4]	! f0004540 c2256004
	sethi %hi(_level4_spurious),%g1	! f0004544 033c04cf
	ba Lf0003a94	! f0004548 10bffd53
	st %g0,[%g1+%lo(_level4_spurious)]	! f000454c c0206130
Lf0004550:
	or %g0,%l0,%o0	! f0004550 90100010
	or %g0,%l1,%o1	! f0004554 92100011
	call _not_serviced	! f0004558 400252b2
	or %g0,%l2,%o2	! f000455c 94100012
	ba,a Lf0003a94	! f0004560 30bffd4d
Lf0004564:
	call _flush_writebuffers	! f0004564 40024b00
	nop	! f0004568 01000000
	sethi %hi(_level5_spurious),%l0	! f000456c 213c04cf
	or %l0,%lo(_level5_spurious),%l0	! f0004570 a0142138
	or %g0,5,%l1	! f0004574 a2102005
	sethi %hi(_busname_vec),%l2	! f0004578 253c044d
	or %l2,%lo(_busname_vec),%l2	! f000457c a414a180
	srl %l4,7,%g1	! f0004580 83352007
	andcc %g1,4,%g0	! f0004584 80886004
	be Lf00045ec	! f0004588 02800019
	sethi %hi(_slvl3),%l5	! f000458c 2b3c0451
	or %l5,%lo(_slvl3),%l5	! f0004590 aa156174
Lf0004594:
	ld [%l5+0],%g1	! f0004594 c2056000
	orcc %g1,%g0,%g0	! f0004598 80904000
	be Lf00045d8	! f000459c 0280000f
	nop	! f00045a0 01000000
	ld [%l5+16],%o0	! f00045a4 d0056010
	ld [%l5+20],%o2	! f00045a8 d4056014
	jmpl %g1+%g0,%o7	! f00045ac 9fc04000
	or %g0,%l6,%o1	! f00045b0 92100016
	orcc %o0,%g0,%g0	! f00045b4 80920000
	be,a Lf0004594	! f00045b8 22bffff7
	add %l5,24,%l5	! f00045bc aa056018
	ld [%l5+4],%g1	! f00045c0 c2056004
	add %g1,1,%g1	! f00045c4 82006001
	st %g1,[%l5+4]	! f00045c8 c2256004
	sethi %hi(_slvl3_spurious),%g1	! f00045cc 033c04cf
	ba Lf0003a94	! f00045d0 10bffd31
	st %g0,[%g1+%lo(_slvl3_spurious)]	! f00045d4 c02061b0
Lf00045d8:
	sethi %hi(_slvl3_spurious),%l0	! f00045d8 213c04cf
	or %l0,%lo(_slvl3_spurious),%l0	! f00045dc a01421b0
	or %g0,3,%l1	! f00045e0 a2102003
	sethi %hi(_busname_svec),%l2	! f00045e4 253c044d
	or %l2,%lo(_busname_svec),%l2	! f00045e8 a414a170
Lf00045ec:
	sethi %hi(_level5),%l5	! f00045ec 2b3c0458
	or %l5,%lo(_level5),%l5	! f00045f0 aa156284
Lf00045f4:
	ld [%l5+0],%g1	! f00045f4 c2056000
	orcc %g1,%g0,%g0	! f00045f8 80904000
	be Lf0004638	! f00045fc 0280000f
	nop	! f0004600 01000000
	ld [%l5+16],%o0	! f0004604 d0056010
	ld [%l5+20],%o2	! f0004608 d4056014
	jmpl %g1+%g0,%o7	! f000460c 9fc04000
	or %g0,%l6,%o1	! f0004610 92100016
	orcc %o0,%g0,%g0	! f0004614 80920000
	be,a Lf00045f4	! f0004618 22bffff7
	add %l5,24,%l5	! f000461c aa056018
	ld [%l5+4],%g1	! f0004620 c2056004
	add %g1,1,%g1	! f0004624 82006001
	st %g1,[%l5+4]	! f0004628 c2256004
	sethi %hi(_level5_spurious),%g1	! f000462c 033c04cf
	ba Lf0003a94	! f0004630 10bffd19
	st %g0,[%g1+%lo(_level5_spurious)]	! f0004634 c0206138
Lf0004638:
	or %g0,%l0,%o0	! f0004638 90100010
	or %g0,%l1,%o1	! f000463c 92100011
	call _not_serviced	! f0004640 40025278
	or %g0,%l2,%o2	! f0004644 94100012
	ba,a Lf0003a94	! f0004648 30bffd13
Lf000464c:
	call _flush_writebuffers	! f000464c 40024ac6
	nop	! f0004650 01000000
	sethi %hi(_level6_spurious),%l0	! f0004654 213c04cf
	or %l0,%lo(_level6_spurious),%l0	! f0004658 a0142140
	or %g0,6,%l1	! f000465c a2102006
	sethi %hi(_busname_vec),%l2	! f0004660 253c044d
	or %l2,%lo(_busname_vec),%l2	! f0004664 a414a180
	sethi %hi(0x10000),%l5	! f0004668 2b000040
	andcc %l4,%l5,%g0	! f000466c 808d0015
	be Lf00046d4	! f0004670 02800019
	sethi %hi(_olvl6),%l5	! f0004674 2b3c044e
	or %l5,%lo(_olvl6),%l5	! f0004678 aa156234
Lf000467c:
	ld [%l5+0],%g1	! f000467c c2056000
	orcc %g1,%g0,%g0	! f0004680 80904000
	be Lf00046c0	! f0004684 0280000f
	nop	! f0004688 01000000
	ld [%l5+16],%o0	! f000468c d0056010
	ld [%l5+20],%o2	! f0004690 d4056014
	jmpl %g1+%g0,%o7	! f0004694 9fc04000
	or %g0,%l6,%o1	! f0004698 92100016
	orcc %o0,%g0,%g0	! f000469c 80920000
	be,a Lf000467c	! f00046a0 22bffff7
	add %l5,24,%l5	! f00046a4 aa056018
	ld [%l5+4],%g1	! f00046a8 c2056004
	add %g1,1,%g1	! f00046ac 82006001
	st %g1,[%l5+4]	! f00046b0 c2256004
	sethi %hi(_olvl6_spurious),%g1	! f00046b4 033c04cf
	ba Lf0003a94	! f00046b8 10bffcf7
	st %g0,[%g1+%lo(_olvl6_spurious)]	! f00046bc c0206188
Lf00046c0:
	sethi %hi(_olvl6_spurious),%l0	! f00046c0 213c04cf
	or %l0,%lo(_olvl6_spurious),%l0	! f00046c4 a0142188
	or %g0,6,%l1	! f00046c8 a2102006
	sethi %hi(_busname_ovec),%l2	! f00046cc 253c044d
	or %l2,%lo(_busname_ovec),%l2	! f00046d0 a414a160
Lf00046d4:
	sethi %hi(_level6),%l5	! f00046d4 2b3c0458
	or %l5,%lo(_level6),%l5	! f00046d8 aa156374
Lf00046dc:
	ld [%l5+0],%g1	! f00046dc c2056000
	orcc %g1,%g0,%g0	! f00046e0 80904000
	be Lf0004720	! f00046e4 0280000f
	nop	! f00046e8 01000000
	ld [%l5+16],%o0	! f00046ec d0056010
	ld [%l5+20],%o2	! f00046f0 d4056014
	jmpl %g1+%g0,%o7	! f00046f4 9fc04000
	or %g0,%l6,%o1	! f00046f8 92100016
	orcc %o0,%g0,%g0	! f00046fc 80920000
	be,a Lf00046dc	! f0004700 22bffff7
	add %l5,24,%l5	! f0004704 aa056018
	ld [%l5+4],%g1	! f0004708 c2056004
	add %g1,1,%g1	! f000470c 82006001
	st %g1,[%l5+4]	! f0004710 c2256004
	sethi %hi(_level6_spurious),%g1	! f0004714 033c04cf
	ba Lf0003a94	! f0004718 10bffcdf
	st %g0,[%g1+%lo(_level6_spurious)]	! f000471c c0206140
Lf0004720:
	or %g0,%l0,%o0	! f0004720 90100010
	or %g0,%l1,%o1	! f0004724 92100011
	call _not_serviced	! f0004728 4002523e
	or %g0,%l2,%o2	! f000472c 94100012
	ba,a Lf0003a94	! f0004730 30bffcd9
Lf0004734:
	call _flush_writebuffers	! f0004734 40024a8c
	nop	! f0004738 01000000
	sethi %hi(_level7_spurious),%l0	! f000473c 213c04cf
	or %l0,%lo(_level7_spurious),%l0	! f0004740 a0142148
	or %g0,7,%l1	! f0004744 a2102007
	sethi %hi(_busname_vec),%l2	! f0004748 253c044d
	or %l2,%lo(_busname_vec),%l2	! f000474c a414a180
	srl %l4,7,%g1	! f0004750 83352007
	andcc %g1,8,%g0	! f0004754 80886008
	be Lf00047bc	! f0004758 02800019
	sethi %hi(_slvl4),%l5	! f000475c 2b3c0451
	or %l5,%lo(_slvl4),%l5	! f0004760 aa156264
Lf0004764:
	ld [%l5+0],%g1	! f0004764 c2056000
	orcc %g1,%g0,%g0	! f0004768 80904000
	be Lf00047a8	! f000476c 0280000f
	nop	! f0004770 01000000
	ld [%l5+16],%o0	! f0004774 d0056010
	ld [%l5+20],%o2	! f0004778 d4056014
	jmpl %g1+%g0,%o7	! f000477c 9fc04000
	or %g0,%l6,%o1	! f0004780 92100016
	orcc %o0,%g0,%g0	! f0004784 80920000
	be,a Lf0004764	! f0004788 22bffff7
	add %l5,24,%l5	! f000478c aa056018
	ld [%l5+4],%g1	! f0004790 c2056004
	add %g1,1,%g1	! f0004794 82006001
	st %g1,[%l5+4]	! f0004798 c2256004
	sethi %hi(_slvl4_spurious),%g1	! f000479c 033c04cf
	ba Lf0003a94	! f00047a0 10bffcbd
	st %g0,[%g1+%lo(_slvl4_spurious)]	! f00047a4 c02061b8
Lf00047a8:
	sethi %hi(_slvl4_spurious),%l0	! f00047a8 213c04cf
	or %l0,%lo(_slvl4_spurious),%l0	! f00047ac a01421b8
	or %g0,4,%l1	! f00047b0 a2102004
	sethi %hi(_busname_svec),%l2	! f00047b4 253c044d
	or %l2,%lo(_busname_svec),%l2	! f00047b8 a414a170
Lf00047bc:
	sethi %hi(_level7),%l5	! f00047bc 2b3c0459
	or %l5,%lo(_level7),%l5	! f00047c0 aa156064
Lf00047c4:
	ld [%l5+0],%g1	! f00047c4 c2056000
	orcc %g1,%g0,%g0	! f00047c8 80904000
	be Lf0004808	! f00047cc 0280000f
	nop	! f00047d0 01000000
	ld [%l5+16],%o0	! f00047d4 d0056010
	ld [%l5+20],%o2	! f00047d8 d4056014
	jmpl %g1+%g0,%o7	! f00047dc 9fc04000
	or %g0,%l6,%o1	! f00047e0 92100016
	orcc %o0,%g0,%g0	! f00047e4 80920000
	be,a Lf00047c4	! f00047e8 22bffff7
	add %l5,24,%l5	! f00047ec aa056018
	ld [%l5+4],%g1	! f00047f0 c2056004
	add %g1,1,%g1	! f00047f4 82006001
	st %g1,[%l5+4]	! f00047f8 c2256004
	sethi %hi(_level7_spurious),%g1	! f00047fc 033c04cf
	ba Lf0003a94	! f0004800 10bffca5
	st %g0,[%g1+%lo(_level7_spurious)]	! f0004804 c0206148
Lf0004808:
	or %g0,%l0,%o0	! f0004808 90100010
	or %g0,%l1,%o1	! f000480c 92100011
	call _not_serviced	! f0004810 40025204
	or %g0,%l2,%o2	! f0004814 94100012
	ba,a Lf0003a94	! f0004818 30bffc9f
Lf000481c:
	call _flush_writebuffers	! f000481c 40024a52
	nop	! f0004820 01000000
	sethi %hi(_level8_spurious),%l0	! f0004824 213c04cf
	or %l0,%lo(_level8_spurious),%l0	! f0004828 a0142150
	or %g0,8,%l1	! f000482c a2102008
	sethi %hi(_busname_vec),%l2	! f0004830 253c044d
	or %l2,%lo(_busname_vec),%l2	! f0004834 a414a180
	sethi %hi(0x100000),%l5	! f0004838 2b000400
	andcc %l4,%l5,%g0	! f000483c 808d0015
	be Lf00048a4	! f0004840 02800019
	sethi %hi(_olvl8),%l5	! f0004844 2b3c044f
	or %l5,%lo(_olvl8),%l5	! f0004848 aa156014
Lf000484c:
	ld [%l5+0],%g1	! f000484c c2056000
	orcc %g1,%g0,%g0	! f0004850 80904000
	be Lf0004890	! f0004854 0280000f
	nop	! f0004858 01000000
	ld [%l5+16],%o0	! f000485c d0056010
	ld [%l5+20],%o2	! f0004860 d4056014
	jmpl %g1+%g0,%o7	! f0004864 9fc04000
	or %g0,%l6,%o1	! f0004868 92100016
	orcc %o0,%g0,%g0	! f000486c 80920000
	be,a Lf000484c	! f0004870 22bffff7
	add %l5,24,%l5	! f0004874 aa056018
	ld [%l5+4],%g1	! f0004878 c2056004
	add %g1,1,%g1	! f000487c 82006001
	st %g1,[%l5+4]	! f0004880 c2256004
	sethi %hi(_olvl8_spurious),%g1	! f0004884 033c04cf
	ba Lf0003a94	! f0004888 10bffc83
	st %g0,[%g1+%lo(_olvl8_spurious)]	! f000488c c0206190
Lf0004890:
	sethi %hi(_olvl8_spurious),%l0	! f0004890 213c04cf
	or %l0,%lo(_olvl8_spurious),%l0	! f0004894 a0142190
	or %g0,8,%l1	! f0004898 a2102008
	sethi %hi(_busname_ovec),%l2	! f000489c 253c044d
	or %l2,%lo(_busname_ovec),%l2	! f00048a0 a414a160
Lf00048a4:
	sethi %hi(_level8),%l5	! f00048a4 2b3c0459
	or %l5,%lo(_level8),%l5	! f00048a8 aa156154
Lf00048ac:
	ld [%l5+0],%g1	! f00048ac c2056000
	orcc %g1,%g0,%g0	! f00048b0 80904000
	be Lf00048f0	! f00048b4 0280000f
	nop	! f00048b8 01000000
	ld [%l5+16],%o0	! f00048bc d0056010
	ld [%l5+20],%o2	! f00048c0 d4056014
	jmpl %g1+%g0,%o7	! f00048c4 9fc04000
	or %g0,%l6,%o1	! f00048c8 92100016
	orcc %o0,%g0,%g0	! f00048cc 80920000
	be,a Lf00048ac	! f00048d0 22bffff7
	add %l5,24,%l5	! f00048d4 aa056018
	ld [%l5+4],%g1	! f00048d8 c2056004
	add %g1,1,%g1	! f00048dc 82006001
	st %g1,[%l5+4]	! f00048e0 c2256004
	sethi %hi(_level8_spurious),%g1	! f00048e4 033c04cf
	ba Lf0003a94	! f00048e8 10bffc6b
	st %g0,[%g1+%lo(_level8_spurious)]	! f00048ec c0206150
Lf00048f0:
	or %g0,%l0,%o0	! f00048f0 90100010
	or %g0,%l1,%o1	! f00048f4 92100011
	call _not_serviced	! f00048f8 400251ca
	or %g0,%l2,%o2	! f00048fc 94100012
	ba,a Lf0003a94	! f0004900 30bffc65
Lf0004904:
	call _flush_writebuffers	! f0004904 40024a18
	nop	! f0004908 01000000
	sethi %hi(_level9_spurious),%l0	! f000490c 213c04cf
	or %l0,%lo(_level9_spurious),%l0	! f0004910 a0142158
	or %g0,9,%l1	! f0004914 a2102009
	sethi %hi(_busname_vec),%l2	! f0004918 253c044d
	or %l2,%lo(_busname_vec),%l2	! f000491c a414a180
	sethi %hi(0x200000),%l5	! f0004920 2b000800
	andcc %l4,%l5,%g0	! f0004924 808d0015
	be Lf000498c	! f0004928 02800019
	sethi %hi(_olvl9),%l5	! f000492c 2b3c044f
	or %l5,%lo(_olvl9),%l5	! f0004930 aa156104
Lf0004934:
	ld [%l5+0],%g1	! f0004934 c2056000
	orcc %g1,%g0,%g0	! f0004938 80904000
	be Lf0004978	! f000493c 0280000f
	nop	! f0004940 01000000
	ld [%l5+16],%o0	! f0004944 d0056010
	ld [%l5+20],%o2	! f0004948 d4056014
	jmpl %g1+%g0,%o7	! f000494c 9fc04000
	or %g0,%l6,%o1	! f0004950 92100016
	orcc %o0,%g0,%g0	! f0004954 80920000
	be,a Lf0004934	! f0004958 22bffff7
	add %l5,24,%l5	! f000495c aa056018
	ld [%l5+4],%g1	! f0004960 c2056004
	add %g1,1,%g1	! f0004964 82006001
	st %g1,[%l5+4]	! f0004968 c2256004
	sethi %hi(_olvl9_spurious),%g1	! f000496c 033c04cf
	ba Lf0003a94	! f0004970 10bffc49
	st %g0,[%g1+%lo(_olvl9_spurious)]	! f0004974 c0206198
Lf0004978:
	sethi %hi(_olvl9_spurious),%l0	! f0004978 213c04cf
	or %l0,%lo(_olvl9_spurious),%l0	! f000497c a0142198
	or %g0,9,%l1	! f0004980 a2102009
	sethi %hi(_busname_ovec),%l2	! f0004984 253c044d
	or %l2,%lo(_busname_ovec),%l2	! f0004988 a414a160
Lf000498c:
	srl %l4,7,%g1	! f000498c 83352007
	andcc %g1,16,%g0	! f0004990 80886010
	be Lf00049f8	! f0004994 02800019
	sethi %hi(_slvl5),%l5	! f0004998 2b3c0451
	or %l5,%lo(_slvl5),%l5	! f000499c aa156354
Lf00049a0:
	ld [%l5+0],%g1	! f00049a0 c2056000
	orcc %g1,%g0,%g0	! f00049a4 80904000
	be Lf00049e4	! f00049a8 0280000f
	nop	! f00049ac 01000000
	ld [%l5+16],%o0	! f00049b0 d0056010
	ld [%l5+20],%o2	! f00049b4 d4056014
	jmpl %g1+%g0,%o7	! f00049b8 9fc04000
	or %g0,%l6,%o1	! f00049bc 92100016
	orcc %o0,%g0,%g0	! f00049c0 80920000
	be,a Lf00049a0	! f00049c4 22bffff7
	add %l5,24,%l5	! f00049c8 aa056018
	ld [%l5+4],%g1	! f00049cc c2056004
	add %g1,1,%g1	! f00049d0 82006001
	st %g1,[%l5+4]	! f00049d4 c2256004
	sethi %hi(_slvl5_spurious),%g1	! f00049d8 033c04cf
	ba Lf0003a94	! f00049dc 10bffc2e
	st %g0,[%g1+%lo(_slvl5_spurious)]	! f00049e0 c02061c0
Lf00049e4:
	sethi %hi(_slvl5_spurious),%l0	! f00049e4 213c04cf
	or %l0,%lo(_slvl5_spurious),%l0	! f00049e8 a01421c0
	or %g0,5,%l1	! f00049ec a2102005
	sethi %hi(_busname_svec),%l2	! f00049f0 253c044d
	or %l2,%lo(_busname_svec),%l2	! f00049f4 a414a170
Lf00049f8:
	sethi %hi(_level9),%l5	! f00049f8 2b3c0459
	or %l5,%lo(_level9),%l5	! f00049fc aa156244
Lf0004a00:
	ld [%l5+0],%g1	! f0004a00 c2056000
	orcc %g1,%g0,%g0	! f0004a04 80904000
	be Lf0004a44	! f0004a08 0280000f
	nop	! f0004a0c 01000000
	ld [%l5+16],%o0	! f0004a10 d0056010
	ld [%l5+20],%o2	! f0004a14 d4056014
	jmpl %g1+%g0,%o7	! f0004a18 9fc04000
	or %g0,%l6,%o1	! f0004a1c 92100016
	orcc %o0,%g0,%g0	! f0004a20 80920000
	be,a Lf0004a00	! f0004a24 22bffff7
	add %l5,24,%l5	! f0004a28 aa056018
	ld [%l5+4],%g1	! f0004a2c c2056004
	add %g1,1,%g1	! f0004a30 82006001
	st %g1,[%l5+4]	! f0004a34 c2256004
	sethi %hi(_level9_spurious),%g1	! f0004a38 033c04cf
	ba Lf0003a94	! f0004a3c 10bffc16
	st %g0,[%g1+%lo(_level9_spurious)]	! f0004a40 c0206158
Lf0004a44:
	or %g0,%l0,%o0	! f0004a44 90100010
	or %g0,%l1,%o1	! f0004a48 92100011
	call _not_serviced	! f0004a4c 40025175
	or %g0,%l2,%o2	! f0004a50 94100012
	ba,a Lf0003a94	! f0004a54 30bffc10
Lf0004a58:
	call _flush_writebuffers	! f0004a58 400249c3
	nop	! f0004a5c 01000000
	sethi %hi(_level11_spurious),%l0	! f0004a60 213c04cf
	or %l0,%lo(_level11_spurious),%l0	! f0004a64 a01420f8
	or %g0,11,%l1	! f0004a68 a210200b
	sethi %hi(_busname_vec),%l2	! f0004a6c 253c044d
	or %l2,%lo(_busname_vec),%l2	! f0004a70 a414a180
	sethi %hi(0x400000),%l5	! f0004a74 2b001000
	andcc %l4,%l5,%g0	! f0004a78 808d0015
	be Lf0004ae0	! f0004a7c 02800019
	sethi %hi(_olvl11),%l5	! f0004a80 2b3c044f
	or %l5,%lo(_olvl11),%l5	! f0004a84 aa1562e4
Lf0004a88:
	ld [%l5+0],%g1	! f0004a88 c2056000
	orcc %g1,%g0,%g0	! f0004a8c 80904000
	be Lf0004acc	! f0004a90 0280000f
	nop	! f0004a94 01000000
	ld [%l5+16],%o0	! f0004a98 d0056010
	ld [%l5+20],%o2	! f0004a9c d4056014
	jmpl %g1+%g0,%o7	! f0004aa0 9fc04000
	or %g0,%l6,%o1	! f0004aa4 92100016
	orcc %o0,%g0,%g0	! f0004aa8 80920000
	be,a Lf0004a88	! f0004aac 22bffff7
	add %l5,24,%l5	! f0004ab0 aa056018
	ld [%l5+4],%g1	! f0004ab4 c2056004
	add %g1,1,%g1	! f0004ab8 82006001
	st %g1,[%l5+4]	! f0004abc c2256004
	sethi %hi(_olvl11_spurious),%g1	! f0004ac0 033c04cf
	ba Lf0003a94	! f0004ac4 10bffbf4
	st %g0,[%g1+%lo(_olvl11_spurious)]	! f0004ac8 c0206168
Lf0004acc:
	sethi %hi(_olvl11_spurious),%l0	! f0004acc 213c04cf
	or %l0,%lo(_olvl11_spurious),%l0	! f0004ad0 a0142168
	or %g0,11,%l1	! f0004ad4 a210200b
	sethi %hi(_busname_ovec),%l2	! f0004ad8 253c044d
	or %l2,%lo(_busname_ovec),%l2	! f0004adc a414a160
Lf0004ae0:
	srl %l4,7,%g1	! f0004ae0 83352007
	andcc %g1,32,%g0	! f0004ae4 80886020
	be Lf0004b4c	! f0004ae8 02800019
	sethi %hi(_slvl6),%l5	! f0004aec 2b3c0452
	or %l5,%lo(_slvl6),%l5	! f0004af0 aa156044
Lf0004af4:
	ld [%l5+0],%g1	! f0004af4 c2056000
	orcc %g1,%g0,%g0	! f0004af8 80904000
	be Lf0004b38	! f0004afc 0280000f
	nop	! f0004b00 01000000
	ld [%l5+16],%o0	! f0004b04 d0056010
	ld [%l5+20],%o2	! f0004b08 d4056014
	jmpl %g1+%g0,%o7	! f0004b0c 9fc04000
	or %g0,%l6,%o1	! f0004b10 92100016
	orcc %o0,%g0,%g0	! f0004b14 80920000
	be,a Lf0004af4	! f0004b18 22bffff7
	add %l5,24,%l5	! f0004b1c aa056018
	ld [%l5+4],%g1	! f0004b20 c2056004
	add %g1,1,%g1	! f0004b24 82006001
	st %g1,[%l5+4]	! f0004b28 c2256004
	sethi %hi(_slvl6_spurious),%g1	! f0004b2c 033c04cf
	ba Lf0003a94	! f0004b30 10bffbd9
	st %g0,[%g1+%lo(_slvl6_spurious)]	! f0004b34 c02061c8
Lf0004b38:
	sethi %hi(_slvl6_spurious),%l0	! f0004b38 213c04cf
	or %l0,%lo(_slvl6_spurious),%l0	! f0004b3c a01421c8
	or %g0,6,%l1	! f0004b40 a2102006
	sethi %hi(_busname_svec),%l2	! f0004b44 253c044d
	or %l2,%lo(_busname_svec),%l2	! f0004b48 a414a170
Lf0004b4c:
	sethi %hi(_level11),%l5	! f0004b4c 2b3c045a
	or %l5,%lo(_level11),%l5	! f0004b50 aa156024
Lf0004b54:
	ld [%l5+0],%g1	! f0004b54 c2056000
	orcc %g1,%g0,%g0	! f0004b58 80904000
	be Lf0004b98	! f0004b5c 0280000f
	nop	! f0004b60 01000000
	ld [%l5+16],%o0	! f0004b64 d0056010
	ld [%l5+20],%o2	! f0004b68 d4056014
	jmpl %g1+%g0,%o7	! f0004b6c 9fc04000
	or %g0,%l6,%o1	! f0004b70 92100016
	orcc %o0,%g0,%g0	! f0004b74 80920000
	be,a Lf0004b54	! f0004b78 22bffff7
	add %l5,24,%l5	! f0004b7c aa056018
	ld [%l5+4],%g1	! f0004b80 c2056004
	add %g1,1,%g1	! f0004b84 82006001
	st %g1,[%l5+4]	! f0004b88 c2256004
	sethi %hi(_level11_spurious),%g1	! f0004b8c 033c04cf
	ba Lf0003a94	! f0004b90 10bffbc1
	st %g0,[%g1+%lo(_level11_spurious)]	! f0004b94 c02060f8
Lf0004b98:
	or %g0,%l0,%o0	! f0004b98 90100010
	or %g0,%l1,%o1	! f0004b9c 92100011
	call _not_serviced	! f0004ba0 40025120
	or %g0,%l2,%o2	! f0004ba4 94100012
	ba,a Lf0003a94	! f0004ba8 30bffbbb
Lf0004bac:
	call _flush_writebuffers	! f0004bac 4002496e
	nop	! f0004bb0 01000000
	sethi %hi(_level12_spurious),%l0	! f0004bb4 213c04cf
	or %l0,%lo(_level12_spurious),%l0	! f0004bb8 a0142100
	or %g0,12,%l1	! f0004bbc a210200c
	sethi %hi(_busname_vec),%l2	! f0004bc0 253c044d
	or %l2,%lo(_busname_vec),%l2	! f0004bc4 a414a180
	sethi %hi(0xc000),%l5	! f0004bc8 2b000030
	andcc %l4,%l5,%g0	! f0004bcc 808d0015
	be Lf0004c34	! f0004bd0 02800019
	sethi %hi(_olvl12),%l5	! f0004bd4 2b3c044f
	or %l5,%lo(_olvl12),%l5	! f0004bd8 aa1563d4
Lf0004bdc:
	ld [%l5+0],%g1	! f0004bdc c2056000
	orcc %g1,%g0,%g0	! f0004be0 80904000
	be Lf0004c20	! f0004be4 0280000f
	nop	! f0004be8 01000000
	ld [%l5+16],%o0	! f0004bec d0056010
	ld [%l5+20],%o2	! f0004bf0 d4056014
	jmpl %g1+%g0,%o7	! f0004bf4 9fc04000
	or %g0,%l6,%o1	! f0004bf8 92100016
	orcc %o0,%g0,%g0	! f0004bfc 80920000
	be,a Lf0004bdc	! f0004c00 22bffff7
	add %l5,24,%l5	! f0004c04 aa056018
	ld [%l5+4],%g1	! f0004c08 c2056004
	add %g1,1,%g1	! f0004c0c 82006001
	st %g1,[%l5+4]	! f0004c10 c2256004
	sethi %hi(_olvl12_spurious),%g1	! f0004c14 033c04cf
	ba Lf0003a94	! f0004c18 10bffb9f
	st %g0,[%g1+%lo(_olvl12_spurious)]	! f0004c1c c0206170
Lf0004c20:
	sethi %hi(_olvl12_spurious),%l0	! f0004c20 213c04cf
	or %l0,%lo(_olvl12_spurious),%l0	! f0004c24 a0142170
	or %g0,12,%l1	! f0004c28 a210200c
	sethi %hi(_busname_ovec),%l2	! f0004c2c 253c044d
	or %l2,%lo(_busname_ovec),%l2	! f0004c30 a414a160
Lf0004c34:
	sethi %hi(_level12),%l5	! f0004c34 2b3c045a
	or %l5,%lo(_level12),%l5	! f0004c38 aa156114
Lf0004c3c:
	ld [%l5+0],%g1	! f0004c3c c2056000
	orcc %g1,%g0,%g0	! f0004c40 80904000
	be Lf0004c80	! f0004c44 0280000f
	nop	! f0004c48 01000000
	ld [%l5+16],%o0	! f0004c4c d0056010
	ld [%l5+20],%o2	! f0004c50 d4056014
	jmpl %g1+%g0,%o7	! f0004c54 9fc04000
	or %g0,%l6,%o1	! f0004c58 92100016
	orcc %o0,%g0,%g0	! f0004c5c 80920000
	be,a Lf0004c3c	! f0004c60 22bffff7
	add %l5,24,%l5	! f0004c64 aa056018
	ld [%l5+4],%g1	! f0004c68 c2056004
	add %g1,1,%g1	! f0004c6c 82006001
	st %g1,[%l5+4]	! f0004c70 c2256004
	sethi %hi(_level12_spurious),%g1	! f0004c74 033c04cf
	ba Lf0003a94	! f0004c78 10bffb87
	st %g0,[%g1+%lo(_level12_spurious)]	! f0004c7c c0206100
Lf0004c80:
	or %g0,%l0,%o0	! f0004c80 90100010
	or %g0,%l1,%o1	! f0004c84 92100011
	call _not_serviced	! f0004c88 400250e6
	or %g0,%l2,%o2	! f0004c8c 94100012
	ba,a Lf0003a94	! f0004c90 30bffb81
Lf0004c94:
	call _flush_writebuffers	! f0004c94 40024934
	nop	! f0004c98 01000000
	sethi %hi(_level13_spurious),%l0	! f0004c9c 213c04cf
	or %l0,%lo(_level13_spurious),%l0	! f0004ca0 a0142108
	or %g0,13,%l1	! f0004ca4 a210200d
	sethi %hi(_busname_vec),%l2	! f0004ca8 253c044d
	or %l2,%lo(_busname_vec),%l2	! f0004cac a414a180
	sethi %hi(0x20000),%l5	! f0004cb0 2b000080
	andcc %l4,%l5,%g0	! f0004cb4 808d0015
	be Lf0004d1c	! f0004cb8 02800019
	sethi %hi(_olvl13),%l5	! f0004cbc 2b3c0450
	or %l5,%lo(_olvl13),%l5	! f0004cc0 aa1560c4
Lf0004cc4:
	ld [%l5+0],%g1	! f0004cc4 c2056000
	orcc %g1,%g0,%g0	! f0004cc8 80904000
	be Lf0004d08	! f0004ccc 0280000f
	nop	! f0004cd0 01000000
	ld [%l5+16],%o0	! f0004cd4 d0056010
	ld [%l5+20],%o2	! f0004cd8 d4056014
	jmpl %g1+%g0,%o7	! f0004cdc 9fc04000
	or %g0,%l6,%o1	! f0004ce0 92100016
	orcc %o0,%g0,%g0	! f0004ce4 80920000
	be,a Lf0004cc4	! f0004ce8 22bffff7
	add %l5,24,%l5	! f0004cec aa056018
	ld [%l5+4],%g1	! f0004cf0 c2056004
	add %g1,1,%g1	! f0004cf4 82006001
	st %g1,[%l5+4]	! f0004cf8 c2256004
	sethi %hi(_olvl13_spurious),%g1	! f0004cfc 033c04cf
	ba Lf0003a94	! f0004d00 10bffb65
	st %g0,[%g1+%lo(_olvl13_spurious)]	! f0004d04 c0206178
Lf0004d08:
	sethi %hi(_olvl13_spurious),%l0	! f0004d08 213c04cf
	or %l0,%lo(_olvl13_spurious),%l0	! f0004d0c a0142178
	or %g0,13,%l1	! f0004d10 a210200d
	sethi %hi(_busname_ovec),%l2	! f0004d14 253c044d
	or %l2,%lo(_busname_ovec),%l2	! f0004d18 a414a160
Lf0004d1c:
	srl %l4,7,%g1	! f0004d1c 83352007
	andcc %g1,64,%g0	! f0004d20 80886040
	be Lf0004d88	! f0004d24 02800019
	sethi %hi(_slvl7),%l5	! f0004d28 2b3c0452
	or %l5,%lo(_slvl7),%l5	! f0004d2c aa156134
Lf0004d30:
	ld [%l5+0],%g1	! f0004d30 c2056000
	orcc %g1,%g0,%g0	! f0004d34 80904000
	be Lf0004d74	! f0004d38 0280000f
	nop	! f0004d3c 01000000
	ld [%l5+16],%o0	! f0004d40 d0056010
	ld [%l5+20],%o2	! f0004d44 d4056014
	jmpl %g1+%g0,%o7	! f0004d48 9fc04000
	or %g0,%l6,%o1	! f0004d4c 92100016
	orcc %o0,%g0,%g0	! f0004d50 80920000
	be,a Lf0004d30	! f0004d54 22bffff7
	add %l5,24,%l5	! f0004d58 aa056018
	ld [%l5+4],%g1	! f0004d5c c2056004
	add %g1,1,%g1	! f0004d60 82006001
	st %g1,[%l5+4]	! f0004d64 c2256004
	sethi %hi(_slvl7_spurious),%g1	! f0004d68 033c04cf
	ba Lf0003a94	! f0004d6c 10bffb4a
	st %g0,[%g1+%lo(_slvl7_spurious)]	! f0004d70 c02061d0
Lf0004d74:
	sethi %hi(_slvl7_spurious),%l0	! f0004d74 213c04cf
	or %l0,%lo(_slvl7_spurious),%l0	! f0004d78 a01421d0
	or %g0,7,%l1	! f0004d7c a2102007
	sethi %hi(_busname_svec),%l2	! f0004d80 253c044d
	or %l2,%lo(_busname_svec),%l2	! f0004d84 a414a170
Lf0004d88:
	sethi %hi(_level13),%l5	! f0004d88 2b3c045a
	or %l5,%lo(_level13),%l5	! f0004d8c aa156204
Lf0004d90:
	ld [%l5+0],%g1	! f0004d90 c2056000
	orcc %g1,%g0,%g0	! f0004d94 80904000
	be Lf0004dd4	! f0004d98 0280000f
	nop	! f0004d9c 01000000
	ld [%l5+16],%o0	! f0004da0 d0056010
	ld [%l5+20],%o2	! f0004da4 d4056014
	jmpl %g1+%g0,%o7	! f0004da8 9fc04000
	or %g0,%l6,%o1	! f0004dac 92100016
	orcc %o0,%g0,%g0	! f0004db0 80920000
	be,a Lf0004d90	! f0004db4 22bffff7
	add %l5,24,%l5	! f0004db8 aa056018
	ld [%l5+4],%g1	! f0004dbc c2056004
	add %g1,1,%g1	! f0004dc0 82006001
	st %g1,[%l5+4]	! f0004dc4 c2256004
	sethi %hi(_level13_spurious),%g1	! f0004dc8 033c04cf
	ba Lf0003a94	! f0004dcc 10bffb32
	st %g0,[%g1+%lo(_level13_spurious)]	! f0004dd0 c0206108
Lf0004dd4:
	or %g0,%l0,%o0	! f0004dd4 90100010
	or %g0,%l1,%o1	! f0004dd8 92100011
	call _not_serviced	! f0004ddc 40025091
	or %g0,%l2,%o2	! f0004de0 94100012
	ba,a Lf0003a94	! f0004de4 30bffb2c
Lf0004de8:
	call _flush_writebuffers	! f0004de8 400248df
	nop	! f0004dec 01000000
	sethi %hi(_level14_spurious),%l0	! f0004df0 213c04cf
	or %l0,%lo(_level14_spurious),%l0	! f0004df4 a0142110
	or %g0,14,%l1	! f0004df8 a210200e
	sethi %hi(_busname_vec),%l2	! f0004dfc 253c044d
	or %l2,%lo(_busname_vec),%l2	! f0004e00 a414a180
	sethi %hi(_level14),%l5	! f0004e04 2b3c045a
	or %l5,%lo(_level14),%l5	! f0004e08 aa1562f4
Lf0004e0c:
	ld [%l5+0],%g1	! f0004e0c c2056000
	orcc %g1,%g0,%g0	! f0004e10 80904000
	be Lf0004e50	! f0004e14 0280000f
	nop	! f0004e18 01000000
	ld [%l5+16],%o0	! f0004e1c d0056010
	ld [%l5+20],%o2	! f0004e20 d4056014
	jmpl %g1+%g0,%o7	! f0004e24 9fc04000
	or %g0,%l6,%o1	! f0004e28 92100016
	orcc %o0,%g0,%g0	! f0004e2c 80920000
	be,a Lf0004e0c	! f0004e30 22bffff7
	add %l5,24,%l5	! f0004e34 aa056018
	ld [%l5+4],%g1	! f0004e38 c2056004
	add %g1,1,%g1	! f0004e3c 82006001
	st %g1,[%l5+4]	! f0004e40 c2256004
	sethi %hi(_level14_spurious),%g1	! f0004e44 033c04cf
	ba Lf0003a94	! f0004e48 10bffb13
	st %g0,[%g1+%lo(_level14_spurious)]	! f0004e4c c0206110
Lf0004e50:
	or %g0,%l0,%o0	! f0004e50 90100010
	or %g0,%l1,%o1	! f0004e54 92100011
	call _not_serviced	! f0004e58 40025072
	or %g0,%l2,%o2	! f0004e5c 94100012
	ba,a Lf0003a94	! f0004e60 30bffb0d
Lf0004e64:
	call _l15_async_fault	! f0004e64 400248b0
	or %g0,%l4,%o0	! f0004e68 90100014
	ba,a Lf0003a94	! f0004e6c 30bffb0a
level10:
	sethi %hi(0xfeffd000),%l5	! f0004e70 2b3fbff4
	ld [%l5+%g0],%g1	! f0004e74 c2054000
	sethi %hi(_clk_intr),%g2	! f0004e78 053c04bc
	ld [%g2+%lo(_clk_intr)],%g3	! f0004e7c c600a1f8
	add %g3,1,%g3	! f0004e80 8600e001
	st %g3,[%g2+%lo(_clk_intr)]	! f0004e84 c620a1f8
	ld [%l6+4],%o0	! f0004e88 d005a004
	call _sparc_hardclock	! f0004e8c 40024a2e
	ld [%l6+0],%o1	! f0004e90 d205a000
	ba,a Lf0003a94	! f0004e94 30bffb00
_flush_windows:
Lf0004e98:
	save %sp,-64,%sp	! f0004e98 9de3bfc0
	save %sp,-64,%sp	! f0004e9c 9de3bfc0
	save %sp,-64,%sp	! f0004ea0 9de3bfc0
	save %sp,-64,%sp	! f0004ea4 9de3bfc0
	save %sp,-64,%sp	! f0004ea8 9de3bfc0
	save %sp,-64,%sp	! f0004eac 9de3bfc0
	restore %g0,%g0,%g0	! f0004eb0 81e80000
	restore %g0,%g0,%g0	! f0004eb4 81e80000
	restore %g0,%g0,%g0	! f0004eb8 81e80000
	restore %g0,%g0,%g0	! f0004ebc 81e80000
	restore %g0,%g0,%g0	! f0004ec0 81e80000
	jmpl %i7+8,%g0	! f0004ec4 81c7e008
	restore %g0,%g0,%g0	! f0004ec8 81e80000
_reset_windows:
Lf0004ecc:
	rd %psr,%g1	! f0004ecc 83480000
	and %g1,31,%g1	! f0004ed0 8208601f
	sethi %hi(Lf000303c),%g3	! f0004ed4 073c000c
	ld [%g3+%lo(Lf000303c)],%g3	! f0004ed8 c600e03c
	add %g1,1,%g2	! f0004edc 84006001
	subcc %g2,%g3,%g0	! f0004ee0 80a08003
	be,a Lf0004eec	! f0004ee4 22800002
	or %g0,%g0,%g2	! f0004ee8 84100000
Lf0004eec:
	or %g0,1,%g3	! f0004eec 86102001
	sll %g3,%g2,%g3	! f0004ef0 8728c002
	jmpl %o7+8,%g0	! f0004ef4 81c3e008
	wr %g3,%g0,%wim	! f0004ef8 8190c000
_flush_user_windows:
Lf0004efc:
	sethi %hi(_active_pcb),%g5	! f0004efc 0b3c0428
	or %g5,%lo(_active_pcb),%g5	! f0004f00 8a116024
	ld [%g5+%g0],%g5	! f0004f04 ca014000
	ld [%g5+12],%g1	! f0004f08 c201600c
	orcc %g1,%g0,%g0	! f0004f0c 80904000
	be Lf0004f44	! f0004f10 0280000d
	or %g0,%g0,%g2	! f0004f14 84100000
Lf0004f18:
	save %sp,-64,%sp	! f0004f18 9de3bfc0
	sethi %hi(_active_pcb),%g5	! f0004f1c 0b3c0428
	or %g5,%lo(_active_pcb),%g5	! f0004f20 8a116024
	ld [%g5+%g0],%g5	! f0004f24 ca014000
	ld [%g5+12],%g1	! f0004f28 c201600c
	orcc %g1,%g0,%g0	! f0004f2c 80904000
	bne Lf0004f18	! f0004f30 12bffffa
	add %g2,1,%g2	! f0004f34 8400a001
Lf0004f38:
	subcc %g2,1,%g2	! f0004f38 84a0a001
	bne Lf0004f38	! f0004f3c 12bfffff
	restore %g0,%g0,%g0	! f0004f40 81e80000
Lf0004f44:
	jmpl %o7+8,%g0	! f0004f44 81c3e008
	nop	! f0004f48 01000000
_trash_user_windows:
	sethi %hi(_active_pcb),%g5	! f0004f4c 0b3c0428
	or %g5,%lo(_active_pcb),%g5	! f0004f50 8a116024
	ld [%g5+%g0],%g5	! f0004f54 ca014000
	ld [%g5+12],%g1	! f0004f58 c201600c
	orcc %g1,%g0,%g0	! f0004f5c 80904000
	be Lf0004fc8	! f0004f60 0280001a
	nop	! f0004f64 01000000
	rd %psr,%g4	! f0004f68 89480000
	or %g4,3840,%g1	! f0004f6c 82112f00
	wr %g1,%g0,%psr	! f0004f70 81884000
	nop	! f0004f74 01000000
	nop	! f0004f78 01000000
	nop	! f0004f7c 01000000
	ld [%g5+12],%g1	! f0004f80 c201600c
	st %g0,[%g5+12]	! f0004f84 c021600c
	sethi %hi(Lf000303c),%g5	! f0004f88 0b3c000c
	ld [%g5+%lo(Lf000303c)],%g5	! f0004f8c ca01603c
	ba Lf0004fac	! f0004f90 10800007
	sub %g5,1,%g5	! f0004f94 8a216001
Lf0004f98:
	srl %g2,1,%g3	! f0004f98 8730a001
	sll %g2,%g5,%g2	! f0004f9c 85288005
	or %g2,%g3,%g2	! f0004fa0 84108003
	wr %g2,%g0,%wim	! f0004fa4 81908000
	andn %g1,%g2,%g1	! f0004fa8 82284002
Lf0004fac:
	orcc %g1,%g0,%g0	! f0004fac 80904000
	bne,a Lf0004f98	! f0004fb0 32bffffa
	rd %wim,%g2	! f0004fb4 85500000
	wr %g4,%g0,%psr	! f0004fb8 81890000
	nop	! f0004fbc 01000000
	nop	! f0004fc0 01000000
	nop	! f0004fc4 01000000
Lf0004fc8:
	sethi %hi(_active_pcb),%g5	! f0004fc8 0b3c0428
	or %g5,%lo(_active_pcb),%g5	! f0004fcc 8a116024
	ld [%g5+%g0],%g5	! f0004fd0 ca014000
	jmpl %o7+8,%g0	! f0004fd4 81c3e008
	st %g0,[%g5+560]	! f0004fd8 c0216230
Lf0004fdc:
	sethi %hi(_active_pcb),%l5	! f0004fdc 2b3c0428
	or %l5,%lo(_active_pcb),%l5	! f0004fe0 aa156024
	ld [%l5+%g0],%l5	! f0004fe4 ea054000
	ld [%l5+660],%l4	! f0004fe8 e8056294
	rd %wim,%l3	! f0004fec a7500000
	or %l4,1,%l4	! f0004ff0 a8152001
	st %l4,[%l5+660]	! f0004ff4 e8256294
	srl %l3,%l0,%l3	! f0004ff8 a734c010
	andcc %l3,1,%g0	! f0004ffc 808ce001
	bne,a Lf00050e0	! f0005000 32800038
	wr %l0,%g0,%psr	! f0005004 818c0000
	or %g0,%g1,%l5	! f0005008 aa100001
	or %g0,%g2,%l6	! f000500c ac100002
	or %g0,%g3,%l7	! f0005010 ae100003
	rd %wim,%g2	! f0005014 85500000
	wr %g0,0,%wim	! f0005018 81902000
	or %g0,%l0,%g3	! f000501c 86100010
	ba Lf0005068	! f0005020 10800012
	save %g0,%g0,%g0	! f0005024 81e00000
Lf0005028:
	or %g0,%g0,%l1	! f0005028 a2100000
	or %g0,%g0,%l2	! f000502c a4100000
	or %g0,%g0,%l3	! f0005030 a6100000
	or %g0,%g0,%l4	! f0005034 a8100000
	or %g0,%g0,%l5	! f0005038 aa100000
	or %g0,%g0,%l6	! f000503c ac100000
	or %g0,%g0,%l7	! f0005040 ae100000
	or %g0,%g0,%o0	! f0005044 90100000
	or %g0,%g0,%o1	! f0005048 92100000
	or %g0,%g0,%o2	! f000504c 94100000
	or %g0,%g0,%o3	! f0005050 96100000
	or %g0,%g0,%o4	! f0005054 98100000
	or %g0,%g0,%o5	! f0005058 9a100000
	or %g0,%g0,%sp	! f000505c 9c100000
	or %g0,%g0,%o7	! f0005060 9e100000
	save %g0,%g0,%g0	! f0005064 81e00000
Lf0005068:
	rd %psr,%g1	! f0005068 83480000
	srl %g2,%g1,%g1	! f000506c 83308001
	andcc %g1,1,%g0	! f0005070 80886001
	be,a Lf0005028	! f0005074 22bfffed
	or %g0,%g0,%l0	! f0005078 a0100000
	wr %g3,%g0,%psr	! f000507c 8188c000
	wr %g2,%g0,%wim	! f0005080 81908000
	nop	! f0005084 01000000
	nop	! f0005088 01000000
	or %g0,%l5,%g1	! f000508c 82100015
	or %g0,%l6,%g2	! f0005090 84100016
	or %g0,%l7,%g3	! f0005094 86100017
	or %g0,%l2,%sp	! f0005098 9c100012
	or %g0,%g0,%l0	! f000509c a0100000
	or %g0,%g0,%l1	! f00050a0 a2100000
	or %g0,%g0,%l2	! f00050a4 a4100000
	or %g0,%g0,%l3	! f00050a8 a6100000
	or %g0,%g0,%l4	! f00050ac a8100000
	or %g0,%g0,%l5	! f00050b0 aa100000
	or %g0,%g0,%l6	! f00050b4 ac100000
	or %g0,%g0,%l7	! f00050b8 ae100000
	or %g0,%g0,%o0	! f00050bc 90100000
	or %g0,%g0,%o1	! f00050c0 92100000
	or %g0,%g0,%o2	! f00050c4 94100000
	or %g0,%g0,%o3	! f00050c8 96100000
	or %g0,%g0,%o4	! f00050cc 98100000
	or %g0,%g0,%o5	! f00050d0 9a100000
	or %g0,%g0,%o7	! f00050d4 9e100000
	jmpl %sp+%g0,%g0	! f00050d8 81c38000
	rett %sp+4	! f00050dc 81cba004
Lf00050e0:
	nop	! f00050e0 01000000
	jmpl %l2+%g0,%g0	! f00050e4 81c48000
	rett %l2+4	! f00050e8 81cca004
_montrap:
	save %sp,-96,%sp	! f00050ec 9de3bfa0
	call Lf0004e98	! f00050f0 7fffff6a
	nop	! f00050f4 01000000
	jmpl %i0+%g0,%o7	! f00050f8 9fc60000
	nop	! f00050fc 01000000
	jmpl %i7+8,%g0	! f0005100 81c7e008
	restore %g0,%g0,%g0	! f0005104 81e80000
Lf0005108:
	sll %l0,8,%g1	! f0005108 832c2008
	srl %g1,28,%g1	! f000510c 8330601c
	jmpl %l2+%g0,%g0	! f0005110 81c48000
	rett %l2+4	! f0005114 81cca004
Lf0005118:
	sll %g1,20,%l5	! f0005118 ab286014
	sethi %hi(0xf00000),%l4	! f000511c 29003c00
	andn %l0,%l4,%l0	! f0005120 a02c0014
	or %l5,%l0,%l0	! f0005124 a0154010
	wr %l0,%g0,%psr	! f0005128 818c0000
	nop	! f000512c 01000000
	nop	! f0005130 01000000
	nop	! f0005134 01000000
	jmpl %l2+%g0,%g0	! f0005138 81c48000
	rett %l2+4	! f000513c 81cca004
Lf0005140:
	sethi %hi(_active_pcb),%l5	! f0005140 2b3c0428
	or %l5,%lo(_active_pcb),%l5	! f0005144 aa156024
	ld [%l5+%g0],%l5	! f0005148 ea054000
	ld [%l5+660],%l4	! f000514c e8056294
	or %l4,2,%l4	! f0005150 a8152002
	st %l4,[%l5+660]	! f0005154 e8256294
	jmpl %l2+%g0,%g0	! f0005158 81c48000
	rett %l2+4	! f000515c 81cca004
_trap_ff_tcode:
	rd %psr,%l0	! f0005160 a1480000
	sethi %hi(Lf0005180),%l4	! f0005164 293c0014
	jmpl %l4+%lo(Lf0005180),%g0	! f0005168 81c52180
	or %g0,255,%l4	! f000516c a81020ff
_trap_fe_tcode:
	rd %psr,%l0	! f0005170 a1480000
	sethi %hi(Lf00051a4),%l4	! f0005174 293c0014
	jmpl %l4+%lo(Lf00051a4),%g0	! f0005178 81c521a4
	or %g0,254,%l4	! f000517c a81020fe
Lf0005180:
	andcc %l0,64,%g0	! f0005180 808c2040
	be Lf0003170	! f0005184 02bff7fb
	nop	! f0005188 01000000
	wr %l0,%g0,%psr	! f000518c 818c0000
	nop	! f0005190 01000000
	nop	! f0005194 01000000
	nop	! f0005198 01000000
	ba Lf00051c8	! f000519c 1080000b
	nop	! f00051a0 01000000
Lf00051a4:
	andcc %l0,64,%g0	! f00051a4 808c2040
	be Lf0003170	! f00051a8 02bff7f2
	nop	! f00051ac 01000000
	wr %l0,%g0,%psr	! f00051b0 818c0000
	nop	! f00051b4 01000000
	nop	! f00051b8 01000000
	nop	! f00051bc 01000000
	ba Lf00051d8	! f00051c0 10800006
	nop	! f00051c4 01000000
mon_breakpoint_vec:
Lf00051c8:
	rd %psr,%l0	! f00051c8 a1480000
	sethi %hi(Lf0003170),%l3	! f00051cc 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00051d0 81c4e170
	or %g0,255,%l4	! f00051d4 a81020ff
_kadb_tcode:
Lf00051d8:
	rd %psr,%l0	! f00051d8 a1480000
	sethi %hi(Lf0003170),%l3	! f00051dc 273c000c
	jmpl %l3+%lo(Lf0003170),%g0	! f00051e0 81c4e170
	or %g0,254,%l4	! f00051e4 a81020fe
_set_auxioreg:
	rd %psr,%g2	! f00051e8 85480000
	or %g2,3840,%g1	! f00051ec 8210af00
	wr %g1,%g0,%psr	! f00051f0 81884000
	nop	! f00051f4 01000000
	nop	! f00051f8 01000000
	nop	! f00051fc 01000000
	orcc %o1,%g0,%g0	! f0005200 80924000
	sethi %hi(0xfeff0000),%o2	! f0005204 153fbfc0
	ldub [%o2+%g0],%g1	! f0005208 c20a8000
	bne,a Lf0005218	! f000520c 32800003
	or %g1,%o0,%g1	! f0005210 82104008
	andn %g1,%o0,%g1	! f0005214 82284008
Lf0005218:
	or %g1,192,%g1	! f0005218 821060c0
	stb %g1,[%o2+%g0]	! f000521c c22a8000
	wr %g2,%g0,%psr	! f0005220 81888000
	nop	! f0005224 01000000
	nop	! f0005228 01000000
	nop	! f000522c 01000000
	jmpl %o7+8,%g0	! f0005230 81c3e008
	nop	! f0005234 01000000
_get_mmu_entry:
	jmpl %o7+8,%g0	! f0005238 81c3e008
	ld [%o0+%g0],%o0	! f000523c d0020000
_get_iommu_entry:
	jmpl %o7+8,%g0	! f0005240 81c3e008
	ld [%o0+%g0],%o0	! f0005244 d0020000

! data (plan 1085): __data [0xf00fe000, 0xf010a79a) and __bss [0xf012f1f8, 0xf012f1fc) of the original, written from its bytes (D024)
	.data
	.align 3
	.globl _intstack
_intstack:
	.space 32768
	.globl _eintstack
	.globl _kernel_stack
_eintstack:
_kernel_stack:
	.space 16384
	.globl _ekernel_stack
	.globl _kclock14_vec
_ekernel_stack:
_kclock14_vec:
	.space 16
	.globl _mon_clock14_vec
_mon_clock14_vec:
	.space 20
	.globl _active_pcb
_active_pcb:
	.long _kernel_pcb
	.globl _kernel_pcb
_kernel_pcb:
	.space 676
	.globl _bad_fault_at
_bad_fault_at:
	.long 0xdeadbeef
	.globl _afsrbuf
_afsrbuf:
	.space 16
	.globl _overflowcnt
_overflowcnt:
	.space 4
	.globl _underflowcnt
_underflowcnt:
	.space 4
	.globl _int_vector
_int_vector:
	.long Lf0003aa4, Lf0004230, Lf00042ac, Lf0004394
	.long Lf000447c, Lf0004564, Lf000464c, Lf0004734
	.long Lf000481c, Lf0004904, level10, Lf0004a58
	.long Lf0004bac, Lf0004c94, Lf0004de8, Lf0004e64
	.long Lf0003aa4, Lf0003ab8, Lf0003b40, Lf0003bc8
	.long Lf0003c50, Lf0003cd8, Lf0003d60, Lf0003de8
	.long Lf0003e70, Lf0003ef8, Lf0003f80, Lf0004008
	.long Lf0004090, Lf0004118, Lf00041a0, Lf0004228
	.globl _intrnames
_intrnames:
	.asciz "sc0", "sc1", "sc2", "sc3", "xdc0", "xdc1", "xdc2", "xdc3"
	.asciz "xyc0", "xyc1", "xyc2", "xyc3", "isc0", "isc1", "isc2", "isc3"
	.asciz "isc4", "isc5", "isc6", "isc7", "?disk0", "?disk1", "?disk2", "?disk3"
	.asciz "?disk0", "?disk1", "?disk2", "?disk3", "?disk0", "?disk1", "?disk2", "?disk3"
	.asciz "tm0", "tm1", "tm2", "tm3", "xtc0", "xtc1", "xtc2", "xtc3"
	.asciz "?tape0", "?tape1", "?tape2", "?tape3", "?tape0", "?tape1", "?tape2", "?tape3"
	.asciz "ec0", "ec1", "ec2", "ec3", "ie0", "ie1", "ie2", "ie3"
	.asciz "fddi0", "fddi1", "fddi2", "fddi3", "ie4", "?ether1", "?ether2", "?ether3"
	.asciz "vpc0", "vpc1", "vpc2", "vpc3", "vp0", "vp1", "vp2", "vp3"
	.asciz "mti0", "mti1", "mti2", "mti3", "SCP", "SCP", "SCP", "SCP"
	.asciz "zs0", "zs0", "zs0", "zs0", "zs1", "zs1", "zs1", "zs1"
	.asciz "zs0", "zs0", "zs0", "zs0", "zs1", "zs1", "zs1", "zs1"
	.asciz "?serial0", "?serial1", "?serial2", "?serial3", "pc0", "pc1", "pc2", "pc3"
	.asciz "cgtwo0", "?frbuf", "?frbuf", "?frbuf", "gpone0", "?gp", "?gp", "?gp"
	.asciz "sky0", "???", "???", "???", "slchan", "slchan", "slchan", "slchan"
	.asciz "tbi0", "tbi1", "tbi2", "tbi3", "?Sun", "?Sun", "?Sun", "?Sun"
	.asciz "?Sun", "?Sun", "?Sun", "?Sun", "?Sun", "?Sun", "?Sun", "?Sun"
	.asciz "?User", "?User", "?User", "?User", "?User", "?User", "?User", "?User"
	.asciz "?User", "?User", "?User", "?User", "?User", "?User", "?User", "?User"
	.asciz "?User", "?User", "?User", "?User", "?User", "?User", "?User", "?User"
	.asciz "?User", "?User", "?User", "?User", "?User", "?User", "?User", "?User"
	.asciz "?User", "?User", "?User", "?User", "?User", "?User", "?User", "?User"
	.asciz "?User", "?User", "?User", "?User", "?User", "?User", "?User", "?User"
	.asciz "?User", "?User", "?User", "?User", "?User", "?User", "?User", "?User"
	.globl _eintrnames
_eintrnames:
	.asciz "level zero interrupt!"

	.globl _clk_intr
	.zerofill __DATA,__bss,_clk_intr,4,2
