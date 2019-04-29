#!/usr/bin/env python3

"""
usage: analyzeDeveloperNetwork.py [-h] [-v] since until stepmonth

This script will generate developer relationship network image(.png) and
compute related small-world network properties in the output
"SmallWorldProperties.csv". Also, it generates DeveloperScores csv sheets,
where the contributed developers are listed based on number of connections of
other developers. This script is to be called under the interested git
repository. Please be sure that the given time window matches with existence
git logs.

example:
$ cd <your git repository>
$ python3 analyzeDeveloperNetwork.py 2015-01-01 2016-10-01 6
  # -> analysis will be performed against git log (since, until) = {(2015-01-01, 2015-07-01), (2015-07-01, 2016-01-01), (2016-01-01, 2016-07-01), (2016-07-01, 2017-01-01)} 
$ python3 analyzeDeveloperNetwork.py 2015-01-01 2016-10-01 6 -v
  # -> with '-v' option, the graph image(.png) of the developer network will also be generated (provided that the graph size is small enough).

positional arguments:
  since            starting date in git log analysis (yyyy-mm-dd)
  until            end date in git log analysis (yyyy-mm-dd)
  stepmonth        time window for analysis in month

optional arguments:
  -h, --help       show this help message and exit
  -v, --visualize  enable developer network graph image generation. Note that
                   it hangs if there are too many(<100) developer node in one
                   graph. False in default.
"""

from subprocess import Popen, PIPE
import networkx as nx
import pygraphviz as pgv
import csv
import argparse

# the argument is author -> file -> modified line count, and file -> author map (dictionary of dictionary)
def createGraph(author2files, file2authors):

    # networkx graph instance
    graph = nx.Graph()
    for f, authors in file2authors.items():
        for a1 in authors:
            # create the node for the author
            graph.add_node(a1.decode("utf-8"))
            for a2 in authors:
                if not a1 == a2:
                    # and link the edge between the two author
#                    graph.add_edge(a1.decode("utf-8"), a2.decode("utf-8"), weight = author2files[a1][f] + author2files[a2][f])
                    graph.add_edge(a1.decode("utf-8"), a2.decode("utf-8"))

    return graph


# draw developer graph image, and compute small-world properties
def extractNetworkProperties(graph, date, visualize = False):

    # compute small-world properties
    # number of developers
    nodes = graph.number_of_nodes()
    if nodes == 0:
        return "empty graph!!"
    else:
        print('computing ' + str(nodes) + ' developer node ...')
        if visualize and 100 < nodes:            
            print('It might hang while generating developer network graph image if there are too many nodes! Consider disabling -v option or shorten analysis timewindow.')

    scoreDevelopers(graph, date)

    # generate graph image file
    if visualize:
#        nx.draw_networkx_edge_labels(graph, pos = nx.spring_layout(graph))
        nx.nx_agraph.to_agraph(graph).draw(date + '.png', prog='circo')
#       nx.nx_agraph.to_agraph(graph).draw('file2.pdf',prog='fdp')
#       nx.nx_agraph.to_agraph(graph).draw('file4.pdf',prog='osage')
#       nx.nx_agraph.to_agraph(graph).draw('file5.pdf',prog='patchwork')
#       nx.nx_agraph.to_agraph(graph).draw('file6.pdf',prog='neato')
#       nx.nx_agraph.to_agraph(graph).draw('file7.pdf',prog='dot')
    

    # average number of connections of each developer
    averageDegree = sum([e[1] for e in list(nx.degree(graph))]) / nodes
    # clustering coefficient
    clusterizationCoefficient = nx.average_clustering(graph)

    # compute average shortest distance between two developers
    subgraph = nx.connected_component_subgraphs(graph)
    pathLength = 0
    n = 0
    subCount = 0
    for g in subgraph:
        subCount = subCount + 1
        if 1 < g.number_of_nodes():
            pathLength = pathLength + nx.average_shortest_path_length(g)
            n = n + 1
    if 0 < n:
        pathLength = pathLength / n

    # return the small-world properties
    return (nodes, averageDegree, pathLength, clusterizationCoefficient, subCount - n, subCount)


def increment(d, mStep = 0, dStep = 0):

    date = d.split('-')
    d = int(date[2]) + dStep
    m = int(date[1]) + mStep
    y = int(date[0])
    while 12 < m:
        y = y + 1
        m = m - 12

#    return str(y) + ('-' if 9 < m else '-0') + str(m) + '-01'
    return str(y) + ('-' if 9 < m else '-0') + str(m) + ('-' if 9 < d else '-0') + str(d)


# look for Author from git log, then map files that he/she touches
def extractAuthorsActivities(since, until):

    print('processing git log since ' + since + ' until ' + until + ' ...')
    stdout = Popen(['git', 'log', '--stat', '--since', since, '--until', until], stdout=PIPE).communicate()[0]
#    stdout = open('log', encoding="utf-8")

    author2files = {}
    file2authors = {}
    for line in stdout.split(b'\n'):
#        if not type(line) == str:
#            continue
#        print(line + str(len(line.split())).encode())

        # resister Author
        if line.startswith(b'Author:') and line.endswith(b'>'):
#            author = line.split('Author: ')[-1].split(' <')[0]
            author = line.split(b'<')[-1].split(b'>')[0]
            authorSet = set([author])
            if not author in author2files:
                author2files[author] = {}

        # resister co-authors in the same author set
        # who are credited as Reviewed-by, Signed-off-by, Acked-by, Tested-by etc...
        elif 2 < len(line.split()) and line.endswith(b'>'):
            if line.split()[0].endswith(b':'):
                coauthor = line.split(b'<')[-1].split(b'>')[0]
                if b'@' in coauthor:
#                    print(authorSet)
#                    print(coauthor)
                    authorSet.add(coauthor)
                    if not coauthor in author2files:
                        author2files[coauthor] = {}

        # extract files that the authors have touched
        elif len(line.split()) == 4:
            lines = line.split()
            if lines[1] == b'|' and lines[2].isdigit() and (b'+' in lines[3] or b'-' in lines[3]):

                # resister file against the related authors
                if not lines[0] in file2authors:
                    file2authors[lines[0]] = authorSet
                else:
                    file2authors[lines[0]] = file2authors[lines[0]].union(authorSet)

                # correlate authors for each edited file
                for author in authorSet:
#                    print(lines[0])
#                    print(authorSet)
#                    print(author)
                    if not lines[0] in author2files[author]:
                        author2files[author][lines[0]] = int(lines[2])
                    else:
                        author2files[author][lines[0]] = author2files[author][lines[0]] + int(lines[2])

#    print(author2files)
#    print(file2authors)
    return (author2files, file2authors)


# sum up direct connection(edge) count for each developer node
def scoreDevelopers(graph, date):

    developerScores = {}

    for developer in graph.nodes():
        developerScores[developer] = len(list(graph.neighbors(developer)))

    f = open('DeveloperScores_' + date + '.csv', 'w')
    writer = csv.writer(f, lineterminator='\n')
    writer.writerow(['developer', 'connection count'])
    for k, v in sorted(developerScores.items(), key = lambda x:x[1], reverse = True):
        writer.writerow([k, v])

    f.close()


if __name__=="__main__":

    desc = 'This script will generate developer relationship network image(.png) and compute related small-world network properties in the output \"SmallWorldProperties.csv\". Also, it generates DeveloperScores csv sheets, where the contributed developers are listed based on number of connections of other developers. This script is to be called under the interested git repository.  Please be sure that the given time window matches with existence git logs.'
    parser = argparse.ArgumentParser(description = desc)
    parser.add_argument('since', help = 'starting date in git log analysis (yyyy-mm-dd)', type = str)
    parser.add_argument('until', help = 'end date in git log analysis (yyyy-mm-dd)', type = str)
    parser.add_argument('stepmonth', help = 'time window for analysis in month', type = int)
    parser.add_argument('-v', '--visualize', help = 'enable developer network graph image generation. Note that it hangs if there are too many(<100) developer node in one graph. False in default.', action = 'store_true', default = False)
    args = parser.parse_args()

#    print(args)
#    graph = createGraph(*extractAuthorsActivities('2016-02-01', '2016-03-01'))

    f = open('SmallWorldProperties.csv', 'w')
    writer = csv.writer(f, lineterminator='\n')
    writer.writerow(['time span', 'number of developers', 'average number of connections', 'average shortest distance', 'clustering coefficient', 'lonely developer count', 'subgraph count'])

    print('(number of developers, average number of connections, average shortest distance, clustering coefficient, lonely developer count, subgraph count)')
#    print(extractNetworkProperties(graph, 'fuga', True))
#    exit()

    iuntil = int(args.until.replace('-', ''))
    since = args.since
    while int(since.replace('-', '')) < iuntil:
        until = increment(since, args.stepmonth)
        graph = createGraph(*extractAuthorsActivities(since, until))
        prop = extractNetworkProperties(graph, since + '_' + until, args.visualize)
        print(prop)
        writer.writerow([since + ' -> ' + until] + list(prop))
        since = until

#    graph = createGraph(*extractAuthorsActivities('2015-04-01', '2016-10-01'))
#    print(extractNetworkProperties(graph, 'overall', True))

    f.close()
