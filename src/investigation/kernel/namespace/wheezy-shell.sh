#!/bin/bash
sudo nsenter --target "$(pidof unshare)" --net netcat localhost 1234
