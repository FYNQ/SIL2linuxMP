#!/bin/bash
# just dump the commandlines used into a shell script
# ugly but it does the job 
# 3.1 messes up because it pulled in 3.1X - this needs
# fixing but not here -> move to DLCDM

for V in `seq 12 39` ; do for tag in `git tag | grep -e "v2.6.$V" | grep  -v -e "-rc" | sort -n -k 3 -t "." ` ; do echo -n "$V "; git log -1 --pretty=format:"%ct" $tag ; echo "" ; done > ../timeline/2.$V ; done
for V in `seq 0 19` ; do for tag in `git tag | grep -e "v3.$V" | grep  -v -e "-rc" | sort -n -k 3 -t "." ` ; do echo -n "$V "; git log -1 --pretty=format:"%ct" $tag ; echo "" ; done > ../timeline/3.$V ; done
for V in `seq 0 9` ; do for tag in `git tag | grep -e "v4.$V" | grep  -v -e "-rc" | sort -n -k 3 -t "." ` ; do echo -n "$V "; git log -1 --pretty=format:"%ct" $tag ; echo "" ; done > ../timeline/4.$V ; done
