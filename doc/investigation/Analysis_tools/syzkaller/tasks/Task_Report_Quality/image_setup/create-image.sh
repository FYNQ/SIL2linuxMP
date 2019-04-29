#!/bin/bash
# Copyright 2016 syzkaller project authors. All rights reserved.
# Use of this source code is governed by Apache 2 LICENSE that can be found in the LICENSE file.

# create-image.sh creates a minimal Debian-wheezy Linux image suitable for syzkaller.

set -eux

# Create a minimal Debian-wheezy distributive as a directory.
RELEASE=wheezy
DIR=wheezy

if [ "$#" -ne 1 ]
then
	echo "Usage: create-image filesystem"
	exit 1
fi

# Build a disk image
dd if=/dev/zero of=$RELEASE.$1.img bs=1M seek=2047 count=1

echo "Creating $1 image"

if [ "$1" = "btrfs" ]
then
	sudo mkfs.btrfs $RELEASE.btrfs.img
else
	sudo mkfs -t $1 -F $RELEASE.$1.img
fi

sudo mkdir -p /mnt/$DIR
sudo mount -o loop $RELEASE.$1.img /mnt/$DIR
sudo cp -a $DIR/. /mnt/$DIR/.
sudo umount /mnt/$DIR
