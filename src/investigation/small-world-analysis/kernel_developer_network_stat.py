#!/usr/bin/env python3

#import os, sys
from subprocess import Popen, PIPE
import networkx as nx
import pygraphviz as pgv

def createGraph(author2files, file2authors):

    graph = nx.Graph()
    for f, authors in file2authors.items():
        for a1 in authors:
            graph.add_node(a1.decode("utf-8"))
            for a2 in authors:
                if not a1 == a2:
                    graph.add_edge(a1.decode("utf-8"), a2.decode("utf-8"))

    return graph

#    graph = nx.Graph()
#    for author, files in author2files.items():
#        if not files:
#            continue

#        graph.add_node(author.decode("utf-8"))
#        for f in files.keys():
#            for a, files2 in author2files.items():
#                if not files2 or a == author:
#                    continue

#                for f2 in files2.keys():
#                    if f2 == f:
#                        graph.add_node(a.decode("utf-8"))
#                        graph.add_edge(author.decode("utf-8"), a.decode("utf-8"))

#    return graph


def extractNetworkProperties(graph, date):

#    path length
#    clustoring coefficience
#    network size
#    print(list(graph.edges()))
#    nx.nx_agraph.to_agraph(graph).draw('file3.pdf',prog='twopi')
    nx.nx_agraph.to_agraph(graph).draw(date + '.png',prog='circo')
#    nx.nx_agraph.to_agraph(graph).draw('file2.pdf',prog='fdp')
#    nx.nx_agraph.to_agraph(graph).draw('file4.pdf',prog='osage')
#    nx.nx_agraph.to_agraph(graph).draw('file5.pdf',prog='patchwork')
#    nx.nx_agraph.to_agraph(graph).draw('file6.pdf',prog='neato')
#    nx.nx_agraph.to_agraph(graph).draw('file7.pdf',prog='dot')
    
#    return (len(list(nx.nodes(graph))), nx.average_clustering(nx.complete_graph(5)))

    nodes = graph.number_of_nodes()
    averageDegree = sum([e[1] for e in list(nx.degree(graph))]) / nodes
    clusterizationCoefficient = nx.average_clustering(graph)
#    clusterizationCoefficient = 1


    subgraph = nx.connected_component_subgraphs(graph)
    pathLength = 0
    n = 0
    for g in subgraph:
        if 1 < g.number_of_nodes():
            pathLength = pathLength + nx.average_shortest_path_length(g)
            n = n + 1
#        print(nx.average_shortest_path_length(g))
    if 0 < n:
        pathLength = pathLength / n
#        print(len(list(subgraph)))

    alone = len(list(nx.connected_component_subgraphs(graph))) - n
    return (nodes, averageDegree, pathLength, alone, clusterizationCoefficient)

#def calcScore(name, author2files, file2commits):
#
#    score = 0
#    for f in author2files[name].keys():
#        score = score + file2commits[f] - 1
#
#    return score


def increment(d, step = 1):
    date = d.split('-')
    m = int(date[1]) + step
    y = int(date[0])
    if 12 < m:
        y = y + 1
        m = m % 12

    return str(y) + ('-' if 9 < m else '-0') + str(m) + '-01'


def extractAuthorsActivities(since, until):
    
    stdout = Popen(['git', 'log', '--stat', '--since', since, '--until', until], stdout=PIPE).communicate()[0]
#    stdout = open('log', encoding="utf-8")

    author2files = {}
    file2authors = {}
    for line in stdout.split(b'\n'):
#        if not type(line) == str:
#            continue
#        print(line + str(len(line.split())).encode())
        if line.startswith(b'Author:') and line.endswith(b'>'):
#            author = line.split('Author: ')[-1].split(' <')[0]
            author = line.split(b'<')[-1].split(b'>')[0]
            authorSet = set([author])
            if not author in author2files:
                author2files[author] = {}

        elif 2 < len(line.split()) and line.endswith(b'>'):
            if line.split()[0].endswith(b':'):
                coauthor = line.split(b'<')[-1].split(b'>')[0]
                if b'@' in coauthor:
#                    print(authorSet)
#                    print(coauthor)
                    authorSet.add(coauthor)
                    if not coauthor in author2files:
                        author2files[coauthor] = {}

        elif len(line.split()) == 4:
            lines = line.split()
            if lines[1] == b'|' and lines[2].isdigit() and (b'+' in lines[3] or b'-' in lines[3]):

                if not lines[0] in file2authors:
                    file2authors[lines[0]] = authorSet
                else:
                    file2authors[lines[0]] = file2authors[lines[0]].union(authorSet)

                for author in authorSet:
#                    print(lines[0])
#                    print(authorSet)
#                    print(author)
                    if not lines[0] in author2files[author]:
                        author2files[author][lines[0]] = int(lines[2])
                    else:
                        author2files[author][lines[0]] = author2files[author][lines[0]] + int(lines[2])
                
#    file2commits = {}
#    for author, files in author2files.items():
#        for f in files.keys():
#            if not f in file2commits:
#                file2commits[f] = 1
#            else:
#                file2commits[f] = file2commits[f] + 1

#    return (author2files, file2commits)
    return (author2files, file2authors)


if __name__=="__main__":

#    graph = createGraph(*extractAuthorsActivities('2016-09-01', '2016-09-02'))
#    print(extractNetworkProperties(graph, 'okure'))


#    (authors, files) = 
#    since = '2015-10-01'
    since = '1999-10-01'
    while not since == '2016-10-01':
        until = increment(since, 6)
        graph = createGraph(*extractAuthorsActivities(since, until))
        print(extractNetworkProperties(graph, since))
        since = until

#    graph = createGraph(*extractAuthorsActivities('2015-04-01', '2016-10-01'))
#    print(extractNetworkProperties(graph, 'overall'))

#    for name in authors:
#        print(name + ': ' + str(calcScore(name, authors, files)))

#    print(len(authors))
