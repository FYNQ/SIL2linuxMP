#!/bin/bash

MONTHS=$(sqlite3 commits.db "SELECT month FROM allcommits;" | sort | uniq)
echo $MONTHS
SUBSYSTEMS=$(cat linux_subsys | cut -d ";" -f1)
echo $SUBSYSTEMS

for SUBSYS in $SUBSYSTEMS
do
    OUTFILE=tag_data_$SUBSYS
    for MONTH in $MONTHS
    do
        NRCOMMITS=$(sqlite3 commits.db "SELECT count(*) FROM allcommits WHERE month == '$MONTH' AND subsys LIKE '%$SUBSYS%';")
        NRNONMERGECOMMITS=$(sqlite3 commits.db "SELECT count(*) FROM allcommits WHERE month == '$MONTH' and (ladd >0 or lrm>0) AND subsys LIKE '%$SUBSYS%';")
        NRAB=$(sqlite3 commits.db "SELECT count(*) FROM allcommits WHERE month == '$MONTH' and ab <> '' and (ladd >0 or lrm>0) AND subsys LIKE '%$SUBSYS%';")
        NRRB=$(sqlite3 commits.db "SELECT count(*) FROM allcommits WHERE month == '$MONTH' and rb <> '' and (ladd >0 or lrm>0) AND subsys LIKE '%$SUBSYS%';")
        NRSOB=$(sqlite3 commits.db "SELECT count(*) FROM allcommits WHERE month == '$MONTH' and sob <> '' and (ladd >0 or lrm>0) AND subsys LIKE '%$SUBSYS%';")

        ATLEAST1=$(sqlite3 commits.db "SELECT count(*) from allcommits WHERE month == '$MONTH' and sob <> '' and (ladd>0 or lrm>0) AND subsys LIKE '%$SUBSYS%';")
        ATLEAST2=$(sqlite3 commits.db "SELECT count(*) from allcommits WHERE month == '$MONTH' and sob LIKE '%,%' and (ladd>0 or lrm>0) AND subsys LIKE '%$SUBSYS%';")
        ATLEAST3=$(sqlite3 commits.db "SELECT count(*) from allcommits WHERE month == '$MONTH' and sob LIKE '%,%,%' and (ladd>0 or lrm>0) AND subsys LIKE '%$SUBSYS%';")
        ATLEAST4=$(sqlite3 commits.db "SELECT count(*) from allcommits WHERE month == '$MONTH' and sob LIKE '%,%,%,%' and (ladd>0 or lrm>0) AND subsys LIKE '%$SUBSYS%';")
        ATLEAST5=$(sqlite3 commits.db "SELECT count(*) from allcommits WHERE month == '$MONTH' and sob LIKE '%,%,%,%,%' and (ladd>0 or lrm>0) AND subsys LIKE '%$SUBSYS%';")
        ATLEAST6=$(sqlite3 commits.db "SELECT count(*) from allcommits WHERE month == '$MONTH' and sob LIKE '%,%,%,%,%,%' and (ladd>0 or lrm>0) AND subsys LIKE '%$SUBSYS%';")

        YYYY=$(echo $MONTH | cut -d "/" -f2)
        MM=$(echo $MONTH | cut -d "/" -f1)

        echo $YYYY $MM $NRCOMMITS $NRNONMERGECOMMITS $NRSOB $NRRB $NRAB $ATLEAST1 $ATLEAST2 $ATLEAST3 $ATLEAST4 $ATLEAST5 $ATLEAST6 >> $OUTFILE
    done

    sort -n $OUTFILE > /tmp/subsys_tags.tmp
    mv /tmp/subsys_tags.tmp $OUTFILE

done
