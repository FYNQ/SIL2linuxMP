#
# Usage: ./get_rand_commit.py v4.9..v4.9.24
#
import subprocess as sp
import random
import sys

v_range=sys.argv[1]

commits = sp.getoutput('git log --format="%H" {0}'.format(v_range)).split()

r = random.randrange(1, len(commits))

rc = sp.getoutput('git log --format="%ad;%an" -1 {0}'.format(commits[r])).split(";")
rcs = sp.getoutput('git log --shortstat -1 {0} | tail -n 1'.format(commits[r])).strip()

print("Commit: \t| {0}".format(commits[r]))
print("Date: \t\t| {0}".format(rc[0]))
print("Author: \t| {0}".format(rc[1]))
print("Stat: \t\t| {0}".format(rcs))
print("Source: \t| ")
print("Consequence: \t| ")
print("Severitiy: \t| ")
print("Safety-related: | ")
print("Note: \t\t| ")
print("Testcase: \t|" )
print("Root-Cause: \t|")
print("Reported: \t|")
print("Reported by: \t|")
print("Introduced: \t|")
print("\tDate: \t|")
print("\tStat: \t|")
print("\tFrom: \t|")
print("\tOffset: |")
print("\tAge: \t|")
print("\tRank: \t|")
print("\tNote: \t|")
print("Action: \t|")

