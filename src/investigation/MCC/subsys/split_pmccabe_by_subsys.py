#!/usr/bin/python3

import optparse
import re
import collections
import subprocess as sp

# pylint: disable=superfluous-parens, missing-docstring

subsystems = collections.defaultdict(list)

def split_by_subsys():

    parser = optparse.OptionParser()

    parser.add_option("-m", "--mcc-file", dest="mcc_input_file", type="string", \
                      help=("Input file in pmccabe format."))

    parser.set_defaults(mcc_input_file="mcc.txt")
    opts, args = parser.parse_args()

    with open(opts.mcc_input_file, 'r') as mcc_in:
        for line in mcc_in:
            subsys = line.split("./")[1].split("/")[0]
            subsystems[subsys].append(line)

    for subsys in subsystems:
        with open("{0}_{1}".format(opts.mcc_input_file, subsys), 'w') as fp_subsys_out:
            for line in subsystems[subsys]:
                fp_subsys_out.write("{0}".format(line))

    sp.call('Rscript subsys_mcc.R {0}_'.format(opts.mcc_input_file), shell=True)
            


#######################################
if __name__ == '__main__':
    split_by_subsys()

