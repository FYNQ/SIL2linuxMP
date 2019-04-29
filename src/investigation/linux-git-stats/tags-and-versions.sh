#!/bin/bash

set -o xtrace
set -o errexit
set -o pipefail

export LC_ALL=C TZ=UTC
export GIT_DIR=/home/georg/linux-stable.git

#git remote update

git tag | cut --bytes=1-2 | uniq --count

git tag | sort --version-sort | grep --invert-match --regexp='^v2\.6\.11' >git-tag-1

## %d (tag: v2.6.12)

#xargs --max-args=1 git log --max-count=1 --format='%H%x09%at%x09%ct%x09%s' <git-tag-1 >git-tag-2

paste --delimiters='\t' git-tag-[12] >git-tag-3

awk '{ if (NR == 1) x=$1; else if (substr($1,1,length(x)) != x) { print x "\t" substr(a,length(x)+4) "\t" substr(b,length(x)+2); x=$1 } else if (substr($1,length(x)+1,3) == "-rc") a=$1; else if ($1 !~ /rc/) b=$1 }' <git-tag-1 >table

sed --expression='/^v4\.7/ d' --in-place table

exit 0

georg@tunix:~/2016-06-25-linux-git-stats$ cat git-tag | awk '(($1 != ("v" $NF)) && ($1 != $NF))'
v2.6.12-rc2	1da177e4c3f41524e886b7f1b8a0c1fc7321cac2	1113690036	1113690036	Linux-2.6.12-rc2
v2.6.13-rc2	a18bcb7450840f07a772a45229de4811d930f461	1120621593	1120621593	Linux v2.6.13-rc3
v2.6.16.26	e7291d7695d3271fe6062039a21e1ab276390554	1152992758	1152992758	Linux 2.6.16.25
v2.6.18	e478bec0ba0a83a48a0f6982934b6de079e7e6b3	1158723726	1158723726	Linux v2.6.18. Arrr!
v2.6.32-rc2	17d857be649a21ca90008c6dc425d849fa83db5c	1254088668	1254088668	Linux 2.6.32-rc1
v2.6.35.13	4de01ac37194505a91082dc9e131c5fe32b7b527	1304004084	1304004084	release-2.6.35.13

georg@tunix:~/2016-06-25-linux-git-stats$ cat git-tag | awk '($3 != $4) { print $4-$3 }' | sort -n ## -4278 .. 2219794

georg@tunix:~/linux-stable.git$ git shortlog --summary --numbered --no-merges v2.6.12 ## --all


georg@tunix:~/2016-06-25-linux-git-stats$ for N in $(seq 3); do git diff --shortstat v3.10.$N...v3.10.$((N+1)); done | sed -e 's/^ //' -e 's/ files\? changed, /\t/' -e 's/ insertions\?(+), /\t/' -e 's/ deletions\?(-)//'

georg@tunix:~/2016-06-25-linux-git-stats$ git log --numstat --format='%h' v3.10.100..v3.10.101

georg@tunix:~/2016-06-25-linux-git-stats$ for N in $(seq 3); do git rev-list --count v3.10.$N..v3.10.$((N+1)) | tr '\n' '\t'; git diff --shortstat v3.10.$N...v3.10.$((N+1)); done | sed -e 's/^ //' -e 's/ files\? changed, /\t/' -e 's/ insertions\?(+), /\t/' -e 's/ deletions\?(-)//'

## TODO --all, --no-merges

georg@tunix:~/2016-06-25-linux-git-stats$ git log --stat --format='%s' --grep='^Linux' v4.4.10 -- Makefile

