#!/bin/bash
set -o errexit && set -o pipefail
find -not -regex '^[-/A-Za-z0-9_.+~]*$' \
| diff /dev/null /dev/stdin
