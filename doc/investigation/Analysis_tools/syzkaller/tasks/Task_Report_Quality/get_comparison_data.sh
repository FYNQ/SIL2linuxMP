#!/bin/sh

set -eux

VERSIONS=("4.1" "4.4" "4.9")
FILESYSTEMS=("btrfs" "ext2" "ext3" "ext4" "jfs" "reiserfs" "xfs")

printf "version,filesystem,patches\n"

for VERSION in "${VERSIONS[@]}"
do
	for FILESYSTEM in "${FILESYSTEMS[@]}"
	do
		printf "v${VERSION},${FILESYSTEM},"
		PATCHES=`git log v${VERSION}..linux-${VERSION}.y --oneline fs/${FILESYSTEM} | wc -l`
		printf "${PATCHES}\n"
	done
done
