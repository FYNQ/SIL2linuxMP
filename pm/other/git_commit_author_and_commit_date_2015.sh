#!/bin/bash
set -o errexit && set -o pipefail
git log --date=short --format='%ad%n%cd' | cut -c 1-4 | sort | uniq | diff <(echo 2015) /dev/stdin
