#!/bin/bash
set -e

if test $# -ne 1;
then
    echo "+++ Usage: build_deb.sh <version>"
    exit 1
fi

PACKAGE_NAME=rmtoo-$1
ORIG_PATH=$(pwd)

export EMAIL="andreas.platschek@opentech.at"
export DEBFULLNAME="Andreas Platschek"

mkdir -p /tmp/$PACKAGE_NAME/bin
mkdir /tmp/$PACKAGE_NAME/doc
cd /tmp/$PACKAGE_NAME

git clone https://github.com/andipla/rmtoo.git
cd rmtoo
git checkout -b v23_SIL2_features origin/v23_SIL2_features
cd doc/man
gzip $(ls)
cd -
cd ..

dh_make -y -i --native -c gpl3

#copy prepared config files
cp $ORIG_PATH/debian/control debian/
cp $ORIG_PATH/debian/rmtoo.install debian/

dpkg-buildpackage -uc -us

#clean it all up
cd ..
cp rmtoo_${1}_all.deb $ORIG_PATH
cp rmtoo_${1}.tar.xz $ORIG_PATH

cd $ORIG_PATH
rm -rf /tmp/rmtoo-$1
