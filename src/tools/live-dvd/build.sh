#!/bin/bash

set -o xtrace
set -o errexit

## we need debian 8.x aka jessie
grep ^8 /etc/debian_version

## allow rebuild
sudo lb clean

## additional stuff
cd config/includes.chroot/usr/local
./download-crosstool.sh
cd -

# add SIL2LinuxMP repo to the live-image
cd config/includes.chroot/usr/local/src
test -d SIL2LinuxMP \
|| git clone ssh://gitolite@projects.osadl.org:2200/SIL2LinuxMP
cd -

cd config/includes.chroot/usr/local/src/SIL2LinuxMP
git remote update
git pull . origin/master
git gc
du --summarize --human-readable .
cd -

## workaround strict ssh client
chmod 0600 config/includes.chroot/etc/skel/.ssh/id_rsa

## use OSADLIP=yes to set the static IP config of the OSADL reference system
test "${OSADLIP}" != yes || cp \
	config/includes.chroot/etc/network/interfaces-osadl \
	config/includes.chroot/etc/network/interfaces

## start working
sudo lb build

test "${OSADLIP}" != yes || rm config/includes.chroot/etc/network/interfaces

sha1sum --binary live-image-amd64.hybrid.iso >live-image-amd64.hybrid.iso.sha1

exit 0
