#!/bin/bash
set -o errexit && set -o pipefail
git ls-files --ignored --exclude-standard \
| diff /dev/null /dev/stdin
