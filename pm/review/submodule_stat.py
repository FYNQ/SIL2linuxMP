#!/usr/bin/python3

import subprocess as sp

alias_mapping = {'Andi <andi@opentech.at>' : 'Andreas Platschek <andreas.platschek@opentech.at>',
                 'Andreas Platschek <andi@opentech.at>': 'Andreas Platschek <andreas.platschek@opentech.at>',
                 'Andreas Platschek (SIL2LinuxMP admin account) <andi@opentech.at>': 'Andreas Platschek <andreas.platschek@opentech.at>',
                 'andi p <andi@opentech.at>': 'Andreas Platschek <andreas.platschek@opentech.at>',
                 'Lucas Boehm <lucas@opentech.at>': 'Lucas Böhm <lucas@opentech.at>'}


sp.getoutput("git submodule foreach 'git checkout master'") # make sure were on master!
sp.getoutput("git submodule foreach 'git pull'")

sub_stats_raw = sp.getoutput("git submodule foreach 'git shortlog --email --numbered --summary' | egrep -v 'Entering'")

combined_stats = dict()
for line in sub_stats_raw.split("\n"):
    user_raw = " ".join(line.split()[1:])
    nr_commits = int(line.split()[0])

    if user_raw in alias_mapping.keys():
        user = alias_mapping[user_raw]
    else:
        user = user_raw

    if user in combined_stats.keys():
        combined_stats[user] += nr_commits
    else:
        combined_stats[user] = nr_commits

for x in combined_stats:
    print("{0:>6}\t{1}".format(combined_stats[x], x))
