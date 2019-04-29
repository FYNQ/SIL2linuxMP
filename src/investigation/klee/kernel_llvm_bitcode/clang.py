#!/usr/bin/env python
import sys

new_args = []
for arg in sys.argv:
    if "clang.py" in arg:
        continue
    if '-falign-jumps=' in arg:
        continue
    if '-falign-loops=' in arg:
        continue
    if '-emit-llvm' in arg:
        continue
    new_args.append(arg)

if '-c' in new_args:
    new_args.append('-emit-llvm')

print " ".join(new_args)
