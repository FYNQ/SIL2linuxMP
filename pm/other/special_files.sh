#!/bin/bash
set -o errexit && set -o pipefail
find -path ./.git -prune -or -not -type d -not -type f -not -type l -print \
| diff /dev/null /dev/stdin
