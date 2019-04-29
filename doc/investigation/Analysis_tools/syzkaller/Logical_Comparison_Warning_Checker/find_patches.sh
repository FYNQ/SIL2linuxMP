#!/bin/bash

set -eux

VERSIONS_TO_TEST=("4.14" "4.9" "4.4" "3.16" "3.2")

for version in "${VERSIONS_TO_TEST[@]}"
do
	git checkout linux-$version.y
	mkdir -p patches-$version
	(cd patches-$version; \
		git log v$version.. --oneline \
		| awk '{print $1}' \
		| xargs -L 1 git format-patch -1;
	)

	python3 find_logical_replacements.py patches-$version > $version.log
done



