#!/bin/bash

set -o xtrace
set -o pipefail
set -o errexit

## TODO we should avoid building png from fig over and over again
## sed -e 's/ $(filter-out $(PRJ_PDF),$(BUILDME))//' -i share/Makefile

RET=0

for i in $(find doc pm -name Makefile)
do
	if ! make --directory "$(dirname $i)"
	then
		echo "ERROR $i"
		RET=1
	fi
done

exit $RET
