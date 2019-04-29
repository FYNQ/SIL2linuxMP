#!/bin/bash

set -o xtrace
set -o errexit
set -o pipefail

wget --no-clobber http://www.busybox.net/downloads/binaries/1.21.1/busybox-x86_64
chmod 0755 busybox-x86_64

git clone git://git.kernel.org/pub/scm/utils/util-linux/util-linux.git
cd util-linux
bash autogen.sh
 ./configure --enable-static-programs=nsenter,unshare
make -j12
cd -

cd ../netlink/standalone/
make
cd -

cp --archive /lib/modules/$(uname -r)/kernel/drivers/net/ethernet/intel/e1000/e1000.ko .
cp --archive /lib/modules/$(uname -r)/kernel/drivers/net/veth.ko .
cp --archive util-linux/nsenter.static nsenter
cp --archive util-linux/unshare.static unshare
cp --archive ../netlink/standalone/example nlnetns

rm -rf util-linux

cat >init <<EOF_INIT
#!/busybox-x86_64 sh

is_host() { test -c /dev/console; }
is_guest() { test ! -c /dev/console; }

export PATH=/usr/sbin:/usr/bin:/sbin:/bin
/busybox-x86_64 mkdir --parents /bin /dev /etc/init.d /lib/modules /home /proc /sbin /sys /tmp /usr/bin /usr/sbin /var/run
/busybox-x86_64 --install -s

chown -R 0:0 /

cat >/etc/fstab <<EOF
nodev /proc proc defaults 0 0
nodev /sys sysfs defaults 0 0
EOF

ln -s /proc/mounts /etc/mtab
mount -t proc nodev /proc
mount -t sysfs nodev /sys

cat >/etc/init.d/rcS <<EOF
#!/bin/sh
exit 0
EOF
chmod 0755 /etc/init.d/rcS

cat >/etc/passwd <<EOF
root:x:0:0:root:/root:/bin/sh
user:x:1000:1000:user:/home/user:/bin/sh
EOF

cat >/etc/group <<EOF
root:x:0:
user:x:1000:
EOF

if is_host
then
	echo HOST

	mdev -s

	echo 1 >/proc/sys/net/ipv4/ip_forward
	echo 1 >/proc/sys/kernel/unprivileged_userns_clone

	insmod /e1000.ko
	ifconfig lo up
	ifconfig eth0 10.0.2.15 up
	route add default gateway 10.0.2.2
	echo bb >/etc/hostname
	echo nameserver 10.0.2.3 >/etc/resolv.conf

	insmod /veth.ko
	ip link add type veth
	ifconfig veth0 192.168.0.1 up

	mkdir /rootfs
	cp --archive /busybox-x86_64 /init /rootfs
	cp --archive /dev /rootfs/dev ## TODO
	rm /rootfs/dev/console /rootfs/dev/tty*
	mknod /rootfs/dev/ttyS1 c 4 65
	chown -R user:user /rootfs
	cd /

	mount -t tmpfs nodev /sys/fs/cgroup
	mkdir /sys/fs/cgroup/cpuset
	mount -t cgroup -o cpuset nodev /sys/fs/cgroup/cpuset
	mkdir /sys/fs/cgroup/cpuset/gpos
	echo 2-3 >/sys/fs/cgroup/cpuset/gpos/cpuset.cpus
	echo 0 >/sys/fs/cgroup/cpuset/gpos/cpuset.mems

	sh -c 'echo \$\$ >/sys/fs/cgroup/cpuset/gpos/tasks && su -c /launcher.sh user' &

	## wait for the PID of the container, then move ethernet devices
	sleep 1
	/nlnetns eth1 \$(pidof unshare)
	/nlnetns veth1 \$(pidof unshare)
else
	## wait for ethernet devices, then configure them
	sleep 2
	echo GUEST
	ip link list
	ifconfig eth1 10.0.2.16 up
	ifconfig veth1 192.168.0.2 up

	## ::askfirst:-/bin/sh
	## ::respawn:/sbin/getty -n -L ttyS1 115200 vt100
	cat >/etc/inittab <<-EOF
	::sysinit:/etc/init.d/rcS
	ttyS1::askfirst:-/bin/sh
	EOF
fi

exec /sbin/init
EOF_INIT
chmod 0755 init

cat >launcher.sh <<EOF
#!/bin/sh
/unshare --ipc --mount --net --pid --uts --user --fork --map-root-user \
	/usr/bin/env -i /usr/sbin/chroot rootfs /init
EOF
chmod 0755 launcher.sh

find busybox-x86_64 init launcher.sh e1000.ko veth.ko nsenter unshare nlnetns \
| cpio --create --format newc \
| gzip >initrd.cpio.gz

## -monitor none ## disabled because of wheezy qemu parse error
qemu-system-x86_64 \
-enable-kvm \
-smp 4 \
-m 256M \
-kernel /boot/vmlinuz-$(uname -r) \
-initrd initrd.cpio.gz \
-append 'console=ttyS0' \
-display none \
-parallel none \
-net nic \
-net user \
-net nic \
-net user \
-serial stdio \
-serial tcp:127.0.0.1:1234,server,nowait

exit 0
