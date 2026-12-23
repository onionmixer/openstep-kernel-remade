//
//	tbldo.sa 3.1 12/10/90
//
// Modified:
//	8/16/90	chinds	The table was constructed to use only one level
//			of indirection in do_func for monoadic
//			functions.  Dyadic functions require two
//			levels, and the tables are still contained
//			in do_func.  The table is arranged for 
//			index with a 10-bit index, with the first
//			7 bits the opcode, and the remaining 3
//			the stag.  For dyadic functions, all
//			valid addresses are to the generic entry
//			point. 
//

//		Copyright (C) Motorola, Inc. 1990
//			All Rights Reserved
//
//	THIS IS UNPUBLISHED PROPRIETARY SOURCE CODE OF MOTOROLA 
//	The copyright notice above does not evidence any  
//	actual or intended publication of such source code.


	.text

	
	
	
	

	
	
	
	
	
	
	
	
	
	
	
	
	

//	instruction		;opcode-stag Notes
	.globl	tblpre
tblpre:
	.int	smovcr		//0x00-0 fmovecr all
	.int	smovcr		//0x00-1 fmovecr all
	.int	smovcr		//0x00-2 fmovecr all
	.int	smovcr		//0x00-3 fmovecr all
	.int	smovcr		//0x00-4 fmovecr all
	.int	smovcr		//0x00-5 fmovecr all
	.int	smovcr		//0x00-6 fmovecr all
	.int	smovcr		//0x00-7 fmovecr all

	.int	sint		//0x01-0 fint norm
	.int	szero		//0x01-1 fint zero 
	.int	sinf		//0x01-2 fint inf
	.int	src_nan		//0x01-3 fint nan
	.int	sintd		//0x01-4 fint denorm inx
	.int	serror		//0x01-5 fint error
	.int	serror		//0x01-6 fint error
	.int	serror		//0x01-7 fint error

	.int	ssinh		//0x02-0 fsinh norm
	.int	szero		//0x02-1 fsinh zero
	.int	sinf		//0x02-2 fsinh inf
	.int	src_nan		//0x02-3 fsinh nan
	.int	ssinhd		//0x02-4 fsinh denorm
	.int	serror		//0x02-5 fsinh error
	.int	serror		//0x02-6 fsinh error
	.int	serror		//0x02-7 fsinh error

	.int	sintrz		//0x03-0 fintrz norm
	.int	szero		//0x03-1 fintrz zero
	.int	sinf		//0x03-2 fintrz inf
	.int	src_nan		//0x03-3 fintrz nan
	.int	snzrinx		//0x03-4 fintrz denorm inx
	.int	serror		//0x03-5 fintrz error
	.int	serror		//0x03-6 fintrz error
	.int	serror		//0x03-7 fintrz error

	.int	serror		//0x04-0 error - illegal extension
	.int	serror		//0x04-1 error - illegal extension
	.int	serror		//0x04-2 error - illegal extension
	.int	serror		//0x04-3 error - illegal extension
	.int	serror		//0x04-4 error - illegal extension
	.int	serror		//0x04-5 error - illegal extension
	.int	serror		//0x04-6 error - illegal extension
	.int	serror		//0x04-7 error - illegal extension

	.int	serror		//0x05-0 error - illegal extension
	.int	serror		//0x05-1 error - illegal extension
	.int	serror		//0x05-2 error - illegal extension
	.int	serror		//0x05-3 error - illegal extension
	.int	serror		//0x05-4 error - illegal extension
	.int	serror		//0x05-5 error - illegal extension
	.int	serror		//0x05-6 error - illegal extension
	.int	serror		//0x05-7 error - illegal extension

	.int	sslognp1	//0x06-0 flognp1 norm
	.int	szero		//0x06-1 flognp1 zero
	.int	sopr_inf	//0x06-2 flognp1 inf
	.int	src_nan		//0x06-3 flognp1 nan
	.int	slognp1d	//0x06-4 flognp1 denorm
	.int	serror		//0x06-5 flognp1 error
	.int	serror		//0x06-6 flognp1 error
	.int	serror		//0x06-7 flognp1 error

	.int	serror		//0x07-0 error - illegal extension
	.int	serror		//0x07-1 error - illegal extension
	.int	serror		//0x07-2 error - illegal extension
	.int	serror		//0x07-3 error - illegal extension
	.int	serror		//0x07-4 error - illegal extension
	.int	serror		//0x07-5 error - illegal extension
	.int	serror		//0x07-6 error - illegal extension
	.int	serror		//0x07-7 error - illegal extension

	.int	setoxm1		//0x08-0 fetoxm1 norm
	.int	szero		//0x08-1 fetoxm1 zero
	.int	setoxm1i	//0x08-2 fetoxm1 inf
	.int	src_nan		//0x08-3 fetoxm1 nan
	.int	setoxm1d	//0x08-4 fetoxm1 denorm
	.int	serror		//0x08-5 fetoxm1 error
	.int	serror		//0x08-6 fetoxm1 error
	.int	serror		//0x08-7 fetoxm1 error

	.int	stanh		//0x09-0 ftanh norm
	.int	szero		//0x09-1 ftanh zero
	.int	sone		//0x09-2 ftanh inf
	.int	src_nan		//0x09-3 ftanh nan
	.int	stanhd		//0x09-4 ftanh denorm
	.int	serror		//0x09-5 ftanh error
	.int	serror		//0x09-6 ftanh error
	.int	serror		//0x09-7 ftanh error

	.int	satan		//0x0a-0 fatan norm
	.int	szero		//0x0a-1 fatan zero
	.int	spi_2		//0x0a-2 fatan inf
	.int	src_nan		//0x0a-3 fatan nan
	.int	satand		//0x0a-4 fatan denorm
	.int	serror		//0x0a-5 fatan error
	.int	serror		//0x0a-6 fatan error
	.int	serror		//0x0a-7 fatan error

	.int	serror		//0x0b-0 error - illegal extension
	.int	serror		//0x0b-1 error - illegal extension
	.int	serror		//0x0b-2 error - illegal extension
	.int	serror		//0x0b-3 error - illegal extension
	.int	serror		//0x0b-4 error - illegal extension
	.int	serror		//0x0b-5 error - illegal extension
	.int	serror		//0x0b-6 error - illegal extension
	.int	serror		//0x0b-7 error - illegal extension

	.int	sasin		//0x0c-0 fasin norm
	.int	szero		//0x0c-1 fasin zero
	.int	t_operr		//0x0c-2 fasin inf
	.int	src_nan		//0x0c-3 fasin nan
	.int	sasind		//0x0c-4 fasin denorm
	.int	serror		//0x0c-5 fasin error
	.int	serror		//0x0c-6 fasin error
	.int	serror		//0x0c-7 fasin error

	.int	satanh		//0x0d-0 fatanh norm
	.int	szero		//0x0d-1 fatanh zero
	.int	t_operr		//0x0d-2 fatanh inf
	.int	src_nan		//0x0d-3 fatanh nan
	.int	satanhd		//0x0d-4 fatanh denorm
	.int	serror		//0x0d-5 fatanh error
	.int	serror		//0x0d-6 fatanh error
	.int	serror		//0x0d-7 fatanh error

	.int	ssin		//0x0e-0 fsin norm
	.int	szero		//0x0e-1 fsin zero
	.int	t_operr		//0x0e-2 fsin inf
	.int	src_nan		//0x0e-3 fsin nan
	.int	ssind		//0x0e-4 fsin denorm
	.int	serror		//0x0e-5 fsin error
	.int	serror		//0x0e-6 fsin error
	.int	serror		//0x0e-7 fsin error

	.int	stan		//0x0f-0 ftan norm
	.int	szero		//0x0f-1 ftan zero
	.int	t_operr		//0x0f-2 ftan inf
	.int	src_nan		//0x0f-3 ftan nan
	.int	stand		//0x0f-4 ftan denorm
	.int	serror		//0x0f-5 ftan error
	.int	serror		//0x0f-6 ftan error
	.int	serror		//0x0f-7 ftan error

	.int	setox		//0x10-0 fetox norm
	.int	ld_pone		//0x10-1 fetox zero
	.int	szr_inf		//0x10-2 fetox inf
	.int	src_nan		//0x10-3 fetox nan
	.int	setoxd		//0x10-4 fetox denorm
	.int	serror		//0x10-5 fetox error
	.int	serror		//0x10-6 fetox error
	.int	serror		//0x10-7 fetox error

	.int	stwotox		//0x11-0 ftwotox norm
	.int	ld_pone		//0x11-1 ftwotox zero
	.int	szr_inf		//0x11-2 ftwotox inf
	.int	src_nan		//0x11-3 ftwotox nan
	.int	stwotoxd	//0x11-4 ftwotox denorm
	.int	serror		//0x11-5 ftwotox error
	.int	serror		//0x11-6 ftwotox error
	.int	serror		//0x11-7 ftwotox error

	.int	stentox		//0x12-0 ftentox norm
	.int	ld_pone		//0x12-1 ftentox zero
	.int	szr_inf		//0x12-2 ftentox inf
	.int	src_nan		//0x12-3 ftentox nan
	.int	stentoxd	//0x12-4 ftentox denorm
	.int	serror		//0x12-5 ftentox error
	.int	serror		//0x12-6 ftentox error
	.int	serror		//0x12-7 ftentox error

	.int	serror		//0x13-0 error - illegal extension
	.int	serror		//0x13-1 error - illegal extension
	.int	serror		//0x13-2 error - illegal extension
	.int	serror		//0x13-3 error - illegal extension
	.int	serror		//0x13-4 error - illegal extension
	.int	serror		//0x13-5 error - illegal extension
	.int	serror		//0x13-6 error - illegal extension
	.int	serror		//0x13-7 error - illegal extension

	.int	sslogn		//0x14-0 flogn norm
	.int	t_dz2		//0x14-1 flogn zero
	.int	sopr_inf	//0x14-2 flogn inf
	.int	src_nan		//0x14-3 flogn nan
	.int	sslognd		//0x14-4 flogn denorm
	.int	serror		//0x14-5 flogn error
	.int	serror		//0x14-6 flogn error
	.int	serror		//0x14-7 flogn error

	.int	sslog10		//0x15-0 flog10 norm
	.int	t_dz2		//0x15-1 flog10 zero
	.int	sopr_inf	//0x15-2 flog10 inf
	.int	src_nan		//0x15-3 flog10 nan
	.int	sslog10d	//0x15-4 flog10 denorm
	.int	serror		//0x15-5 flog10 error
	.int	serror		//0x15-6 flog10 error
	.int	serror		//0x15-7 flog10 error

	.int	sslog2		//0x16-0 flog2 norm
	.int	t_dz2		//0x16-1 flog2 zero
	.int	sopr_inf	//0x16-2 flog2 inf
	.int	src_nan		//0x16-3 flog2 nan
	.int	sslog2d		//0x16-4 flog2 denorm
	.int	serror		//0x16-5 flog2 error
	.int	serror		//0x16-6 flog2 error
	.int	serror		//0x16-7 flog2 error

	.int	serror		//0x17-0 error - illegal extension
	.int	serror		//0x17-1 error - illegal extension
	.int	serror		//0x17-2 error - illegal extension
	.int	serror		//0x17-3 error - illegal extension
	.int	serror		//0x17-4 error - illegal extension
	.int	serror		//0x17-5 error - illegal extension
	.int	serror		//0x17-6 error - illegal extension
	.int	serror		//0x17-7 error - illegal extension

	.int	serror		//0x18-0 error - illegal extension
	.int	serror		//0x18-1 error - illegal extension
	.int	serror		//0x18-2 error - illegal extension
	.int	serror		//0x18-3 error - illegal extension
	.int	serror		//0x18-4 error - illegal extension
	.int	serror		//0x18-5 error - illegal extension
	.int	serror		//0x18-6 error - illegal extension
	.int	serror		//0x18-7 error - illegal extension

	.int	scosh		//0x19-0 fcosh norm
	.int	ld_pone		//0x19-1 fcosh zero
	.int	ld_pinf		//0x19-2 fcosh inf
	.int	src_nan		//0x19-3 fcosh nan
	.int	scoshd		//0x19-4 fcosh denorm
	.int	serror		//0x19-5 fcosh error
	.int	serror		//0x19-6 fcosh error
	.int	serror		//0x19-7 fcosh error

	.int	serror		//0x1a-0 error - illegal extension
	.int	serror		//0x1a-1 error - illegal extension
	.int	serror		//0x1a-2 error - illegal extension
	.int	serror		//0x1a-3 error - illegal extension
	.int	serror		//0x1a-4 error - illegal extension
	.int	serror		//0x1a-5 error - illegal extension
	.int	serror		//0x1a-6 error - illegal extension
	.int	serror		//0x1a-7 error - illegal extension

	.int	serror		//0x1b-0 error - illegal extension
	.int	serror		//0x1b-1 error - illegal extension
	.int	serror		//0x1b-2 error - illegal extension
	.int	serror		//0x1b-3 error - illegal extension
	.int	serror		//0x1b-4 error - illegal extension
	.int	serror		//0x1b-5 error - illegal extension
	.int	serror		//0x1b-6 error - illegal extension
	.int	serror		//0x1b-7 error - illegal extension

	.int	sacos		//0x1c-0 facos norm
	.int	ld_ppi2		//0x1c-1 facos zero
	.int	t_operr		//0x1c-2 facos inf
	.int	src_nan		//0x1c-3 facos nan
	.int	sacosd		//0x1c-4 facos denorm
	.int	serror		//0x1c-5 facos error
	.int	serror		//0x1c-6 facos error
	.int	serror		//0x1c-7 facos error

	.int	scos		//0x1d-0 fcos norm
	.int	ld_pone		//0x1d-1 fcos zero
	.int	t_operr		//0x1d-2 fcos inf
	.int	src_nan		//0x1d-3 fcos nan
	.int	scosd		//0x1d-4 fcos denorm
	.int	serror		//0x1d-5 fcos error
	.int	serror		//0x1d-6 fcos error
	.int	serror		//0x1d-7 fcos error

	.int	sgetexp		//0x1e-0 fgetexp norm
	.int	szero		//0x1e-1 fgetexp zero
	.int	t_operr		//0x1e-2 fgetexp inf
	.int	src_nan		//0x1e-3 fgetexp nan
	.int	sgetexpd	//0x1e-4 fgetexp denorm
	.int	serror		//0x1e-5 fgetexp error
	.int	serror		//0x1e-6 fgetexp error
	.int	serror		//0x1e-7 fgetexp error

	.int	sgetman		//0x1f-0 fgetman norm
	.int	szero		//0x1f-1 fgetman zero
	.int	t_operr		//0x1f-2 fgetman inf
	.int	src_nan		//0x1f-3 fgetman nan
	.int	sgetmand	//0x1f-4 fgetman denorm
	.int	serror		//0x1f-5 fgetman error
	.int	serror		//0x1f-6 fgetman error
	.int	serror		//0x1f-7 fgetman error

	.int	serror		//0x20-0 error - illegal extension
	.int	serror		//0x20-1 error - illegal extension
	.int	serror		//0x20-2 error - illegal extension
	.int	serror		//0x20-3 error - illegal extension
	.int	serror		//0x20-4 error - illegal extension
	.int	serror		//0x20-5 error - illegal extension
	.int	serror		//0x20-6 error - illegal extension
	.int	serror		//0x20-7 error - illegal extension

	.int	pmod		//0x21-0 fmod all
	.int	pmod		//0x21-1 fmod all
	.int	pmod		//0x21-2 fmod all
	.int	pmod		//0x21-3 fmod all
	.int	pmod		//0x21-4 fmod all
	.int	serror		//0x21-5 fmod error
	.int	serror		//0x21-6 fmod error
	.int	serror		//0x21-7 fmod error

	.int	serror		//0x22-0 error - illegal extension
	.int	serror		//0x22-1 error - illegal extension
	.int	serror		//0x22-2 error - illegal extension
	.int	serror		//0x22-3 error - illegal extension
	.int	serror		//0x22-4 error - illegal extension
	.int	serror		//0x22-5 error - illegal extension
	.int	serror		//0x22-6 error - illegal extension
	.int	serror		//0x22-7 error - illegal extension

	.int	serror		//0x23-0 error - illegal extension
	.int	serror		//0x23-1 error - illegal extension
	.int	serror		//0x23-2 error - illegal extension
	.int	serror		//0x23-3 error - illegal extension
	.int	serror		//0x23-4 error - illegal extension
	.int	serror		//0x23-5 error - illegal extension
	.int	serror		//0x23-6 error - illegal extension
	.int	serror		//0x23-7 error - illegal extension

	.int	serror		//0x24-0 error - illegal extension
	.int	serror		//0x24-1 error - illegal extension
	.int	serror		//0x24-2 error - illegal extension
	.int	serror		//0x24-3 error - illegal extension
	.int	serror		//0x24-4 error - illegal extension
	.int	serror		//0x24-5 error - illegal extension
	.int	serror		//0x24-6 error - illegal extension
	.int	serror		//0x24-7 error - illegal extension

	.int	prem		//0x25-0 frem all
	.int	prem		//0x25-1 frem all
	.int	prem		//0x25-2 frem all
	.int	prem		//0x25-3 frem all
	.int	prem		//0x25-4 frem all
	.int	serror		//0x25-5 frem error
	.int	serror		//0x25-6 frem error
	.int	serror		//0x25-7 frem error

	.int	pscale		//0x26-0 fscale all
	.int	pscale		//0x26-1 fscale all
	.int	pscale		//0x26-2 fscale all
	.int	pscale		//0x26-3 fscale all
	.int	pscale		//0x26-4 fscale all
	.int	serror		//0x26-5 fscale error
	.int	serror		//0x26-6 fscale error
	.int	serror		//0x26-7 fscale error

	.int	serror		//0x27-0 error - illegal extension
	.int	serror		//0x27-1 error - illegal extension
	.int	serror		//0x27-2 error - illegal extension
	.int	serror		//0x27-3 error - illegal extension
	.int	serror		//0x27-4 error - illegal extension
	.int	serror		//0x27-5 error - illegal extension
	.int	serror		//0x27-6 error - illegal extension
	.int	serror		//0x27-7 error - illegal extension

	.int	serror		//0x28-0 error - illegal extension
	.int	serror		//0x28-1 error - illegal extension
	.int	serror		//0x28-2 error - illegal extension
	.int	serror		//0x28-3 error - illegal extension
	.int	serror		//0x28-4 error - illegal extension
	.int	serror		//0x28-5 error - illegal extension
	.int	serror		//0x28-6 error - illegal extension
	.int	serror		//0x28-7 error - illegal extension

	.int	serror		//0x29-0 error - illegal extension
	.int	serror		//0x29-1 error - illegal extension
	.int	serror		//0x29-2 error - illegal extension
	.int	serror		//0x29-3 error - illegal extension
	.int	serror		//0x29-4 error - illegal extension
	.int	serror		//0x29-5 error - illegal extension
	.int	serror		//0x29-6 error - illegal extension
	.int	serror		//0x29-7 error - illegal extension

	.int	serror		//0x2a-0 error - illegal extension
	.int	serror		//0x2a-1 error - illegal extension
	.int	serror		//0x2a-2 error - illegal extension
	.int	serror		//0x2a-3 error - illegal extension
	.int	serror		//0x2a-4 error - illegal extension
	.int	serror		//0x2a-5 error - illegal extension
	.int	serror		//0x2a-6 error - illegal extension
	.int	serror		//0x2a-7 error - illegal extension

	.int	serror		//0x2b-0 error - illegal extension
	.int	serror		//0x2b-1 error - illegal extension
	.int	serror		//0x2b-2 error - illegal extension
	.int	serror		//0x2b-3 error - illegal extension
	.int	serror		//0x2b-4 error - illegal extension
	.int	serror		//0x2b-5 error - illegal extension
	.int	serror		//0x2b-6 error - illegal extension
	.int	serror		//0x2b-7 error - illegal extension

	.int	serror		//0x2c-0 error - illegal extension
	.int	serror		//0x2c-1 error - illegal extension
	.int	serror		//0x2c-2 error - illegal extension
	.int	serror		//0x2c-3 error - illegal extension
	.int	serror		//0x2c-4 error - illegal extension
	.int	serror		//0x2c-5 error - illegal extension
	.int	serror		//0x2c-6 error - illegal extension
	.int	serror		//0x2c-7 error - illegal extension

	.int	serror		//0x2d-0 error - illegal extension
	.int	serror		//0x2d-1 error - illegal extension
	.int	serror		//0x2d-2 error - illegal extension
	.int	serror		//0x2d-3 error - illegal extension
	.int	serror		//0x2d-4 error - illegal extension
	.int	serror		//0x2d-5 error - illegal extension
	.int	serror		//0x2d-6 error - illegal extension
	.int	serror		//0x2d-7 error - illegal extension

	.int	serror		//0x2e-0 error - illegal extension
	.int	serror		//0x2e-1 error - illegal extension
	.int	serror		//0x2e-2 error - illegal extension
	.int	serror		//0x2e-3 error - illegal extension
	.int	serror		//0x2e-4 error - illegal extension
	.int	serror		//0x2e-5 error - illegal extension
	.int	serror		//0x2e-6 error - illegal extension
	.int	serror		//0x2e-7 error - illegal extension

	.int	serror		//0x2f-0 error - illegal extension
	.int	serror		//0x2f-1 error - illegal extension
	.int	serror		//0x2f-2 error - illegal extension
	.int	serror		//0x2f-3 error - illegal extension
	.int	serror		//0x2f-4 error - illegal extension
	.int	serror		//0x2f-5 error - illegal extension
	.int	serror		//0x2f-6 error - illegal extension
	.int	serror		//0x2f-7 error - illegal extension

	.int	ssincos		//0x30-0 fsincos norm
	.int	ssincosz	//0x30-1 fsincos zero
	.int	ssincosi	//0x30-2 fsincos inf
	.int	ssincosnan	//0x30-3 fsincos nan
	.int	ssincosd	//0x30-4 fsincos denorm
	.int	serror		//0x30-5 fsincos error
	.int	serror		//0x30-6 fsincos error
	.int	serror		//0x30-7 fsincos error

	.int	ssincos		//0x31-0 fsincos norm
	.int	ssincosz	//0x31-1 fsincos zero
	.int	ssincosi	//0x31-2 fsincos inf
	.int	ssincosnan	//0x31-3 fsincos nan
	.int	ssincosd	//0x31-4 fsincos denorm
	.int	serror		//0x31-5 fsincos error
	.int	serror		//0x31-6 fsincos error
	.int	serror		//0x31-7 fsincos error

	.int	ssincos		//0x32-0 fsincos norm
	.int	ssincosz	//0x32-1 fsincos zero
	.int	ssincosi	//0x32-2 fsincos inf
	.int	ssincosnan	//0x32-3 fsincos nan
	.int	ssincosd	//0x32-4 fsincos denorm
	.int	serror		//0x32-5 fsincos error
	.int	serror		//0x32-6 fsincos error
	.int	serror		//0x32-7 fsincos error

	.int	ssincos		//0x33-0 fsincos norm
	.int	ssincosz	//0x33-1 fsincos zero
	.int	ssincosi	//0x33-2 fsincos inf
	.int	ssincosnan	//0x33-3 fsincos nan
	.int	ssincosd	//0x33-4 fsincos denorm
	.int	serror		//0x33-5 fsincos error
	.int	serror		//0x33-6 fsincos error
	.int	serror		//0x33-7 fsincos error

	.int	ssincos		//0x34-0 fsincos norm
	.int	ssincosz	//0x34-1 fsincos zero
	.int	ssincosi	//0x34-2 fsincos inf
	.int	ssincosnan	//0x34-3 fsincos nan
	.int	ssincosd	//0x34-4 fsincos denorm
	.int	serror		//0x34-5 fsincos error
	.int	serror		//0x34-6 fsincos error
	.int	serror		//0x34-7 fsincos error

	.int	ssincos		//0x35-0 fsincos norm
	.int	ssincosz	//0x35-1 fsincos zero
	.int	ssincosi	//0x35-2 fsincos inf
	.int	ssincosnan	//0x35-3 fsincos nan
	.int	ssincosd	//0x35-4 fsincos denorm
	.int	serror		//0x35-5 fsincos error
	.int	serror		//0x35-6 fsincos error
	.int	serror		//0x35-7 fsincos error

	.int	ssincos		//0x36-0 fsincos norm
	.int	ssincosz	//0x36-1 fsincos zero
	.int	ssincosi	//0x36-2 fsincos inf
	.int	ssincosnan	//0x36-3 fsincos nan
	.int	ssincosd	//0x36-4 fsincos denorm
	.int	serror		//0x36-5 fsincos error
	.int	serror		//0x36-6 fsincos error
	.int	serror		//0x36-7 fsincos error

	.int	ssincos		//0x37-0 fsincos norm
	.int	ssincosz	//0x37-1 fsincos zero
	.int	ssincosi	//0x37-2 fsincos inf
	.int	ssincosnan	//0x37-3 fsincos nan
	.int	ssincosd	//0x37-4 fsincos denorm
	.int	serror		//0x37-5 fsincos error
	.int	serror		//0x37-6 fsincos error
	.int	serror		//0x37-7 fsincos error

	
