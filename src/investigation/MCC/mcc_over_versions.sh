#!/bin/bash

#VERSIONS="v4.0 v4.1 v4.2 v4.3 v4.4 v4.5"
VERSIONS=$(git tag | grep -v "\-rc" | grep -v "v2." | grep -v "v3.")
KERNELDIR=$(pwd)
MINIMIZE_PATH=/home/andi/working_git/SIL2LinuxMP/src/tools/minimization

for VERSION in $VERSIONS; do
    VERSIONDIR="/tmp/minimize_$VERSION"
    mkdir $VERSIONDIR
    git checkout -b $VERSION $VERSION
    make distclean
    make allnoconfig
    make C=2 CHECK=$MINIMIZE_PATH/minimize.py CF="-mindir $VERSIONDIR"
    cd $VERSIONDIR
    find . | grep "\.c$" | xargs pmccabe > pmccabe_$VERSION
    cp pmccabe_$VERSION $KERNELDIR
    cd -
    rm -rf $VERSIONDIR
done
