#!/bin/bash

git submodule init
git submodule update

CUR_PATH=$(pwd)
SIL2CONFIG=$CUR_PATH/sil2.config
HT_TEXGENERATOR="$CUR_PATH/../../../../src/tools/HAZOPtool/tools/buildtex.py"
#HT_TEXGENERATOR="/home/andi/working_git/HAZOPtool/tools/buildtex.py"

#git submodule foreach 'git checkout master' # make sure were on master!
#git submodule foreach 'git pull'

for F in $(find . -mindepth 1 -maxdepth 1 -type d); do
	echo "Building $F"
	python3 $HT_TEXGENERATOR -p $F -c $SIL2CONFIG
done
