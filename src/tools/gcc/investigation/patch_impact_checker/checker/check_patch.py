import sys
import json
import xmltodict
import re
import logging
import os.path
import argparse

from unidiff import PatchSet
from functools import reduce
from collections import OrderedDict
import dissect as diss
import cXML as cXML
import helper as hlp
import sparse as sp
import myctags as myctags



class cp:
    def __init__(self, path):
        self.logger = logging.getLogger('PIC_logger')
        """ Get global variable usage information based on
            the gcc python plugin.

        """

    #    res = process_globals('init/main.c')
    #    check_globals(res, glob_data)
        self.path = path

        self.logger.info('Build gcc ouput data')
        self.gcc_out = self.build_gcc_output(path + '/gcc-plugin')

        self.logger.info('Build dissect ouput data')
        self. diss_data = diss.dissect(path + '/dissect')

        self.logger.info('Build extract ouput data')
        self.glob_data = cXML.cXML(path + '/extract/')


        self.sparse = sp.do(self.gcc_out, self.diss_data, self.glob_data, path)

        # glob_data.data is just needed for the cu list!
        self.p_glob = self.sparse.process_globals(self.glob_data.data)

        self.res_glob = self.sparse.check_globals(self.p_glob, self.glob_data)


    def build_gcc_output(self, path):
        res = {}
        l = len(path.split('/'))
        for dirName, subdirList, fileList in os.walk(path):
            for fname in fileList:
                if fname.endswith('.c.json'):
                    key =  dirName + '/' + fname
                    key =  '/'.join(dirName.split('/')[l:]) + '/' + fname
                    data = hlp.load_json(dirName + '/', fname )
                    res.update({ key : data })
        return res


    def evaluate(self, name, path_name):
        # open patch series!

        patch_info, patch_data = hlp.prep_patch_info(path_name)
        glob_changed = self.sparse.glob_patch_check(patch_info, \
                                                    patch_data, self.res_glob)
        with open(self.path + '/_global_impact.json', 'w') as outfile:
            json.dump(glob_changed, outfile)

        """ Process executed code agains defined patch
        """

        # print(sparse.insn_patch_check(patch))
        add, rm, insn_changed = self.sparse.insn_patch_check(patch_info, \
                                                                patch_data)
        with open(self.path + '/_insn_impact.json', 'w') as outfile:
            json.dump(insn_changed, outfile)
        self.logger.info("Total instructions:")
        self.logger.info("Added  : %s" % add)
        self.logger.info("Removed: %s" % rm)
        """ Process used structures against defined patch

        """

        struct_changed = self.sparse.struct_check_patch(patch_info, \
                                                            patch_data)
        with open(self.path + '/_struct_impact.json', 'w') as outfile:
            json.dump(struct_changed, outfile)

        # Stats
        cnt = 0
        not_found = []
        self.logger.info("\n\n*** Stats ***\n")
        self.logger.info("Structures not found:")
        self.logger.info("\ncount \tname ")

        cnt = 0
        for i in self.sparse._needs.keys():
            n = len(self.sparse._needs[i])
            cnt = n + cnt
            self.logger.info("%d \t%s" % (n,i))

        self.logger.info("\n\nTotal number of structs %d with %d occurences not found!" % \
                                        (len(self.sparse._needs.keys()),cnt))

        return glob_changed, insn_changed, struct_changed





# maybe used later
"""
def recurse(d, keys=()):
    if type(d) == dict:
         for k in d:
            for rv in recurse(d[k], keys + (k, )):
                yield rv
    else:
        yield (keys, d)

#for compound_key, val in recurse(eg_dict):
#    print '{}: {}'.format(compound_key, val)

"""
