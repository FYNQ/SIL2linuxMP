#!/bin/bash
set -o errexit && set -o pipefail
git log --perl-regexp --grep '[^\t -~]' \
| diff /dev/null /dev/stdin
