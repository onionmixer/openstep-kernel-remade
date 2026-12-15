CFLAGS=-g

.SUFFIXES: .sa

all:	./conv ./fpsp.h fpsp.o

install: all

clean:
	rm -f *.h *.s *.o conv a.out

./conv:	conv.o
	cc -o conv conv.o

.sa.o:
	rm -f $*.s
	../fpsp/conv < $*.sa > $*.s
	cc -c ${CFLAGS} $*.s
	rm -f $*.s

SA = bindec.sa binstr.sa bugfix.sa decbin.sa do_func.sa gen_except.sa get_op.sa kernel_ex.sa res_func.sa round.sa sacos.sa sasin.sa satan.sa satanh.sa scale.sa scosh.sa setox.sa sgetem.sa sint.sa skeleton.sa slog2.sa slogn.sa smovecr.sa srem_mod.sa ssin.sa ssinh.sa stan.sa stanh.sa sto_res.sa stwotox.sa tbldo.sa util.sa x_bsun.sa x_fline.sa x_operr.sa x_ovfl.sa x_snan.sa x_store.sa x_unfl.sa x_unimp.sa x_unsupp.sa

TRANS = bindec.o binstr.o bugfix.o decbin.o do_func.o gen_except.o get_op.o kernel_ex.o res_func.o round.o sacos.o sasin.o satan.o satanh.o scale.o scosh.o setox.o sgetem.o sint.o skeleton.o slog2.o slogn.o smovecr.o srem_mod.o ssin.o ssinh.o stan.o stanh.o sto_res.o stwotox.o tbldo.o util.o x_bsun.o x_fline.o x_operr.o x_ovfl.o x_snan.o x_store.o x_unfl.o x_unimp.o x_unsupp.o 

fpsp.o: ${TRANS}
	ld -r ${TRANS} -o fpsp.o

./fpsp.h: fpsp.sa ./conv
	rm -f fpsp.h
	../fpsp/conv <fpsp.sa >fpsp.h

depend:
tags:
