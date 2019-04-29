set output "param_distribution_log.png"
set terminal png
set title "number of parameters in Linux kernel functions"
set xlabel "samples"
set ylabel "number of parameters"
set style data lines
set logscale y
plot [0:25] "param_all" 
