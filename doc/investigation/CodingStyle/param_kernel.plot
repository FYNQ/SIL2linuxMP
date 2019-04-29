set output "kernel_param_distribution.png"
set terminal png
set title "number of parameters in /kernel functions"
set xlabel "samples"
set ylabel "number of parameters"
set style data lines
plot [0:25] "param_kernel", "param_fs" 
