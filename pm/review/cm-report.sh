#!/bin/bash

eval "$(ssh-agent -s)"
ssh-add ~/.ssh/admin

GITOLITE_ADMIN=/home/admin/gitolite-admin/
GITOLITE_LOGS=/home/admin/gitolite-logs/

#export LC_ALL=C TZ=UTC

p() { printf "$2\t$1\n"; }

## printf "\ngitolite repositories\n"
#ssh -T -p 2200 gitolite@projects.osadl.org

printf "\nGIT stats\n"
p commits $(git rev-list --count HEAD)
p merges $(git rev-list --merges HEAD | wc -l)
p conflicts $(git rev-list --merges --grep '^Conflicts:$' HEAD | wc -l)
p rejects $(git branch --all | grep 'remotes/origin/reject-' | wc -l)
p branches $(git branch --all | grep 'remotes/origin/' | wc -l)
p CM-fixes $(git rev-list --count --author '^[Georg Schiesser|Andreas Platschek]' --grep '^fixes:' HEAD)


#printf "\nGIT objects\n"
## git gc --quiet
## du --summarize --human-readable .git/objects/pack
#git count-objects --verbose

#printf "\nGIT tree stats\n"
#git ls-tree -r -t origin/master | cut -c 1-11 | sort | uniq -c

printf "\nTOP10 authors\n"
#git shortlog --email --numbered --summary | head
bash author_stats.sh | sort -rn | head

printf "\nTOP10 authors in git submodules\n"
/usr/bin/python3 submodule_stat.py | sort -nr | head

printf "\nCurrent list of submodules\n"
git submodule status | rev | cut -d " " -f1-2 | rev

printf "\ncommits ahead/behind origin/master, last commit date\n"
for i in $(git for-each-ref --format="%(refname:short)" refs/remotes/origin)
do
	AB="$(git rev-list --count --left-right $i...origin/master)"
	CD="$(git log -1 --date=short --format='%cd' $i)"
	printf "%s\t%s\t%s\n" "$AB" "$CD" "$i"
done

#printf "\ncommits by timezone\n"
#git log --date=iso --format='%ad%n%cd' | cut -c 21-25 | sort -n | uniq -c

#printf "\ncommits by UTC hour\n"
#git log --date=local --format='%ad%n%cd' | cut -d ' ' -f4 | cut -d: -f1 | sort -n | uniq -c

printf "\ngitolite stats\n"
awk '{ print $4 " " $2 }' $GITOLITE_LOGS/*.log | sed -e 's/Die/DENIED/' | sort | uniq -c

printf "\nSSH pub key fingerprints\n"
(cd $GITOLITE_ADMIN/keydir/ && find -name '*.pub' | sort | xargs -rn1 ssh-keygen -lf)

exit 0
