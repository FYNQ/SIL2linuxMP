#!/bin/bash
set -o errexit && set -o pipefail
for i in $(find -name '*.fig'); do find $(dirname $i) -name $(basename ${i%.fig})'.*' -not -name '*.fig'; done \
| diff /dev/null /dev/stdin
