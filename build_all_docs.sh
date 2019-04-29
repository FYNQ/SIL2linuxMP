#!/bin/bash

make 2> /dev/null | egrep 'ERROR|SUCCESS' | tee /tmp/SIL2_docbuild

if test -n "$(cat /tmp/SIL2_docbuild | egrep ERROR)"; then
	exit $(cat /tmp/SIL2_docbuild | egrep "ERROR" | wc -l)
else
	exit 0
fi
