#!/bin/bash

set -o xtrace
set -o errexit
set -o pipefail

## debootstrap takes a while, so we do it only once
if ! test -e wheezy.tar.gz
then
	sudo debootstrap --include=busybox-static,openssh-server wheezy wheezy http://http.debian.net/debian
	sudo rm wheezy/var/cache/apt/archives/*.deb
	sudo tar czf wheezy.tar.gz wheezy
fi

## root filesystem from scratch
sudo rm --force --recursive wheezy
sudo tar xzf wheezy.tar.gz
sudo rm --force wheezy/dev/{console,tty*,loop*,ram*}
sudo chown --recursive $USER:$USER wheezy

## disable udev
chmod a-x wheezy/etc/init.d/udev

## disable all ttys, they dont work
sed -e '/getty .* tty[1-6]/ s/^/#/' -i wheezy/etc/inittab

## workaround console problems, use a regular file
true >wheezy/dev/console

## warning, bash running on port 1234 for debugging
cat >wheezy/etc/rc.local <<EOF
#!/bin/bash
/bin/netcat -l -p 1234 -c '/bin/bash 2>&1' &
## /sbin/poweroff
exit 0
EOF
chmod 0755 wheezy/etc/rc.local

exit 0
