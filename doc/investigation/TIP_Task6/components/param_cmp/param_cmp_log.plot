set output "param_distribution.png"
set terminal png
set title "number of parameters in Linux kernel functions"
set xlabel "samples"
set ylabel "number of parameters"
set logscale y
set style data lines
plot [0:25] "kernel", "glibc", "busybox"
