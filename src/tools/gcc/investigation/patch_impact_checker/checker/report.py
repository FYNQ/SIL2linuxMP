import os
import re
import json
import patch
import logging
from os import listdir



def tryint(s):
    try:
        return int(s)
    except:
        return s

def alphanum_key(s):
    return [ tryint(c) for c in re.split('([0-9]+)', s) ]

def sort_nicely(l):
    l.sort(key=alphanum_key)

def run_cmd(cmd, path):
    pr = subprocess.Popen(cmd, cwd = path, shell = True)
    pr.wait()

def do_report(start, config):
    if start != True and config != True:
        logger = logging.getLogger('PIC_logger')
        pname = "build/%s/%s/diff/series/" % (start, config)
        if os.path.isdir(pname) != True:
            logger.info("Cannot find patch series!")
            exit()

        flist = listdir(pname)

        # load result data
        f = open("build/%s/%s/_insn_impact.json" % (start, config))
        insn_data = json.load(f)
        f.close()
        f = open("build/%s/%s/_struct_impact.json" % (start, config))
        struct_data = json.load(f)
        f.close()
        f = open("build/%s/%s/_global_impact.json" % (start, config))
        glob_data = json.load(f)
        f.close()

        flist_idx_list = {}
        sort_nicely(flist)
        not_found = 0

        for fname in flist:
            pf_name = "build/" + start + '/' + config + '/diff/series/' + fname
            ppatch = patch.fromfile(pf_name)

            if hasattr(ppatch,"items"):
                for p in ppatch.items:
                    header_len = len(p.header)
                    _index = p.header[header_len-1].decode("utf-8").split(" ")[1]
                    index = _index.split("..")[0]
                    flist_idx_list.update({ index : fname })

        # Get data
        res_insn = {}
        add = 0
        rm = 0
        for cu in insn_data.keys():
            for data in insn_data[cu]:
                if data['index'].split("..")[0] in flist_idx_list:
                    idx = flist_idx_list[data['index'].split("..")[0]]
                    if idx not in res_insn.keys():
                        res_insn.update({ idx : [] })
                    add += data['added']
                    rm += data['removed']
                    res_insn[idx].append({  'file'      : data['file'],
                                            'hunk'    : data['hunk_nr'],
                                            'added'   : data['added'],
                                            'removed' : data['removed']
                                         })
                else:
                    logger.info(data)
                    not_found += 1

        #set(res_insn)
        #sort_nicely(res_insn)

        res_struct = []
        for cu in struct_data.keys():
            for data in struct_data[cu]:
                if data['index'].split("..")[0] in flist_idx_list:
                    idx = flist_idx_list[data['index'].split("..")[0]]
                    if idx not in res_struct:
                        res_struct.append(idx)
                else:
                    not_found += 1

        set(res_struct)
        sort_nicely(res_struct)

        res_glob = []
        for data in glob_data:
            if data[1].split("..")[0] in flist_idx_list:
                idx = flist_idx_list[data[1].split("..")[0]]
                if idx not in res_glob:
                    res_glob.append(idx)
            else:
                not_found += 1

        set(res_glob)
        sort_nicely(res_glob)


        logger.info("**************** INSTRUCTION IMPACTs ")
        for i in res_insn.keys():
            out_str = ""
            for n in res_insn[i]:
                out_str += "Hunk: %s | " % n['hunk']
                out_str += "CU: %s |" % n['file']
                out_str += "+ %s | " % n['added']
                out_str += "- %s | " % n['removed']
            logger.info("File: %s Changes: %s" % (i, out_str))


        logger.info("**************** GLOBAL IMPACTs ")
        for i in res_glob:
            logger.info(i)

        logger.info("**************** STRUCT IMPACTs ")
        for i in res_struct:
            logger.info(i)

        logger.info("---------------------------------------------------------------------------")
        logger.info('{:>9} {:>}'.format(not_found, "Hunk indizes could not be resolved."))
        logger.info('{:>9} {:>}'.format(add, "lines added"))
        logger.info('{:>9} {:>}'.format(rm, "lines removed"))

        logger.info('{:>9} {:>}'.format(len(res_insn.keys()), "patches with impact on instruction."))
        logger.info('{:>9} {:>}'.format(len(res_glob), "patches with impact on globals."))
        logger.info('{:>9} {:>}'.format(len(res_struct), "patches with impact on structures."))
        logger.info('{:>9} {:>}'.format(len(flist_idx_list.keys()), "patches total."))
        print("Build log written!")
