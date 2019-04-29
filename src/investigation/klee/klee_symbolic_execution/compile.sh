#!/bin/sh
docker run --rm --ulimit=stack=-1:-1 -v `pwd`:`pwd` -w `pwd` klee/klee:latest clang -g -emit-llvm -I /home/klee/klee_src/include -I ./include $*
