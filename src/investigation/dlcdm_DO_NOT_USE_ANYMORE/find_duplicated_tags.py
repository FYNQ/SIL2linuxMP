import itertools
import sqlite3 as lite
import optparse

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


def fetch_tag_info(cur, con, tag):
    sql_cmd = "SELECT chash, {0} FROM allcommits;".format(tag)
    cur.execute(sql_cmd)
    return cur.fetchall()

def check_tag(cur, con, tag):
    taglist = fetch_tag_info(cur, con, tag)

    for t in taglist:
        #print(t)
        for x, y in itertools.combinations(t[1].split(","), 2):
            #print(x,y)
            if x == y:
                print("{0}: {1} == {2}".format(t[0], x, y))

#######################################
if __name__ == '__main__':

    parser = optparse.OptionParser()

    parser.add_option("-d", "--db-name", dest="db_name", type="string", \
                      help=("Name of the database that shall be used."))

    parser.set_defaults(db_name="commits.db")
    opts, args = parser.parse_args()


    cur, con = connect_to_db(opts.db_name)

#    print("SIGNED-OFF-BY:")
    check_tag(cur, con, "sob")
#    print("ACKED-BY:")
    check_tag(cur, con, "ab")
#    print("REVIEWED-BY:")
    check_tag(cur, con, "rb")
#    print("REPORTED-BY:")
    check_tag(cur, con, "repb")
#    print("TESTED-BY:")
    check_tag(cur, con, "tb")


