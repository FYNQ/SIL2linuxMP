#!/bin/bash
set -o errexit && set -o pipefail
git log --no-merges --format=full 273d050103fbd12c741fa0158cc88b06532b812d.. \
| awk --field-separator : '
/^commit/ {
	A = X["Author"]
	C = X["Commit"]
	S = X["    Signed-off-by"]

	if (A != C || A != S)
		print H

	delete X
	H = substr($0,8)
}
{ X[$1]=$2 }' \
| diff /dev/null /dev/stdin
