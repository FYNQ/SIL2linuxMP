#!/usr/bin/env python3

from subprocess import Popen, PIPE
import os
import csv

targetMeta = 'meta-ti'

def getItems(items, labels):

    csvItems = []
    for label in labels:
        csvItems.append(items[label] if label in items else '')

    return csvItems


def gitActivityStat(pkgname, gitPath):

    spans = ('1 week ago', '2 weeks ago', '1 month ago', '3 months ago', '6 months ago', '1 year ago', '2 years ago', '5 years ago', '10 years ago', '40 years ago')

    f = open(pkgname + '_git_activity_stat.csv', 'w')
    writer = csv.writer(f, lineterminator='\n')

    ret = []

    stdout = Popen(['git', '--git-dir=' + gitPath, 'log', '-1', '--date=short'], stdout=PIPE).communicate()[0]
    for line in stdout.split(b'\n'):
        if line.startswith(b'Date:'):
            msg = ['last commit', line.split(b'Date:')[-1].decode('utf-8').strip()]
            ret.append(msg[1])
            print([pkgname + ' '] + msg)
            writer.writerow(msg)
            break

    msg = ['time span', 'commits', 'lines changed', 'committers involved', 'files changed']
    writer.writerow(msg)
    print(msg)

    for span in spans:

        stdout = Popen(['git', '--git-dir=' + gitPath, 'log', '--stat', '--since', span], stdout=PIPE).communicate()[0]

        authors = set()
        files = set()
        commitCount = 0
        lineCount = 0

        for line in stdout.split(b'\n'):

            if line.startswith(b'Author:') and line.endswith(b'>'):
                authors.add(line.split(b'<')[-1].split(b'>')[0])
                commitCount = commitCount + 1

            elif 2 < len(line.split()) and line.endswith(b'>'):
                if line.split()[0].endswith(b':'):
                    coauthor = line.split(b'<')[-1].split(b'>')[0]
                    if b'@' in coauthor:
                        authors.add(coauthor)

            elif len(line.split()) == 4:
                lines = line.split()
                if lines[1] == b'|' and lines[2].isdigit() and (b'+' in lines[3] or b'-' in lines[3]):

                    files.add(lines[0])
                    lineCount = lineCount + int(lines[2])

    
        result = [span.split(' ago')[0], commitCount, lineCount, len(authors), len(files)]
        writer.writerow(result)
        print(result)

        if '40 years' in span:
            ret = ret + [commitCount, lineCount, len(authors), len(files)]

    f.close()
    return ret



if __name__=="__main__":


    stdout = Popen(['find', '../' + targetMeta, '-name', '*bb'], stdout=PIPE).communicate()[0].decode("utf-8").split('\n')
    labels = ('SUMMARY', 'DESCRIPTION', 'HOMEPAGE', 'AUTHOR', 'SRC_URI', 'LICENSE', 'SECTION', 'Last Commit Date', 'commits', 'lines changed', 'committers', 'files')

    f = open(targetMeta + '_Package_Info.csv', 'w')
    writer = csv.writer(f, lineterminator='\n')
    writer.writerow(['PKG NAME'] + list(labels))

    pkginfo = {}

    for line in stdout:

        pkgname = line.split('/')[-1].split('.bb')[0].split('_')[0]
        env = Popen(['bitbake', '-e', pkgname], stdout=PIPE).communicate()[0].decode("utf-8").split('\n')

        pkginfo[pkgname] = {}
        gitDir = ''

        for v in env:
            for label in labels:
                if v.startswith(label + '=\"'):
                    pkginfo[pkgname][label] = v.split(label + '=\"')[1].replace('\"', '').replace(',', ' ')

            if v.startswith('GITDIR=\"'):
                gitDir = v.split('GITDIR=\"')[1].replace('\"', '/')

        if 'SRC_URI' in pkginfo[pkgname] and pkginfo[pkgname]['SRC_URI'].startswith('git://'):
            path = pkginfo[pkgname]['SRC_URI'].split('git://')[1]
            if '.git' in path:
                path = path.split('.git')[0].replace('/', '.') + '.git'
                os.system('bitbake -c fetch ' + pkgname)
                stat = gitActivityStat(pkgname, gitDir + path)
        else:
            stat = []

        writer.writerow([pkgname] + getItems(pkginfo[pkgname], labels[:7]) + stat)

    f.close()
