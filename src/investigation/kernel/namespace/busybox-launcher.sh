#!/bin/bash
##
## container example: run busybox in a separate namespace.
## no host privileges required, busybox init will run as PID 1.
##
## create new namespaces, map host user to guest root
## env --ignore-environment: start with an empty environment
## early chroot, dont mess with the host filesystem
unshare --ipc --mount --net --pid --uts --user --fork --map-root-user \
	/usr/bin/env -i /usr/sbin/chroot rootfs /bin/busybox /sbin/init
