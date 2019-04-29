#!/usr/bin/python3

# Build a sqlite database of all the commits

import optparse
import re
import sqlite3 as lite
import subprocess as sp
import collections
import datetime

mcc_buggy_funcs = collections.defaultdict(dict)

def connect_to_db(dbname):
    # connect to sqlite database ...
    try:
        con = lite.connect(dbname, 120)
    except:
        print("ERROR: Failed to connect to database: {0}".format(dbname))
        return -1, -1

    cur = con.cursor()
    return cur, con

####
#   check_and_init_db_table
####
def check_and_init_db_table(cur, con, tablename, fields):
    sqlcmd = "SELECT name FROM sqlite_master WHERE type == 'table' AND name = '{0}';".format(tablename)
    cur.execute(sqlcmd)
    res = cur.fetchall()
    if res:
        print("INFO: Table {0} exists".format(tablename))
        return 0
    else:
        print("INFO: Table {0} does not exist".format(tablename))

        sqlcmd = "CREATE TABLE {0} ({1});".format(tablename, fields)
        cur.execute(sqlcmd)
        con.commit()
        return 1


def parse_funcs_from_commit(commit_msg):
    lines =  commit_msg.split('\n')
    flist = []
    for line in lines:
        if re.search("^@@", line):
            tmp = line.split("@@")[2].split("(")[0].split(" ")[-1]
            if tmp and tmp != "{":
                flist.append(tmp)

    return flist

def parse_files_from_commit(commit_msg):
    lines =  commit_msg.split('\n')
    flist = []
    for line in lines:
        if re.search("^\+\+\+", line):
            flist.append(line[6:])

    return flist

#commit_id could be a hahs or tag...
def switch_to_commit(commit_id):
    git_cmd = "git checkout {0}".format(commit_id)
    try:
        ret = sp.call(git_cmd, shell=True, timeout=600) #give it 10 minutes...
        if not ret:
            return True
        else:
            return False
    except:
        print("ERROR: Not able to checkout commit: {0}".format(commit_id))
        return False

def process_commit(chash, ctype):

    git_cmd = "git log -1 -p {0}".format(chash)
    try:
        intro_commit_msg = sp.getoutput(git_cmd)
    except:
        print("ERROR: Problem getting name of the buggy function ({0})".format(chash))
        return

    fix_files = parse_files_from_commit(intro_commit_msg)
    fix_funcs = parse_funcs_from_commit(intro_commit_msg)

    if switch_to_commit(chash):
        mcc_cmd = "pmccabe {0} | egrep '{1}'".format(" ".join(set(fix_files)), "|".join(set(fix_funcs)))
        try:
            mcc_data = sp.getoutput(mcc_cmd)
        except:
            print("ERROR2: Problem getting name of the function ({0})".format(ctype))
            return

#        print(mcc_data)
        lines =  mcc_data.split('\n')
        for line in lines:
            tmp = line.split()
#            mcc_buggy_funcs[tmp[-1]] = tmp
            try:
                print("BUGFUNMCC{0}; {1}; {2}; {3}; {4}; {5}".format(ctype, chash, tmp[5], tmp[6], tmp[1], tmp[4]))
            except:
                print("ERROR: getting MCC: {0}".format(tmp))
    else:
        print("unable to switch to commit: {0}".format(chash))

    return fix_files, fix_funcs

def process_fixtag(taginfo):
    fix_hash = taginfo[1]

    if re.search("[0-9a-z]{40}", fix_hash):
        fix_files, fix_funcs = process_commit(fix_hash, "FIXHASH")

        print("FIX; {0}; {1}; {2}; {3}".format(fix_hash, len(set(fix_files)), len(set(fix_funcs)), set(fix_funcs)))

    intro_hash = taginfo[2]
    if re.search("[0-9a-z]{40}", intro_hash):
        intro_files, intro_funcs = process_commit(intro_hash, "INTROHASH")
        print("INTRO; {0}; {1}; {2}; {3}".format(intro_hash, len(set(intro_files)), len(set(intro_funcs)), set(intro_funcs)))

def mcc_bug_func():
    cur, con = connect_to_db('commits.db')

    sqlcmd = "SELECT * FROM bugtimetofix WHERE dtfix > 0;"
    cur.execute(sqlcmd)
    fixestags = cur.fetchall()

    count = 0
    for fixtag in fixestags:
        count += 1
        print("PROCESSING BUG NR. {0}...".format(count))
        try:
            process_fixtag(fixtag)
        except:
            print("ERROR AT FIXTAG: {0}".format(fixtag))
#    process_fixtag(fixestags[0])
#    process_fixtag(fixestags[1])

#    print(mcc_buggy_funcs)

#######################################
if __name__ == '__main__':
    mcc_bug_func()

