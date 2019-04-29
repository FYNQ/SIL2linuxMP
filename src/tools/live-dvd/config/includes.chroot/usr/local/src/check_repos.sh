#!/bin/bash

set -o xtrace
set -o errexit

test -d linux-stable.git \
|| git clone --mirror git://git.kernel.org/pub/scm/linux/kernel/git/stable/linux-stable.git

test -d coccinelle \
|| git clone https://github.com/coccinelle/coccinelle

test -d sparse \
|| git clone git://git.kernel.org/pub/scm/devel/sparse/sparse.git

test -d SIL2LinuxMP \
|| git clone ssh://gitolite@projects.osadl.org:2200/SIL2LinuxMP

test -d rmtoo \
|| git clone https://github.com/florath/rmtoo

## fetch and garbage collection
for i in linux-stable.git coccinelle rmtoo sparse SIL2LinuxMP
do
	cd $i
	git remote update
	test "$i" "!=" "${i%.git}" || git pull . origin/master
	git gc
	du --summarize --human-readable .
	cd ..
done

exit 0
