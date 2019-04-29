#!/bin/bash

while read -r LINE  || [[ -n "$LINE" ]]; do
    NAME=$(echo $LINE | cut -d ":" -f1)
    EMAILS=$(echo $LINE | cut -d ":" -f2)

    CMD="log --oneline --no-merges "
    for E in $EMAILS; do
	    CMD=$CMD" --author "$E
    done
    git $CMD > /tmp/cmreport_stats.tmp
    COUNT=$(cat /tmp/cmreport_stats.tmp | wc -l )
    echo $COUNT $NAME

done < "aliases.txt" 

rm /tmp/cmreport_stats.tmp
