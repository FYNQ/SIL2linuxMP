import os

DEBUG = False

BASE = os.getcwd()
CHECK = BASE + "/sparse/extract"
PPLUGIN = BASE + "/gcc-python-plugin/python.so"
CPLUGIN = BASE + "/gcc-6.3.0/gcc/structsizes.so"
PPLUGIN_URL = "https://github.com/davidmalcolm/gcc-python-plugin.git"
PPLUGIN_COMMIT = 'ddb7cc9aac00c551b4aaa509dc3c51745663f02e'
SPARSE_URL = 'git://git.kernel.org/pub/scm/devel/sparse/sparse.git'
SPARSE_COMMIT = "14964df5373292af78b29529d4fc7e1a26b67a97"
FPLUGIN_ARG = BASE + "/scripts/print_lines.py"
LOG_BASE = BASE + "/build/"
LINUX_SRC = BASE + "/linux-stable/"
LINUX_URL = "git://git.kernel.org/pub/scm/linux/kernel/git/stable/linux-stable.git"

GCC_VER = "6.3.0"
GCC_URL = "https://ftp.gnu.org/gnu/gcc/"

base_out = "/tmp/pch/"
func_len = LOG_BASE + "cocci/"
gcc_plugin_info = "/tmp/pch/gcc-plugin/"
dissect_info = base_out + "dissect"


