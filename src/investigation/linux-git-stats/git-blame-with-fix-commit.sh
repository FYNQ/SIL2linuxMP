#!/bin/bash

## set -o xtrace
set -o errexit
set -o pipefail

export LC_ALL=C TZ=UTC
export GIT_DIR=/home/georg/linux-stable.git

test $# -eq 1

for i in $(git diff-tree -r --no-commit-id --name-only $1)
do
	git blame --line-porcelain $1^ -- $i | grep --only-matching '^[0-9a-f]\{40\}' >/tmp/git-blame-old
	git blame --line-porcelain $1  -- $i | grep --only-matching '^[0-9a-f]\{40\}' >/tmp/git-blame-new
	diff --unified=1 /tmp/git-blame-old /tmp/git-blame-new >/tmp/git-blame-diff || test $? -eq 1
	LIST=$(cat /tmp/git-blame-diff | grep -v -e '^+++' -e '^---' -e '^@' -e '^+' -e '^ ' | cut -c 2- | sort | uniq)
	echo $i $LIST
done

#rm /tmp/git-blame-*

exit 0

#v4.4.10
#git log -1 --stat faaf496612c39c8ca6d46fec5a6af78b85689f65
#georg@tunix:~/2016-06-25-linux-git-stats$ git blame --line-porcelain faaf496612c39c8ca6d46fec5a6af78b85689f65 -- drivers/clk/qcom/gcc-msm8960.c > Z2^C
