#!/usr/bin/python3

import optparse
import sqlite3 as lite
import datetime
import pandas
import matplotlib.pyplot as plt

def connect_to_db(dbname):
    # connect to sqlite database ...
    try:
        con = lite.connect(dbname, 120)
    except:
        print("ERROR: Failed to connect to database: {0}".format(dbname))
        return -1, -1

    cur = con.cursor()
    return cur, con

def bugduration_func():
    cur, con = connect_to_db('commits.db')

    sqlcmd = "SELECT hashbugfix, dtfix FROM bugtimetofix WHERE dtfix > 0;"
    bugdata = pandas.read_sql(sqlcmd, con)


    commit_dates = pandas.DataFrame(columns=['chash', 'month'])

    for chash in bugdata.hashbugfix:
        sqlcmd = "SELECT chash, month FROM allcommits WHERE chash == '{0}';".format(chash)
        commit_dates = commit_dates.append(pandas.read_sql(sqlcmd, con), ignore_index=True)

    # the hash columns in commit_dates and bugdata have different names,
    # lets fix that, so we can merge them.
    commit_dates.columns=['hashbugfix', 'month']

    commit_dates["month"], commit_dates["year"] = zip(*commit_dates["month"].str.split('/').tolist())

    bugdata = commit_dates.combine_first(bugdata)

    groupedbydate = bugdata.groupby(['year', 'month'])

    print(groupedbydate)
    
    fixes_durations = pandas.DataFrame(columns=['mmonth', 'mmean', 'mmax', 'mmin', 'fixcount'])

    for name, group in groupedbydate:
        print(name, group)
        tmp_month = "{0}/{1}".format(name[1], name[0])
        tmp_mean = group.dtfix.mean()
        tmp_max = group.dtfix.max()
        tmp_min = group.dtfix.min()
        tmp_count = group.dtfix.count()

        tmp = pandas.DataFrame([[tmp_month, tmp_mean, tmp_max, tmp_min, tmp_count]], columns=['month', 'mmean', 'mmax', 'mmin', 'fixcount'])
        fixes_durations = fixes_durations.append(tmp, ignore_index=True)

    fixes_durations[['fixcount']].plot(kind='bar', legend=True, x=fixes_durations['month'])
    plt.show()

    fixes_durations.plot(x='month')
    plt.show()

#######################################
if __name__ == '__main__':
    bugduration_func()
