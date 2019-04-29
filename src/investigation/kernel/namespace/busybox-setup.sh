#!/bin/bash
##
## container example: run busybox in a separate namespace.
## no host privileges required, busybox init will run as PID 1.
##
## this script will setup our guest container root filesystem

## helper function to create basic device files
mkdev() {
	mknod null c 1 3
	mknod zero c 1 5
	mknod full c 1 7
	mknod random c 1 8
	mknod urandom c 1 9
	## mknod tty0 c 4 0
	## mknod tty1 c 4 1
	## mknod tty c 5 0
	## mknod console c 5 1
	## mknod ptmx c 5 2
	ln --symbolic /proc/self/fd
	ln --symbolic /proc/self/fd/0 stdin
	ln --symbolic /proc/self/fd/1 stdout
	ln --symbolic /proc/self/fd/2 stderr
}

## enable some debugging, on error exit immediately
set -o xtrace
set -o errexit
set -o pipefail

## grab the latest busybox, host machine must be x86 64bit
wget --no-clobber http://www.busybox.net/downloads/binaries/1.21.1/busybox-x86_64
chmod 0755 busybox-x86_64

## basic directory structure for busybox --install
mkdir rootfs/{,bin,dev,etc/{,init.d},proc,sbin,sys,tmp,usr/{,bin,sbin}}
cp --archive busybox-x86_64 rootfs/bin/busybox

## create basic device files, needs root privileges
## (cd rootfs/dev && mkdev)

## minimal inittab for busybox /sbin/init, without ttys
cat >rootfs/etc/inittab <<-EOF
::sysinit:/etc/init.d/rcS
::askfirst:-/bin/sh
EOF

## filesystem information
cat >rootfs/etc/fstab <<-EOF
nodev /proc proc defaults 0 0
nodev /sys sysfs defaults 0 0
EOF

## system configuration/initialization script
cat >rootfs/etc/init.d/rcS <<-EOF
#!/bin/busybox sh
/bin/busybox --install -s
mount /proc
mount /sys
EOF
chmod 0755 rootfs/etc/init.d/rcS

exit 0
