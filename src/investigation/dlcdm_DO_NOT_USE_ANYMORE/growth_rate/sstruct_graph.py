import os
import collections

class sstruct_graph:
    def __init__(self, gversion, rootdir):
        self.version = gversion
        self.graph = collections.defaultdict(set)
        self.dirlist = set()
        self.root = rootdir

    def get_down(self, directory):
        direntries = os.scandir(directory)
        for de in direntries:
            if not de.is_symlink():
                if de.is_dir() and not de.path == "./.git":
                    self.dirlist.add(de.path)
                    self.get_down(de.path)
            self.graph[directory].add(de.path)

    def get_sstruct_graph(self):
        return self.version, self.graph, self.dirlist
    
    def update_sstruct_graph(self):
        self.get_down(self.root)
        return
