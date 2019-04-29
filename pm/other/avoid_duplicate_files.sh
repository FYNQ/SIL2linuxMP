#!/bin/bash
set -o errexit && set -o pipefail
my_whitelist() {
	echo cbec830e0d81505b54bc40b3329a5f2184e857be *./doc/other/review_BMW_March19/Debian_QA_overview/abstraction
	echo cbec830e0d81505b54bc40b3329a5f2184e857be *./doc/other/review_BMW_March19/SIL2LinuxMP_ISO9001/abstraction
}
find -path ./.git -prune -or -type f -not -name '*~' -print \
| xargs -r sha1sum --binary \
| awk '{ X[$1]++; Y[$1]=Y[$1] $0 "\n"; }
END { for (i in X) if (X[i] > 1) printf("%s", Y[i]) }' \
| sort | diff <(my_whitelist) /dev/stdin
