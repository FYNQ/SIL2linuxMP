#!/bin/bash

set -o xtrace
set -o errexit

URL="https://www.kernel.org/pub/tools/crosstool/files/bin/x86_64/4.6.3/x86_64-gcc-4.6.3-nolibc_arm-unknown-linux-gnueabi.tar.xz"
FILE="$(basename $URL)"
DIR="gcc-4.6.3-nolibc"

if ! test -d $DIR
then
	wget --no-clobber "$URL"
	tar --extract --xz --file $FILE
	test -d $DIR
	rm $FILE
fi

exit 0
