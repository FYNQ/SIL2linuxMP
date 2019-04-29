#!/usr/bin/python3

# Build a sqlite database of all the commits

# pylint: disable=superfluous-parens

import optparse
import re
import sys
import sqlite3 as lite
from datetime import date
import collections
import subprocess as sp

developers = collections.defaultdict(dict)

####
#  connect_to_db()
####
def connect_to_db(dbname):
    """
    Connect to sqlite database dbname (plus error handling).
    """
    # connect to sqlite database ...
    try:
        con = lite.connect(dbname, 120)
    except:
        print("ERROR: Failed to connect to database: {0}".format(dbname))
        return None, None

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

def calculate_score(nr_allcommits, nr_commits, nr_sob, nr_ssob, \
                    nr_rb, nr_tb, nr_ab, nr_repb, nr_ladd, nr_lrm):
    """
    The formula for calculating the developers score is contained in this
    function. The current version is just a first quick shot, not sure if
    this is even close to usable, but isolating the formula into one function
    will make it easier to work on the formula without disturbance of other
    parts of the code.
    """
    contrib_weight = 1
    review_weight = 0.5
    man_weight = 0.1

    contribution_score = (nr_ladd + nr_lrm) * contrib_weight
    review_score = (nr_rb) * review_weight
    management_score = (nr_allcommits - nr_commits) * man_weight
    overall_score = contribution_score + review_score + management_score
    return overall_score

def get_open_commits(cur, con, tablename):
    """
    Get a list of all commits in the allcommits table that have not been handled yet.
    """
    from_hash = fetch_run_config(cur, con, "from_hash") 
    to_hash = fetch_run_config(cur, con, "to_hash")

    chashes = sp.getoutput('git log --format="%H" {0}..{1}'.format(from_hash, to_hash))
    return chashes.split()

def fetch_run_config(cur, con, config_item):
    sql_cmd = ("SELECT val FROM runconfig WHERE "
               "confname =='{0}'").format(config_item)
    cur.execute(sql_cmd)
    return str(cur.fetchone()[0])

def devname_to_tablename(name):
    """
    Convert a developers name to a table name. This includes mostly
    removing capital letters (SQL is case-insensitive and some developers
    have multiple versions of their names floating around) and special
    characters that are not allowed in SQL table names.
    """
    return name.lower().replace(" ", "_").replace("-", "_").replace("(", "").replace(")", "").replace(".", "").replace("@", "_at_").replace(",", "").replace("?", "").replace("ö", "oe").replace("ä", "ae").replace("ü", "ue").replace("'", "")



def get_commit_field(cur, con, ctable, chash, field):
    sql_cmd = "SELECT {0} FROM {1} WHERE chash == '{2}';".format(field, ctable, chash)
    cur.execute(sql_cmd)
    tmp = cur.fetchone()

    if tmp:
        return tmp[0]
    return None

def check_init_developer(name):
    if name not in developers:
        print("init: {0}".format(name))
        developers[name]['allcommits'] = 0
        developers[name]['commits'] = 0
        developers[name]['sob'] = 0
        developers[name]['ssob'] = 0
        developers[name]['rb'] = 0
        developers[name]['tb'] = 0
        developers[name]['ab'] = 0
        developers[name]['repb'] = 0
        developers[name]['ladd'] = 0
        developers[name]['lrm'] = 0

def handle_commit_tag(cur, con, ctable, chash, tag, author):
    devers = get_commit_field(cur, con, ctable, chash, tag)
    if devers:
        for dever in devers.split(", "):
            check_init_developer(dever)
            developers[dever][tag] += 1

    if tag == "sob": # check for self-sign-off
        if author in devers:
            try:
                developers[dever]["ssob"] += 1
            except:
                developers[dever]["ssob"] = 1

def commit_stats_to_developers(cur, con, ctable, chash):
    author = get_commit_field(cur, con, ctable, chash, "author")
    if not author:
        return 1
    check_init_developer(author)
    handle_commit_tag(cur, con, ctable, chash, "sob", author)
    handle_commit_tag(cur, con, ctable, chash, "rb", author)
    handle_commit_tag(cur, con, ctable, chash, "tb", author)
    handle_commit_tag(cur, con, ctable, chash, "ab", author)
    handle_commit_tag(cur, con, ctable, chash, "repb", author)

    try:
        ladd = int(get_commit_field(cur, con, ctable, chash, "ladd"))
    except:
        ladd = 0

    try:
        developers[author]["ladd"] += ladd
    except:
        developers[author]["ladd"] = ladd

    try:
        lrm = int(get_commit_field(cur, con, ctable, chash, "lrm"))
    except:
        lrm = 0

    try:
        developers[author]["lrm"] += lrm
    except:
        developers[author]["lrm"] = lrm

    try:
        developers[author]["allcommits"] += 1
    except:
        developers[author]["allcommits"] = 1
    if ladd > 0 or lrm > 0:
        try:
            developers[author]["commits"] += 1
        except:
            developers[author]["commits"] = 1

def write_developers_to_db(cur, con, dtable):
    for author in developers:
        score = calculate_score(developers[author]['allcommits'], \
                                developers[author]['commits'], \
                                developers[author]['sob'], \
                                developers[author]['ssob'], \
                                developers[author]['rb'], \
                                developers[author]['tb'], \
                                developers[author]['ab'], \
                                developers[author]['repb'], \
                                developers[author]['ladd'], \
                                developers[author]['lrm'])

        sql_cmd = ("INSERT INTO {0} (name, allcommits, commits, sob, ssob, "
                   "rb, tb, ab, repb, ladd, lrm, score) VALUES('{1}', "
                   "{2}, {3}, {4}, {5}, {6}, {7}, {8}, {9}, {10}, {11}, "
                   "{12});").format(dtable, author.replace("'", "''").replace(",", ""), \
                                   developers[author]['allcommits'], \
                                   developers[author]['commits'], \
                                   developers[author]['sob'], \
                                   developers[author]['ssob'], \
                                   developers[author]['rb'], \
                                   developers[author]['tb'], \
                                   developers[author]['ab'], \
                                   developers[author]['repb'], \
                                   developers[author]['ladd'], \
                                   developers[author]['lrm'], \
                                   score)
        try:
            cur.execute(sql_cmd);
        except lite.IntegrityError:
            print("ERROR: uniqueness property violated for author = '{0}'".format(author))

    con.commit();


def build_developers_db():
    """
    The entry point -- this script builds up the tables for developers
    and their statistics.
    """
    parser = optparse.OptionParser()
    parser.add_option("-d", "--db-name", dest="db_name", type="string", \
                      help=("Name of the database that shall be used."))

    parser.set_defaults(db_name="commits.db")
    opts, args = parser.parse_args()

    ctable = "allcommits"	# commits table
    dtable = "developers"	# developers table
    dfields = ("name TEXT PRIMARY KEY, allcommits INT, commits INT, sob INT, "
               "ssob INT, rb INT, tb INT, ab INT, repb INT, ladd INT, "
               "lrm INT, score INT")
    afields = ("month TEXT PRIMARY KEY, allcommits INT, commits INT, sob INT, "
               "ssob INT, rb INT, tb INT, ab INT, repb INT, ladd INT, "
               "lrm INT, score INT")

    cur, con = connect_to_db(opts.db_name)
    check_and_init_db_table(cur, con, dtable, dfields)

    commits = get_open_commits(cur, con, ctable)
    for chash in commits:
        commit_stats_to_developers(cur, con, ctable, chash)

    write_developers_to_db(cur, con, dtable)

#######################################
if __name__ == '__main__':
    build_developers_db()
