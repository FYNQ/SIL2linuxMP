#!/bin/bash
set -o pipefail
export LC_ALL=C
cd $(git rev-parse --show-toplevel)
for i in pm/other/*.sh
do
	test $i '!=' pm/other/test_all.sh || continue
	bash $i
	ret=$?
	echo $ret $i
	test $ret -eq 0 || RET=2
done
exit $RET
