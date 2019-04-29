#!/bin/bash
set -o errexit && set -o pipefail
for i in $(find -path ./pm/weekreports/siro -prune -or -type f -name '*.html' -print | sort)
do
	if ! diff --brief <(head -n6 index.html) <(head -n6 $i) >/dev/null; then
		echo $i
		ret=2
	fi
	if ! diff --brief <(tail -n2 index.html) <(tail -n2 $i) >/dev/null; then
		echo $i
		ret=2
	fi
done
exit $ret
