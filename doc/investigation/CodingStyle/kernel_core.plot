set output "kernel_param_distribution.png"
set terminal png
set title "parameters of functions in /kernel, /fs, /mm, /ipc and /block"
set xlabel "samples"
set ylabel "number of parameters"
set style data lines
plot [0:25] "param_kernel", "param_fs", "param_mm", "param_ipc", "param_block" 
