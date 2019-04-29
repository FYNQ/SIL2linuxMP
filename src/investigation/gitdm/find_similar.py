#!/usr/bin/python3

import optparse
import sqlite3 as lite
import collections

simentries = collections.defaultdict(list)

def connect_to_db(dbname):
    # connect to sqlite database ...
    try:
        con = lite.connect(dbname, 120)
    except:
        print("ERROR: Failed to connect to database: {0}".format(dbname))
        return -1, -1

    cur = con.cursor()
    return cur, con

def search_similar(cur, con, table, column):
    
    sqlcmd = ("SELECT {0} FROM {1};".format(column, table))
    cur.execute(sqlcmd)
    allentries = cur.fetchall()

    for entry in allentries:
        for compentry in allentries:
            if not compentry[0] == entry[0]:
                # find occassions were only lower/captial letters differ, but
                # the name is the same except for that:
                if compentry[0].lower() == entry[0].lower():
                    if entry[0] not in simentries and compentry[0] not in simentries:
                        if not compentry[0] in simentries[entry[0]] and not entry[0] in simentries[compentry[0]]:
                            simentries[entry[0]].append(compentry[0])
                # find occassions were "FIRST LAST" and "LAST FIRST" are used:
                elif len(entry[0].split()) == len(compentry[0].split()):
                    if len(entry[0].split()) == 2: ## limit this to name were one first and one last name is given
                        # check if FIRST==LAST and LAST==FIRST
                        if entry[0].split()[0].lower() == compentry[0].split()[1].lower() and \
                            entry[0].split()[1].lower() == compentry[0].split()[0].lower():
                            if not compentry[0] in simentries[entry[0]] and not entry[0] in simentries[compentry[0]]:
                                # simentries[entry[0]] = compentry[0]
                                simentries[entry[0]].append(compentry[0])

    for name in simentries:
        for alias in simentries[name]:
            print("{0}; {1}".format(name, alias))

def find_similar():

    parser = optparse.OptionParser()

    parser.add_option("-d", "--db-name", dest="db_name", type="string", \
                      help=("Name of the database that shall be used."))

    parser.add_option("-c", "--column", dest="column", type="string", help=("name of the column that shall be checked for similar entries"))
    parser.add_option("-t", "--table", dest="table", type="string", help=("name of the table that shall be checked for similar entries"))

    parser.set_defaults(db_name="commits.db")
    parser.set_defaults(table="developers")
    parser.set_defaults(column="name")
    opts, args = parser.parse_args()

    dbcur, dbcon = connect_to_db(opts.db_name)
    search_similar(dbcur, dbcon, opts.table, opts.column)

#######################################
if __name__ == '__main__':
    find_similar()

