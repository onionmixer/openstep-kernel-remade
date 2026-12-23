#!/bin/sh
# l4run.sh -- L4 regression test, guest side (plan 1129).  Installed as
# /private/l4/run.sh on a copy of the test disk and called at the end of
# /etc/rc.local.  conf (written by l4_qemu.py for every run) sets RUNID,
# HOST, PORT and KERNEL (the kernel file the boot command named).
cd /private/l4 || exit 1
. ./conf
PATH=/bin:/usr/bin:/usr/ucb:/usr/etc:/etc; export PATH
T=/private/l4/l4test
S=ppp
R=/usr/lib/kern_loader/ppp/ppp_reloc

pass() { echo "PASS $1"; }
fail() { echo "FAIL $1 $2"; }

# state: the STATUS word kl_util gives for the server, or "none"
state() {
	kl_util -s $S > kl.tmp 2>&1
	sed 's/^/# /' kl.tmp
	STATE=`awk '/^STATUS:/ { print $2 }' kl.tmp`
	if [ "$STATE" = "" ]; then STATE=none; fi
	echo "# state $STATE"
}

tests() {
	echo "RUN $RUNID"
	hostinfo | sed 's/^/# /'

	# /mach is a link to $BOOTFILE, which the kernel resolves to the
	# file it was booted from
	A=`ls -iL /mach | awk '{ print $1 }'`
	B=`ls -i $KERNEL | awk '{ print $1 }'`
	echo "# booted inode $A, $KERNEL inode $B"
	if [ "$A" != "" -a "$A" = "$B" ]; then pass K.file; else fail K.file; fi
	if cmp /mach $KERNEL; then pass K.same; else fail K.same; fi

	ifconfig -a | sed 's/^/# /'
	$T -r $RUNID -h $HOST $PORT

	echo "NEG"
	$T -neg -r $RUNID

	echo "DRV"
	i=0
	while [ $i -lt 30 ]; do
		if kl_util -s > kl.tmp 2>&1; then break; fi
		i=`expr $i + 1`
		sleep 2
	done
	sed 's/^/# /' kl.tmp
	state
	if [ $STATE = none ]; then pass D.absent; else fail D.absent $STATE; fi
	if ifconfig ppp0 > if.tmp 2>&1; then fail D.noif; else pass D.noif; fi
	sed 's/^/# /' if.tmp
	kl_util -a $R 2>&1 | sed 's/^/# /'
	state
	# this server is loaded as soon as it is added
	if [ $STATE = Loaded ]; then pass D.load; else fail D.load $STATE; fi
	if ifconfig ppp0 > if.tmp 2>&1; then pass D.if; else fail D.if; fi
	sed 's/^/# /' if.tmp
	kl_util -u $S 2>&1 | sed 's/^/# /'
	state
	if [ $STATE = Allocated ]; then pass D.unload; else fail D.unload $STATE; fi
	kl_util -d $S 2>&1 | sed 's/^/# /'
	state
	if [ $STATE = Deallocated -o $STATE = none ]; then pass D.delete; else fail D.delete $STATE; fi
	echo "COMPLETE $RUNID"
}

(echo "L4 start $RUNID") > /dev/console
tests > out.txt 2>&1
rm -f kl.tmp if.tmp
$T -seal /private/l4/out.txt -r $RUNID -h $HOST $PORT > seal.txt 2>&1
(cat seal.txt; echo "L4 end $RUNID") > /dev/console
sync
sleep 3
sync
