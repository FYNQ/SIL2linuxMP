#!/bin/bash
unshare --ipc --mount --net --pid --uts --user --fork --map-root-user \
	/usr/bin/env -i /usr/sbin/chroot wheezy /sbin/init
