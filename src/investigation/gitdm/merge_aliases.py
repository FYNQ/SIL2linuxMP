#!/usr/bin/python3

import optparse
import sqlite3 as lite
import collections

aliases = collections.defaultdict(list)

def connect_to_db(dbname):
    # connect to sqlite database ...
    try:
        con = lite.connect(dbname, 120)
    except:
        print("ERROR: Failed to connect to database: {0}".format(dbname))
        return -1, -1

    cur = con.cursor()
    return cur, con

def read_config_file(filename):
    linecounter = 0
    with open(filename) as fp:
        for line in fp:
            pair = line.split(";")
            try:
                aliases[pair[0].strip()].append(pair[1][:-1].strip())
            except:
                print("ERROR: the aliases file has problem! (line nr. {0})".format(linecounter))
            linecounter += 1

def merge_rows(cur, con, developer, alias):
    print("Merging {0} into {1}".format(alias, developer))

    sqlcmd_developer = "SELECT * FROM developers WHERE name == '{0}'".format(developer)
    cur.execute(sqlcmd_developer)
    res_developer = cur.fetchone()
    print(res_developer)

    sqlcmd_alias = "SELECT * FROM developers WHERE name == '{0}'".format(alias)
    cur.execute(sqlcmd_alias)
    res_alias = cur.fetchone()
    print(res_alias)

    if res_alias:
        if res_developer:
            sqlcmd = ("UPDATE developers SET allcommits={0}, commits={1}, "
                      "sob={2}, ssob={3}, rb={4}, tb={5}, ab={6}, repb={7}, "
                      "ladd={8}, lrm={9}, score={10} WHERE name == '{11}'"
                      ";").format(int(res_developer[1])+int(res_alias[1]), \
                                  int(res_developer[2])+int(res_alias[2]), \
                                  int(res_developer[3])+int(res_alias[3]), \
                                  int(res_developer[4])+int(res_alias[4]), \
                                  int(res_developer[5])+int(res_alias[5]), \
                                  int(res_developer[6])+int(res_alias[6]), \
                                  int(res_developer[7])+int(res_alias[7]), \
                                  int(res_developer[8])+int(res_alias[8]), \
                                  int(res_developer[9])+int(res_alias[9]), \
                                  int(res_developer[10])+int(res_alias[10]), \
                                  int(res_developer[11])+int(res_alias[11]), \
                                  developer)
            cur.execute(sqlcmd)
            con.commit()
        else:
            sqlcmd = ("INSERT INTO {0} (name, allcommits, commits, sob, ssob, "
                   "rb, tb, ab, repb, ladd, lrm, score) VALUES('{1}', "
                   "{2}, {3}, {4}, {5}, {6}, {7}, {8}, {9}, {10}, {11},"
                   " {12});").format("developers", developer,\
                                     int(res_alias[1]), \
                                     int(res_alias[2]), \
                                     int(res_alias[3]), \
                                     int(res_alias[4]), \
                                     int(res_alias[5]), \
                                     int(res_alias[6]), \
                                     int(res_alias[7]), \
                                     int(res_alias[8]), \
                                     int(res_alias[9]), \
                                     int(res_alias[10]), \
                                     int(res_alias[11]))
            print(sqlcmd)
            cur.execute(sqlcmd)
            con.commit()

        sqlcmd = "DELETE FROM developers WHERE name == '{0}'".format(alias)
        cur.execute(sqlcmd)
        con.commit()

def merge_aliases():

    parser = optparse.OptionParser()

    parser.add_option("-a", "--alias-file", dest="aliasfile", type="string", \
                      help=("File that contains alias information."))
    parser.add_option("-d", "--db-name", dest="db_name", type="string", \
                      help=("Name of the database that shall be used."))

    parser.set_defaults(aliasfile="aliases")
    parser.set_defaults(db_name="commits.db")
    opts, args = parser.parse_args()


    read_config_file(opts.aliasfile)
    print(aliases)

    cur_db, con_db = connect_to_db(opts.db_name)

    for developer in aliases:
        for alias in aliases[developer]:
            merge_rows(cur_db, con_db, developer, alias)

#######################################
if __name__ == '__main__':
    merge_aliases()
