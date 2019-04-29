#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# get the commit count per sublevel pointwise or cumulative ("c")
# arguments is the tag as displayed by git tag and the number
# of sublevels to be counted. If count is out of range for a 
# specific sublevel it will terminate the loop
# the base is passed in as additional argument or the rev 
# taken if not passed.
# Argument handling is a grown mess...again.
# e.g to get the v4.4 commits up to sublevel 40 relative to v4.1 use:
# ./get_subl_commits.py v4.4 40 v4.1

import os, re, sys, subprocess
from datetime import datetime as dt
    
def get_commit_cnt(git_cmd):
   cnt = 0
   raw_counts = git_cmd.communicate()[0]
   # if we request something that does not exist -> 0
   cnt = re.findall('[0-9]*-[0-9]*-[0-9]*', str(raw_counts))
   return len(cnt)

def get_commit_base(git_cmd):
   date = list()
   raw_date = git_cmd.communicate()[0]
   date = re.findall('[0-9]+', str(raw_date))
   if(len(date) > 1):
       print("Something went wrong more than one date in %s" % date)
       sys.exit(-1)
   return date[0]

def get_tag_days(git_cmd, base):
   seconds = git_cmd.communicate()[0]
   return (int(seconds) - base)//3600

# get dates of all commits - unsorted 
rev = sys.argv[1]
rev_range = int(sys.argv[2])
cumulative = 0
if len(sys.argv) == 4:
    dir = sys.argv[3]
else:
    dir = "."
gitbase = "git log -1 --pretty=format:\"%ct\" " + rev
git_base_date = subprocess.Popen(gitbase, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, shell=True)
commit_base = int(get_commit_base(git_base_date))
print("#sublevel commits for %s stable fixes in %s" % (rev, dir))
print("lv hour bugs") #tag for R data.frame
rev1 = rev
for sl in range(1,rev_range+1):
    rev2 = rev + "." + str(sl)
    gitcnt = "git rev-list --pretty=format:\"%ai\" " + rev1 + "..." + rev2 + " " + dir
    gittag = "git log -1 --pretty=format:\"%ct\" " + rev2
    git_rev_list = subprocess.Popen(gitcnt, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, shell=True)
    commit_cnt = get_commit_cnt(git_rev_list)
    if cumulative == 0:
        rev1 = rev2
    git_tag_date = subprocess.Popen(gittag, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, shell=True)
    days = get_tag_days(git_tag_date, commit_base)
    print("%d %d %d" % (sl, days, commit_cnt))
