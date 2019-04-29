#!/bin/bash

HR_PATH="../HAZOP_Repos/"

pushd $HR_PATH
bash build_all.sh
popd

make
