#!/bin/bash
set -o errexit && set -o pipefail
find -path ./.git -prune \
	-or -type f -executable -not -name '*~' \
		-not -name '*.sh' -not -name '*.py' -print \
	-or -name '*.sh' -not -executable -print \
	-or -name '*.py' -not -executable -print \
| diff /dev/null /dev/stdin
