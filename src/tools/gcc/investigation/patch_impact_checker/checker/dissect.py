import os
import sys

import helper as hlp

class dissect():
    def __init__(self, path):
        self.data = self._collect(path)

    def _collect(self, path):
        print("diss data path: %s" % path)
        res = {}
        l = len(path.split('/'))
        for dirName, subdirList, fileList in os.walk(path + '/'):
            for fname in fileList:
                if fname.endswith('.c'):
#                    print("%s/%s" % (dirName, fname))
                    key =  '/'.join(dirName.split('/')[l:]) + '/' + fname
                    data = hlp.load_json(dirName + '/', fname )
                    if data != None:
                        res.update(data)
        return res


