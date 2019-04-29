#!/bin/bash
qemu-system-x86_64 \
-enable-kvm \
-m 3G \
-net nic \
-net user,hostfwd=tcp:127.0.0.1:2222-:22 \
-snapshot \
-cdrom live-image-amd64.hybrid.iso
