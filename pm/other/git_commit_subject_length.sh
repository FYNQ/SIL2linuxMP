#!/bin/bash
set -o errexit && set -o pipefail
git log --format='%s' | awk '(length<7)||(length>142)' \
| diff /dev/null /dev/stdin
