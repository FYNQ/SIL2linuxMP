#!/bin/bash

set -o xtrace
set -o errexit
set -o pipefail

export LC_ALL=C TZ=UTC
export GIT_DIR=/home/georg/linux-stable.git

test $# -eq 2

git log --max-count=1 --format='%H%x09%at%x09%ct%x09%s' $1
git log --max-count=1 --format='%H%x09%at%x09%ct%x09%s' $2

A=$(git log --max-count=1 --format='%ct' $1)
B=$(git log --max-count=1 --format='%ct' $2)
echo $(((B-A)/3600/24))

git rev-list --count $1..$2
git rev-list --count --no-merges $1..$2

git diff --shortstat $1..$2 | sed -e 's/^ //' -e 's/ files\? changed, /\t/' -e 's/ insertions\?(+), /\t/' -e 's/ deletions\?(-)//'

## --numbered --no-merges --all
git shortlog --summary v3.10..v3.10.1 | wc --lines

git ls-files --with-tree=$1 | wc --lines
git ls-files --with-tree=$2 | wc --lines

git ls-tree -r --name-only $1 | wc --lines
git ls-tree -r --name-only $2 | wc --lines

git ls-tree -r -t $1 | cut --bytes=1-11 | sort | uniq --count | paste --serial
git ls-tree -r -t $2 | cut --bytes=1-11 | sort | uniq --count | paste --serial


exit 0

set +o xtrace
git diff-tree -r $1..$2 | {
	total=0
	while read A B C D M F
	do
		X=0
		Y=0
		case $M in
			D) X=$(git cat-file -s $C) ;;
			A) Y=$(git cat-file -s $D) ;;
			M) X=$(git cat-file -s $C); Y=$(git cat-file -s $D) ;;
			*) echo ERROR; continue ;;
		esac
		total=$(($total + $Y - $X))
		printf '%d\t%d\t%d\t%s\n' $X $Y $(($Y-$X)) "$F"
	done
	echo total $total
}


## TODO --all, --no-merges
git log --numstat --format='%h' v3.10.100..v3.10.101



georg@tunix:~/2016-06-25-linux-git-stats$ git log v4.4..v4.5 | grep ':' | cut -d: -f1 | sort | uniq -c | sort -n
georg@tunix:~/2016-06-25-linux-git-stats$ #git log v4.4..v4.5 | grep --regexp='^    [A-Za-z-]*: ' | cut --delimiter=: --fields=1 | sort | uniq --count | sort --numeric-sort


*-by
Patchwork
staging
Fixes
Link
CC
Cc
Signed-off-by

georg@tunix:~/2016-06-25-linux-git-stats$ git log v4.4..v4.5 | grep --regexp='^    \([A-Za-z-]*-by\)\|\(Patchwork\)\|\(Fixes\)\|\(Link\)\|\(CC\)\|\(Cc\): ' | cut -d: -f1 | sort | uniq -c | sort -n
georg@tunix:~/2016-06-25-linux-git-stats$ git log v4.0..v4.6 | grep --regexp='^    [A-Za-z-]*: ' | cut --bytes=5- | cut --delimiter=: --fields=1 | grep -i -e '-by$' -e patchwork -e fixes -e '^link$' -e '^buglink$' -e '^cc$' | sort | uniq --count | sort --numeric-sort

georg@tunix:~/2016-06-25-linux-git-stats$ git log --format=%b v3.0..v4.6 | grep --regexp='^[A-Za-z-]*: ' | cut --delimiter=: --fields=1 | sort | uniq --count | sort --numeric-sort

