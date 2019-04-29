#!/usr/bin/env python
import sys

new_args = []
for arg in sys.argv:
    if "llvm-link.py" in arg:
        continue
    if '-m' in arg:
        continue
    if '-r' in arg:
        continue
    if '-T' in arg:
        continue
    if 'elf_i386' in arg:
        continue
    new_args.append(arg)

print " ".join(new_args)
