#!/usr/bin/env python3

import os, sys
import sqlite3
import re
from subprocess import Popen, PIPE

def readMaintainers(rootDir):

    maintainers = {}
    
    with open(rootDir + 'MAINTAINERS', encoding="utf-8") as f:
        lines = f.readlines()
        for i in range(-1, len(lines)):
            if lines[i].strip().startswith('--------'):
                lines = lines[i+1:]
                break

        for line in lines:
            if line.isspace():
                continue           

            elif not line.split()[0].endswith(':'):
                subsystem = line.strip()
                maintainers[subsystem] = {}
            else:
                e = line.split(':', 1)
                if e[0] in maintainers[subsystem]:
                    maintainers[subsystem][e[0]].append(e[1].strip())
                else:
                    maintainers[subsystem][e[0]] = [e[1].strip()]

    return (maintainers, rootDir)


def createDatabase(maintainers, rootDir):

    conn = sqlite3.connect("maintainers.db")
    c = conn.cursor()

    c.execute('CREATE TABLE IF NOT EXISTS maintainer_email \
                              (id INTEGER PRIMARY KEY AUTOINCREMENT, \
                               name TEXT NOT NULL, \
                               role CHAR(1) NOT NULL, \
                               email TEXT NOT NULL, \
                               UNIQUE(name, role, email) \
                              )')
    c.execute('CREATE TABLE IF NOT EXISTS subsystems \
                              (id INTEGER PRIMARY KEY AUTOINCREMENT, \
                               subsystem TEXT NOT NULL, \
                               UNIQUE(subsystem) \
                              )')
    c.execute('CREATE TABLE IF NOT EXISTS files_subsystem \
                              (id INTEGER PRIMARY KEY AUTOINCREMENT, \
                               files TEXT NOT NULL, \
                               label CHAR(1) NOT NULL, \
                               subsystem_id INT, \
                               FOREIGN KEY(subsystem_id) REFERENCES subsystem(id), \
                               UNIQUE(files, subsystem_id) \
                              )')
    c.execute('CREATE TABLE IF NOT EXISTS maintainer_subsystem \
                              (id INTEGER PRIMARY KEY AUTOINCREMENT, \
                               maintainer_id INT, \
                               subsystem_id INT, \
                               FOREIGN KEY(maintainer_id) REFERENCES maintainer_email(id), \
                               FOREIGN KEY(subsystem_id) REFERENCES subsystem(id), \
                               UNIQUE(maintainer_id, subsystem_id) \
                              )')

    for subsystem, entries in maintainers.items():

        c.execute('SELECT COUNT(*) FROM subsystems WHERE subsystem = \"%s\"' % (subsystem.replace('\"', '')))
        if c.fetchone()[0] == 0:
            c.execute('INSERT INTO subsystems(subsystem) VALUES(\"%s\")' % (subsystem.replace('\"', '')))

        for label, items in entries.items():
            if label in 'SLWTQK':
                continue

            elif label in 'FNX':
                c.execute('SELECT id FROM subsystems WHERE subsystem = \"%s\"' % (subsystem.replace('\"', '')))
                subsystem_id = c.fetchone()[0]

                for v in items:
                    v = v.replace('?', '.').replace('*', '.*')
                    c.execute('SELECT COUNT(*) FROM files_subsystem WHERE files = \"%s\" AND label = \"%c\" AND subsystem_id = %d' % (v, label, subsystem_id))
                    if c.fetchone()[0] == 0:
                        c.execute('INSERT INTO files_subsystem(files, label, subsystem_id) VALUES(\"%s\", \"%c\", %d)' % (v, label, subsystem_id))

            elif label in 'MR':
                for v in items:
                    v = v.split('<')
                    if len(v) == 1:
                        continue

                    name = v[0].strip().replace('\"', '')
                    email = v[-1][:-1]

                    c.execute('SELECT COUNT(*) FROM maintainer_email WHERE name = \"%s\" AND role = \"%c\" AND email = \"%s\"' % (name, label, email))
                    if c.fetchone()[0] == 0:
                        c.execute('INSERT INTO maintainer_email(name, role, email) VALUES(\"%s\", \"%c\", \"%s\")' % (name, label, email))

                    c.execute('SELECT id FROM maintainer_email WHERE name = \"%s\" AND role = \"%c\" AND email = \"%s\"' % (name, label, email))
                    maintainer_id = c.fetchone()[0]
                    
                    c.execute('SELECT id FROM subsystems WHERE subsystem = \"%s\"' % (subsystem.replace('\"', '')))
                    subsystem_id = c.fetchone()[0]

                    c.execute('SELECT COUNT(*) FROM maintainer_subsystem WHERE maintainer_id = %d AND subsystem_id = %d' % (maintainer_id, subsystem_id))
                    if c.fetchone()[0] == 0:
                        c.execute('INSERT INTO maintainer_subsystem(maintainer_id, subsystem_id) VALUES(%d, %d)' % (maintainer_id, subsystem_id))


    createFileList(c, rootDir)

    conn.commit()
    conn.close()


def createFileList(c, rootDir):

    c.execute('CREATE TABLE IF NOT EXISTS filelist \
                              (id INTEGER PRIMARY KEY AUTOINCREMENT, \
                               file TEXT NOT NULL, \
                               subsystem_id INT NOT NULL, \
                               FOREIGN KEY(subsystem_id) REFERENCES subsystem(id), \
                               UNIQUE(file) \
                              )')

    filelist = [f.decode(encoding='UTF-8').split(rootDir)[-1] for f in Popen(['find', rootDir, '-name', '*'], stdout=PIPE).communicate()[0].split()]
        
    c.execute('SELECT MAX(subsystem_id) FROM files_subsystem')
    max_id = c.fetchone()[0]
    for i in range(1, max_id + 1):
        c.execute('SELECT files FROM files_subsystem WHERE subsystem_id = %d AND label in (\"F\", \"N\")' % (i))
        iFiles = c.fetchall()
        iFileSet = set()
        for iFile in iFiles:
            p = re.compile(iFile[0])
            iFileSet = iFileSet.union(set([f for f in filelist if p.search(f)]))

        c.execute('SELECT files FROM files_subsystem WHERE subsystem_id = %d AND label = \"X\"' % (i))
        xFiles = c.fetchall()
        xFileSet = set()
        for xFile in xFiles:
            p = re.compile(xFile[0])
            xFileSet = xFileSet.union(set([f for f in filelist if p.search(f)]))

        for f in iFileSet.difference(xFileSet):
            c.execute('SELECT subsystem_id FROM filelist WHERE file = \"%s\"' % f)
            ret = c.fetchone()
            if ret == None:
                c.execute('INSERT INTO filelist(file, subsystem_id) VALUES(\"%s\", %d)' % (f, i))
            else:
                candidateA = findRegExp(f, ret[0], c)
                candidateB = findRegExp(f, i, c)

                if candidateA[1] == 'F':
                    if (candidateB[1] == 'F' and len(candidateA[0]) < len(candidateB[0])) or candidateA[0] == 'N':
                        c.execute('UPDATE filelist SET subsystem_id = %d WHERE file = \"%s\"' % (i, f))


def findRegExp(filename, subsystem_id, cur):

    cur.execute('SELECT files, label FROM files_subsystem WHERE subsystem_id = %d AND label in (\"F\", \"N\")' % subsystem_id)
    candidates = [(v[0], v[1]) for v in cur.fetchall() if re.compile(v[0]).search(filename)]

    if 1 == len(candidates):
        return candidates[0]
    elif 1 < len(candidates):
        candidateN = [v for v in candidates if v[1] == 'N']
        if 1 < len(candidateN):
            shortest = candidateN[0]
            for v in candidateN[1:]:
                if len(v[0]) < len(shortest[0]):
                    shortest = v
            return v
        elif 1 == len(candidateN):
            return candidateN[0]
        else:
            longest = candidates[0]
            for v in candidates[1:]:
                if len(longest[0]) < len(v[0]):
                    longest = v
            return v


def getMaintainersBySubsystem(subsystem, cur = None, role = 'M'):

    (conn, cur) = checkCursor(cur)
    cur.execute('SELECT maintainer_id FROM maintainer_subsystem WHERE subsystem_id in %s' % str(getSubsystemID(subsystem, cur)).replace(',)', ')'))

    ret = getMaintainerName(str(tuple([v[0] for v in cur.fetchall()])).replace(',)', ')'), cur, role)

    if conn:
        conn.close()

    return ret


def getSubsystemsByMaintainer(maintainer, cur = None, role = 'M'):

    (conn, cur) = checkCursor(cur)
    cur.execute('SELECT subsystem_id FROM maintainer_subsystem WHERE maintainer_id in %s' % str(getMaintainerID(maintainer, cur, role)).replace(',)', ')'))

    ret = getSubsystemName(str(tuple([v[0] for v in cur.fetchall()])).replace(',)', ')'), cur)

    if conn:
        conn.close()

    return ret


def getReviewersBySubsystem(subsystem, cur = None):
    return getMaintainersBySubsystem(subsystem, cur, 'R')


def getSubsystemsByReviewer(reviewer, cur = None):
    return getSubsystemsByMaintainer(reviewer, cur, 'R')


def getFilesBySubsystem(subsystem, cur = None):

    (conn, cur) = checkCursor(cur)
    cur.execute('SELECT file FROM filelist WHERE subsystem_id in %s' % str(getSubsystemID(subsystem, cur)).replace(',)', ')'))
    ret = [v[0] for v in cur.fetchall()]

    if conn:
        conn.close()

    return tuple(ret)


def getSubsystemByFile(filename, cur = None):

    (conn, cur) = checkCursor(cur)
    cur.execute('SELECT subsystem_id FROM filelist WHERE file is \"%s\"' % (filename))
    ret = cur.fetchall()
#    if 0 == len(ret):
#        cur.execute('SELECT subsystem_id FROM filelist WHERE file like \"%%%s%%\"' % (filename))
#        ret = cur.fetchall()

    ret = [v[0] for v in ret]

    cur.execute('SELECT subsystem FROM subsystems WHERE id in %s' % str(tuple(set(ret))).replace(',)', ')'))
    ret = [v[0] for v in cur.fetchall()]

    if conn:
        conn.close()

    return tuple(ret)


def getMaintainersByFile(filename, cur = None, role = 'M'):

    (conn, cur) = checkCursor(cur)
    maintainers = getMaintainersBySubsystem(getSubsystemByFile(filename, cur), cur, role)

    if conn:
        conn.close()

    return tuple(maintainers)


def getReviewersByFile(filename, cur = None):
    return getMaintainersByFile(filename, cur, 'R')


def getFilesByMaintainer(name, cur = None):

    files = set()

    (conn, cur) = checkCursor(cur)
    for subsystem in getSubsystemsByMaintainer(name, cur):
        for f in getFilesBySubsystem(subsystem, cur):
            files.add(f)

    if conn:
        conn.close()

    return tuple(files)


def getFilesByReviewer(name, cur = None):

    files = set()

    (conn, cur) = checkCursor(cur)
    for subsystem in getSubsystemsByReviewer(name, cur):
        for f in getFilesBySubsystem(subsystem, cur):
            files.add(f)

    if conn:
        conn.close()

    return tuple(files)


def getColleagues(name, cur = None):

    colleagues = set()

    (conn, cur) = checkCursor(cur)
    for subsystem in set(getSubsystemsByMaintainer(name, cur)).union(set(getSubsystemsByReviewer(name, cur))):
        for maintainer in set(getMaintainersBySubsystem(subsystem, cur)).union(set(getReviewersBySubsystem(subsystem, cur))):
            if maintainer != name:
                colleagues.add(maintainer)

    if conn:
        conn.close()

    return tuple(colleagues)


def getMaintainerName(mid, cur = None, role = 'M'):

    (conn, cur) = checkCursor(cur)
    cur.execute('SELECT name FROM maintainer_email WHERE id in %s AND role = \"%c\"' % (mid, role))
    ret = [v[0] for v in cur.fetchall()]

    if conn:
        conn.close()

    return tuple(ret)


def getMaintainerID(maintainer, cur = None, role = 'M'):

    (conn, cur) = checkCursor(cur)
    cur.execute('SELECT id FROM maintainer_email WHERE name = \"%s\" AND role = \"%c\"' % (maintainer, role))
    ret = [v[0] for v in cur.fetchall()]

    if conn:
        conn.close()

    return tuple(ret)


def getSubsystemName(sid, cur = None):
   
    (conn, cur) = checkCursor(cur)
    cur.execute('SELECT subsystem FROM subsystems WHERE id in %s' % (sid))
    ret = [v[0] for v in cur.fetchall()]

    if conn:
        conn.close()

    return tuple(ret)


def getSubsystemID(subsystem, cur = None):
   
    (conn, cur) = checkCursor(cur)
    cur.execute('SELECT id FROM subsystems WHERE subsystem = \"%s\"' % (subsystem))
    ret = [v[0] for v in cur.fetchall()]

    if conn:
        conn.close()

    return tuple(ret)


def getEmailIDByMaintainer(name, cur = None):

    (conn, cur) = checkCursor(cur)
    cur.execute('SELECT email FROM maintainer_email WHERE name = \"%s\"' % (name))
    ret = [v[0] for v in cur.fetchall()]

    if conn:
        conn.close()

    return tuple(ret)


def getNameByEmailID(email, cur = None):

    (conn, cur) = checkCursor(cur)
    cur.execute('SELECT name FROM maintainer_email WHERE email = \"%s\"' % (email))
    ret = [v[0] for v in cur.fetchall()]

    if conn:
        conn.close()

    return tuple(ret)


def checkCursor(cur):

    conn = None
    if cur == None:
        conn = sqlite3.connect("maintainers.db")
        cur = conn.cursor()

    return (conn, cur)


if __name__=="__main__":

    if len(sys.argv) == 1 or '-h' in sys.argv or '--help' in sys.argv:
        print('This script creates database of the Linux kernel maintainers.\nusage:')
        print(' $ python build_kernel_maintainer_db.py <path to the kernel root directory>')
        print('\nOn success, a SQLite3 database \"maintainers.db\" will be created.')
        exit(0)

    rootDir = sys.argv[1] + ('' if sys.argv[1].endswith('/') else '/')

    if os.path.exists(rootDir + 'MAINTAINERS'):
        print('creating SQLite3 database from the kernel source tree and MAINTAINERS ...')
        createDatabase(*readMaintainers(rootDir))
        print('\"maintainer.db\" has been successfully created.')
    else:
        print('\"' + rootDir + '\" seems not a kernel directory!')
        exit(1)
