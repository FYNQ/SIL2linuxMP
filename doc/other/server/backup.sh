#!/bin/bash
T="$(date +%s)"
L="etc home root usr/lib/cgi-bin usr/share/gitweb var/backups var/cache/git var/log var/www"
tar --directory / --create --gzip --file /home/georg/backup/$T.tar.gz \
	--exclude=home/georg/backup --exclude=home/georg/SIL2LinuxMP $L
cd /home/georg/backup
chown georg:georg $T.tar.gz
chmod 0600 $T.tar.gz
sha1sum --binary $T.tar.gz >>SHA1SUMS
exit 0
