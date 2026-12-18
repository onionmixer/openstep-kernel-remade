/*
 * machdep/sparc/ipltospl.c -- the processor status
 * register level field of an interrupt priority.
 *
 * Authored for this project (D024, D237; plans 1022 and 1023; D360,
 * D361): written from the original OPENSTEP 4.2 SPARC kernel bytes,
 * text [0xf009a0b0, 0xf009a0c4); no data.
 * Structure, field, macro, static and variable names and the file name
 * are provisional.  The division of [0xf009a0b0, 0xf009b9d8) into
 * ipltospl.c, mb_machdep.c, module.c, swift.c and vik.c is the user
 * choice (D361); ipltospl.c joined with mb_machdep.c, or module.c joined
 * with swift.c, gives the same bytes.
 */

int
ipltospl(ipl)
	int ipl;
{
	return ((ipl & 15) << 8);
}
