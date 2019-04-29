set -eux

RELEASE=wheezy
DIR=wheezy

sudo debootstrap --include=openssh-server,curl,tar,gcc,libc6-dev,time,strace,sudo,less,psmisc,selinux-utils,policycoreutils,checkpolicy,selinux-policy-default "--make-tarball=debian-$RELEASE.tar" $RELEASE $DIR

