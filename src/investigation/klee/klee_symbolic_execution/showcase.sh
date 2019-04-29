#!/bin/sh
docker run --rm --ulimit=stack=-1:-1 -v `pwd`:`pwd` -w `pwd` klee/klee:latest ktest-tool "$1"
