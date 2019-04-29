#!/usr/bin/python3

import optparse
import sqlite3 as lite
import collections
import re

domainmap = collections.defaultdict(list)
author_company_map = collections.defaultdict(set)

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
    """
    check if the talbe specified by tablename exists.
    If it does not, create it.
    """
    sqlcmd = ("SELECT name FROM sqlite_master WHERE type == 'table' AND "
              "name = '{0}';").format(tablename)
    cur.execute(sqlcmd)
    res = cur.fetchall()
    if res:
        print("INFO: Table {0} exists".format(tablename))
        return 0
    else:
        print("INFO: Table {0} does not exist".format(tablename))
        try:
             sqlcmd = "CREATE TABLE {0} ({1});".format(tablename, fields)
             cur.execute(sqlcmd)
             con.commit()
             return 1
        except:
             print("ERROR: Not able to create table with name {0}, despite not finding it".format(tablename))
             return 0


def read_domainmap_file(filename):
    linecounter = 0
    with open(filename) as fp:
        for line in fp:
            if not re.search("^#", line):
                pair = line.split(";")
                if len(pair) == 2:
                    domainmap[pair[0].strip()].append(pair[1].strip())
                else:
                    print("ERROR: the aliases file has problem! (line nr. {0})".format(linecounter))
                linecounter += 1

def write_mapping_to_db(cur, con, table):
    for author in author_company_map:
        try:
            for company in author_company_map[author]:
                  
                sql_cmd = ("SELECT * FROM {0} WHERE author == '{1}' and "
                          "company == '{2}';").format(table, author.replace("'", "''"), company.replace("'", "''"))
                cur.execute(sql_cmd)
                res = cur.fetchall()

                if not res:
                    sql_cmd = ("INSERT INTO {0} (author, company) VALUES('{1}', "
                               "'{2}');").format(table, author.replace("'", "''"), company.replace("'", "''"))
                    cur.execute(sql_cmd);
        except:
            print("ERROR: SQL insert failed: {0}".format(sql_cmd))

    con.commit();


def map_company_to_developer():

    parser = optparse.OptionParser()

    parser.add_option("-m", "--mapping-file", dest="domainmap", type="string", \
                      help=("File that contains domain mapping information."))
    parser.add_option("-o", "--only-explicit", action ="store_true", \
                      dest="only_explicit", \
                      help=("Only handle companies explicitly stated in the mapping file."))
    parser.add_option("-d", "--db-name", dest="db_name", type="string", \
                      help=("Name of the database that shall be used."))

    parser.set_defaults(domainmap="domain-map")
    parser.set_defaults(db_name="commits.db")
    parser.set_defaults(only_explicit=False)
    opts, args = parser.parse_args()


    read_domainmap_file(opts.domainmap)

    cur_db, con_db = connect_to_db(opts.db_name)

    check_and_init_db_table(cur_db, con_db, "author_company_map", \
                            "id INTEGER PRIMARY KEY AUTOINCREMENT, author TEXT, company TEXT")
    
    sqlcmd = "SELECT author, email FROM allcommits;"
    cur_db.execute(sqlcmd)
    res = cur_db.fetchall()

    for author in res:
        name = author[0]

        domain = ""

        delimiter_list = ["@", "-at-", "at", "œ"]
        dindex = 0

        for delimiter in delimiter_list:
            try:
                domain = author[1].split(delimiter)[1]
                break;
            except:
                domain = ""

        if domain:
            if domain in domainmap:
                author_company_map[name].add(domainmap[domain][0])
            else:
                print("Unknown domain: {0}".format(domain))
                if not opts.only_explicit:
                    author_company_map[name].add(domain)
        else:
            print("No domain found: {0}".format(author))

    write_mapping_to_db(cur_db, con_db, "author_company_map")

#######################################
if __name__ == '__main__':
    map_company_to_developer()
