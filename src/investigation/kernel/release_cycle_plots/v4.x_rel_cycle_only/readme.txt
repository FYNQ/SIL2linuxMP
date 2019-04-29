
Usage
=====

1. Place this file in the top directory containing the linux.git tree:

		$ ls -CF
		gen_krelease_gnuplot.py*  linux-stable/

	where: "linux-stable/" is the linux.git tree. The script expects this relative pathname.

2. Execute:

		$ ./gen_krelease_gnuplot.py 

3. The GNU Plot will be generated in a PNG file in the PWD:

		$ ls -CF
		gen_krelease_gnuplot.py*  gplot_output.png  linux-stable/

