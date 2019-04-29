#!/bin/bash
set -o errexit && set -o pipefail
find -type l -xtype l \
| diff /dev/null /dev/stdin
