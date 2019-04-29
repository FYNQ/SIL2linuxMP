#!/bin/bash
set -o errexit && set -o pipefail
find -path ./.git -prune -or -type f -empty -print \
| diff /dev/null /dev/stdin
