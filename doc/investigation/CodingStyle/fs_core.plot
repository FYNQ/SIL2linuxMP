set output "fs_param_distribution.png"
set terminal png
set title "parameters of functions in /fs subset"
set xlabel "samples"
set ylabel "number of parameters"
set style data lines
plot [0:25] "param_fs_core", "param_sysfs", "param_proc", "param_ext3" 
