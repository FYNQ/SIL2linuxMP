#!/usr/bin/python3

# Build a sqlite database of all the commits

import optparse
import re
import sqlite3 as lite
import subprocess as sp
import collections
import datetime

#subsys_map = collections.defaultdict(list)
subsys_map = {}

# pylint: disable=superfluous-parens, missing-docstring

allcommits = collections.defaultdict(dict)
bugfixtab = collections.defaultdict(dict)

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
                #subsys_map[pair[0].strip()].append(pair[1][:-1].strip())
                subsys_map[pair[1][:-1].strip()] = pair[0].strip()
            except:
                print("ERROR: the subsys definition file has problems! (line nr. {0})".format(linecounter))
            linecounter += 1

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

def init_new_commit(commit, author, email, month):
    try:
        allcommits[commit]["author"] = author.replace("'", "''").replace('"', '').replace(',', '')
        allcommits[commit]["email"] = email.replace("'", "''").replace('"', '').replace(',', '')
        allcommits[commit]["month"] = month
    except:
        print("ERROR: Failed to init new commit: {0}; {1}; {2}".format(commit, author, month))

def update_tag_list(chash, tag, newtag):
    try:
        if tag in allcommits[chash]:
            allcommits[chash][tag] = "{0}, {1}".format(allcommits[chash][tag], newtag.replace("'", "''").replace('"', '').replace(',', ''))
        else:
            allcommits[chash][tag] = newtag.replace("'", "''")
    except:
        print("ERROR: Failed to update new tag: {0}; {1}; {2}".format(chash, tag, newtag))

def process_commit(line, cur_author, cur_date):
    tmp = line.split(";")
    if not len(tmp) >= 3:
        print("a weird commit: {0}".format(line))
        return True, cur_commit, cur_author, cur_date
    else:
        cur_commit = tmp[0].split(" ")[1].strip()
        cur_author = tmp[1].strip().replace('"', '').replace(',', '')
        cur_email = tmp[2].strip()
        tmp_date = tmp[3].strip().split("-")
        # only year and month are relevant!
        cur_date = "{0}/{1}".format(tmp_date[1], tmp_date[0])
        init_new_commit(cur_commit, cur_author, cur_email, cur_date)
        return False, cur_commit, cur_author, cur_email, cur_date

def process_tag(cur, con, tablename, line, cur_commit, tag_abbr):
    if tag_abbr == "rb":
        tmp = "{0}".format(re.split(r'[Rr][Ee][Vv][Ii][Ee][Ww][Ee][Dd][-]*[Bb][Yy]: ', line)[1].strip().replace('"','').replace(',','').split(" <")[0])
    elif tag_abbr == "repb":
        tmp = "{0}".format(re.split(r'[Rr][Ee][Pp][Oo][Rr][Tt][Ee][Dd][-]*[Bb][Yy]: ', line)[1].strip().replace('"','').replace(',','').split(" <")[0])
    elif tag_abbr == "sob":
        tmp = "{0}".format(re.split(r'[Ss][Ii][Gg][Nn][Ee][Dd][-]*[Oo][Ff]*[-]*[Bb][Yy]: ', line)[1].strip().replace('"','').replace(',','').split(" <")[0])
    elif tag_abbr == "ab":
        tmp = "{0}".format(re.split(r'[AA][Cc][Kk][Ee][Dd][-]*[Bb][Yy]: ', line)[1].strip().replace('"','').replace(',','').split(" <")[0])
    elif tag_abbr == "tb":
        tmp = "{0}".format(re.split(r'[Tt][Ee][Ss][Tt][Ee][Dd][-]*[Bb][Yy]: ', line)[1].strip().replace('"','').replace(',','').split(" <")[0])
    else:
        print("Unkown Tag!")

    update_tag_list(cur_commit, tag_abbr, tmp)

def process_lchange(cur, con, tablename, line, commit_hash):
    changes = line.split(",")
    for change in changes:
        if re.search("insertion", change):
            if "ladd" in allcommits[commit_hash]:
                allcommits[commit_hash]["ladd"] += int(change.strip().split(" ")[0])
            else:
                allcommits[commit_hash]["ladd"] = int(change.strip().split(" ")[0])
        if re.search("deletion", change):
            if "lrm" in allcommits[commit_hash]:
                allcommits[commit_hash]["lrm"] += int(change.strip().split(" ")[0])
            else:
                allcommits[commit_hash]["lrm"] = int(change.strip().split(" ")[0])

def process_fixes(line, cur_commit, fixcount):
    fix_line = line.split(" ")

    if len(fix_line) < 2:
        print("ERROR: failed to get intro hash from '{0}'".format(fix_line))
        return

    if fix_line[1] == "commit" or fix_line[1] == "Commit" \
       or fix_line[1] == "Fixes:" or fix_line[1] == "fixes:":
        try:
            fix_hash = fix_line[2]
        except:
            print("INFO: No hash for Fixes: tag found")
    else:
        fix_hash = fix_line[1]

    try:
        intro_hash = sp.getoutput('git log {0} --format="%H" -1'.format(fix_hash.split("(")[0]))
    except:
        print("ERROR: failed to get intro hash from '{0}'".format(fix_line))
        intro_hash = "nopresent:HASH"

#    if not re.search("[0-9a-f]{40}", intro_hash):
#        intro_hash = "nopresent:HASH"

    bugfixtab[fixcount]["intro"] = intro_hash.replace("'", "")
    bugfixtab[fixcount]["fixed"] = cur_commit

def store_run_config(cur, con, config_item, config_value):

    check_and_init_db_table(cur, con, "runconfig", "confname TEXT PRIMARY KEY, val TEXT")

    try:
        sql_cmd = ("INSERT INTO runconfig (confname, val) VALUES "
                   "('{0}', '{1}');").format(config_item, config_value)
        cur.execute(sql_cmd)
        con.commit()
    except:
        sql_cmd = ("SELECT val FROM runconfig WHERE "
                   "confname =='{0}'").format(config_item)
        cur.execute(sql_cmd)
        tmp = cur.fetchone()
        if config_item == "git_params":
            if config_value != str(tmp[0]):
                print("Rerun with different parameters!")
                if not forced:
                    print("Using different parameters can mess up your database.")
                    print("If you still want to do this, retry using the -f flag!")
                    return True
        elif config_item == "from_hash" or config_item == "to_hash":
            sql_cmd = "UPDATE runconfig SET val='{0}' WHERE confname =='{1}';".format(config_value, config_item)
            cur.execute(sql_cmd)
            con.commit()

    return False

def fetch_run_config(cur, con, config_item):
    sql_cmd = ("SELECT val FROM runconfig WHERE "
               "confname =='{0}'").format(config_item)
    cur.execute(sql_cmd)
    return str(cur.fetchone()[0])

def get_tag_content(commit, tag):
        if tag in allcommits[commit]:
            return allcommits[commit][tag]
        else:
            if tag == "ladd" or tag == "lrm":
                return 0
            else:
                return ""

def write_commits_to_db(cur, con, tablename):
    for commit in allcommits:
        author = allcommits[commit]["author"]
        month = allcommits[commit]["month"]
        email = allcommits[commit]["email"]

        rb = get_tag_content(commit, "rb")
        sob = get_tag_content(commit, "sob")
        tb = get_tag_content(commit, "tb")
        ab = get_tag_content(commit, "ab")
        repb = get_tag_content(commit, "repb")
        ladd = get_tag_content(commit, "ladd")
        lrm = get_tag_content(commit, "lrm")
        subsys = ", ".join(get_tag_content(commit, "subsys"))

        sql_cmd = ("INSERT INTO {0} (chash, author, email, month, sob, rb, ab, tb, repb, ladd, lrm, subsys) VALUES('{1}', "
                   "'{2}', '{3}', '{4}', '{5}', '{6}', '{7}', '{8}', '{9}', {10}, {11}, '{12}');").format(tablename, commit,
                   author, email, month, sob, rb, ab, tb, repb, ladd, lrm, subsys)

        cur.execute(sql_cmd);
    con.commit();

def write_bugfixes_to_db(cur, con, ftable):
    for fix in bugfixtab:
        commit_time = sp.getoutput('git log --format="%ct" -1 {0}'.format(bugfixtab[fix]["intro"]))
        try:
            fix_time = sp.getoutput('git log --format="%ct" -1 {0}'.format(bugfixtab[fix]["fixed"]))
            fixduration_sec = int(fix_time) - int(commit_time)
        except:
            fixduration_sec = 0

        try:
            fixduration_str = str(datetime.timedelta(seconds = fixduration_sec))
#            print("{0} ({1}) fixes {2} ({3}) -- {4}".format(fix, fix_time, bugfixtab[fix]["intro"], commit_time, fixduration_str))
        except:
            print("ERROR with fix: {0}".format(hash))

        try:
            sql_cmd = ("INSERT INTO {0} (fixid, hashbugfix, hashbugintro, dtfix) VALUES({1}, "
                       "'{2}', '{3}', {4});").format(ftable, fix, bugfixtab[fix]["fixed"], bugfixtab[fix]["intro"], fixduration_sec)
            cur.execute(sql_cmd);
        except:
            print("ERROR: SQL insert failed: {0}".format(sql_cmd))

    con.commit();


def build_commits_db():

    parser = optparse.OptionParser()

    parser.add_option("-g", "--git-params", dest="git_params", type="string", \
                      help=("Additional Parameters for GIT."))
    parser.add_option("-d", "--db-name", dest="db_name", type="string", \
                      help=("Name of the database that shall be used."))
    parser.add_option("-s", "--subsys-file", dest="subsys_file", type="string", \
                      help=("File containing the subsystem descriptions."))
    parser.add_option("-f", "--forced", action="store_true", dest="forced")

    parser.set_defaults(git_params="")
    parser.set_defaults(db_name="commits.db")
    parser.set_defaults(subsys_file="")
    parser.set_defaults(forced=False)
    opts, args = parser.parse_args()

    ctable = "allcommits"
    fields = ("chash TEXT PRIMARY KEY, author TEXT, email TEXT, month TEXT, sob TEXT, "
              "rb TEXT, ab TEXT, tb TEXT, repb TEXT, ladd INT, lrm INT, subsys TEXT")
    ftable = "bugtimetofix"     # info on Fixes: tags
    ffields = "fixid  INTEGER PRIMARY KEY, hashbugfix TEXT, hashbugintro TEXT, dtfix STRFTIME"

    cur_db, con_db = connect_to_db(opts.db_name)

    abort = store_run_config(cur_db, con_db, "git_params", opts.git_params)
    if not abort:

        ret = check_and_init_db_table(cur_db, con_db, ctable, fields)
        if ret: #initial run -- ctable did not exist before
            from_hash = sp.getoutput('git log {0} --format="%H" | tail -1'.format(opts.git_params))
            to_hash = sp.getoutput('git log {0} --format="%H" | head -1'.format(opts.git_params))
        else:
            old_to_hash = fetch_run_config(cur_db, con_db, "to_hash")
            old_from_hash = fetch_run_config(cur_db, con_db, "from_hash")
            print("OLD from: {0}, to: {1}".format(old_from_hash, old_to_hash))
            if old_from_hash == "INVALIDATED":
                from_hash = sp.getoutput('git log --format="%H" -1 {0}~1'.format(old_to_hash))
            else:
                from_hash = sp.getoutput('git log --max-parents=0 --format="%H"')
            to_hash = sp.getoutput('git log --format="%H" -1 HEAD')

        check_and_init_db_table(cur_db, con_db, ftable, ffields)

        print(from_hash)
        store_run_config(cur_db, con_db, "from_hash", from_hash)
        store_run_config(cur_db, con_db, "to_hash", to_hash)
        skipcount = 0

        cur_commit = ""
        cur_author = ""
        cur_date = ""

        commit_hashes = sp.getoutput('git log --format="%H" {0}'.format(opts.git_params)).split()

        ccount = 0
        fixcount = 0
        for chash in commit_hashes:
            dirs = []
            changed_subsys = set()
            ccount += 1;
            print("changesets handled: {0}/{1}".format(ccount, len(commit_hashes)), end="\r" )
            sql_cmd = ("SELECT chash FROM {0} WHERE "
                       "chash =='{1}'").format(ctable, chash)
            cur_db.execute(sql_cmd)
            tmp = cur_db.fetchone()
            if not tmp:
#                print("NEW COMMIT: {0}".format(chash))

                try:
                    commit_content = sp.getoutput('git log --date=short --shortstat --dirstat -M --pretty=format:"commit %H; %an; %ae; %ad %n%B" -1 {0}'.format(chash))
                    lines = commit_content.split('\n')
                    skip = False
                    skip, cur_commit, \
                    cur_author, cur_email, cur_date = process_commit(lines[0], \
                                                          cur_author, cur_date)

                    for line in lines[1:]:
                        if line:
                            if re.search("\A[Ss][Ii][Gg][Nn][Ee][Dd][-]*[Oo][Ff]*[-]*[Bb][Yy]: ", line.strip()) and not skip:
                                process_tag(cur_db, con_db, ctable, line, cur_commit, "sob")
                            if re.search("\A[Rr][Ee][Vv][Ii][Ee][Ww][Ee][Dd][-]*[Bb][Yy]: ", line.strip()) and not skip:
                                process_tag(cur_db, con_db, ctable, line, cur_commit, "rb")
                            if re.search("\A[Rr][Ee][Pp][Oo][Rr][Tt][Ee][Dd][-]*[Bb][Yy]: ", line.strip()) and not skip:
                                process_tag(cur_db, con_db, ctable, line, cur_commit, "repb")
                            if re.search("\A[Tt][Ee][Ss][Tt][Ee][Dd][-]*[Bb][Yy]: ", line.strip()) and not skip:
                                process_tag(cur_db, con_db, ctable, line, cur_commit, "tb")
                            if re.search("\A[AA][Cc][Kk][Ee][Dd][-]*[Bb][Yy]: ", line.strip()) and not skip:
                                process_tag(cur_db, con_db, ctable, line, cur_commit, "ab")
                            if re.search("file[s]* changed, ", line.strip()) and not skip:
                                process_lchange(cur_db, con_db, ctable, line, cur_commit)
                            if re.search("\A[0-9]*.[0-9]%\s", line.strip()):
                                try:
                                    dirs.append(line.split("% ")[1])
                                except:
                                    print("Unable to append dir: {0}".format(line))
                            if re.search("\A[Ff][Ii][Xx][Ee][Ss]:", line.strip()) and not skip:
                                fixcount += 1
                                process_fixes(line, cur_commit, fixcount)

                    if opts.subsys_file:
                        read_config_file(opts.subsys_file)
                        for directory in dirs:
                            for subsys in subsys_map:
                                if "{0}".format(subsys) in directory:
                                    changed_subsys.add(subsys_map[subsys])

                    allcommits[cur_commit]["subsys"] = changed_subsys
 
                except ValueError as err:
                    print(err)
                    continue
                except EOFError:
                    break

            else:
                skipcount += 1

    else:
        print("Aborting ...")
        return

    print("Skipped {0} commits, that already were in the database!".format(skipcount))
    #print(allcommits)
    write_commits_to_db(cur_db, con_db, ctable)
    write_bugfixes_to_db(cur_db, con_db, ftable)

#######################################
if __name__ == '__main__':
    build_commits_db()
