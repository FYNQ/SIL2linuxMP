#!/bin/sh
A=`python ~/bin/llvm-link.py $*`
llvm-link $A
