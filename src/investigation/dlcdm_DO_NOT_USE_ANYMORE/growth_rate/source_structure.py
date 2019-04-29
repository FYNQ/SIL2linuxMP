#!/usr/bin/python3

import os
import optparse
from graphviz import Digraph
import subprocess as sp
import sstruct_graph as sg

oparser = optparse.OptionParser(usage='usage: %prog -o <output-name>')
oparser.add_option("-o", "--out-file", dest="outfile", type="string",
       help=("The file into which the output shall be written to."))
oparser.set_defaults(outfile="default.png")
opts, args = oparser.parse_args()

fullgraph = sg.sstruct_graph("allversions", "./")

commithashes = sp.getoutput('git tag | grep -v rc | egrep "v3"').split()
#commithashes = sp.getoutput('git log --format="%H"').split()
for i, chash in enumerate(commithashes):
    if i==0:
        print("COLORING FOR: {0}".format(chash))
        oldestgraph = sg.sstruct_graph("oldest", "./")
        oldestgraph.update_sstruct_graph()
    sp.getoutput('git checkout {0}'.format(chash))
    fullgraph.update_sstruct_graph() 


fversion, fgraph, fdirs = fullgraph.get_sstruct_graph()
oversion, ograph, odirs = oldestgraph.get_sstruct_graph()

G = Digraph('sourcetree', filename=opts.outfile, engine='circo', format='png')
G.graph_attr.update(size="100,100")
G.attr('graph', nodesep='3cm')
G.attr('graph', overlap='false')

for nextdir in fgraph:
    for nextnode in fgraph[nextdir]:
        # print(nextdir, "->", nextnode)
        if nextnode in ograph[nextdir]:
            if nextnode in odirs:
                G.node(nextnode, label="", shape='circle', style='filled', fillcolor='red')
            else:
                G.node(nextnode, label="", shape='circle', style='filled', fillcolor='blue')
        else:
            G.node(nextnode, label="", shape='circle', style='filled', fillcolor='grey')
        G.edges([(nextdir, nextnode)])

G.render()
