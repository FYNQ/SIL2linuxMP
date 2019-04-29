#!/bin/bash
set -o errexit && set -o pipefail
diff /dev/stdin <(git log --format='%H %at %ct %s' | awk '((NR>1)&&(($2>A)||($3>C))) { print $1 } { L=$0; A=$2; C=$3; }') <<EOF
ef783a9ff8b5a9f01d3c4e07f4a6a0fdf828d01d
EOF
