#!/bin/bash
ssh \
-o GlobalKnownHostsFile=/dev/null \
-o UserKnownHostsFile=/dev/null \
-o StrictHostKeyChecking=no \
-i config/includes.chroot/etc/skel/.ssh/id_rsa \
-p 2222 \
user@127.0.0.1 \
"$@"
