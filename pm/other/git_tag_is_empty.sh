#!/bin/bash
set -o errexit && set -o pipefail
git tag | diff /dev/null /dev/stdin
