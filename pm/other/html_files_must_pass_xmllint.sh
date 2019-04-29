#!/bin/bash
set -o errexit && set -o pipefail
find -path ./pm/weekreports/siro -prune -or -type f -name '*.html' -print | sort | xargs xmllint --valid --html --noout 2>&1 \
| diff /dev/null /dev/stdin
