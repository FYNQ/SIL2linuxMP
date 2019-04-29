import os
import re
import json
import patch
import logging
import json
import logging
import collections
from copy import deepcopy
from functools import reduce
import dpath.util


from os import listdir

from functools import reduce  # forward compatibility for Python 3
import operator
def data_merge(a, b):
    """merges b into a and return merged result

    NOTE: tuples and arbitrary objects are not handled as it is totally ambiguous what should happen"""
    key = None
    # ## debug output
    # sys.stderr.write("DEBUG: %s to %s\n" %(b,a))
    try:
        if a is None or isinstance(a, str) or isinstance(a, int) :
            # border case for first run or if a is a primitive
            a = b
        elif isinstance(a, list):
            # lists can be only appended
            if isinstance(b, list):
                # merge lists
                a.extend(b)
            else:
                # append to list
                a.append(b)
        elif isinstance(a, dict):
            # dicts must be merged
            if isinstance(b, dict):
                for key in b:
                    if key in a:
                        a[key] = data_merge(a[key], b[key])
                    else:
                        a[key] = b[key]
            else:
                if b == "":
                    pass
                   # print('Cannot merge non-dict "%s" into dict "%s"' % (b, a))
        else:
            print('NOT IMPLEMENTED "%s" into "%s"' % (b, a))
    except(TypeError):
        print('TypeError "%s" in key "%s" when merging "%s" into "%s"' % (e, key, b, a))
    return a

def build_ssys_tree(data):
    cu_dict = {}
    for cu in data.keys():
        path = cu.split("/")[:-1]
        path.append('hunks')
        d = reduce(lambda x, y: {y:x}, reversed(path+['']))
        cu_dict = data_merge(cu_dict, d)
    return cu_dict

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

result = []

def setup_logger():
    log_file = 'build/checker_result.log'
    logging.basicConfig(filename=log_file, level=logging.INFO)
    logger = logging.getLogger('PIC_logger')
    logger.setLevel(logging.INFO)
     #    logger.addHandler(logging.FileHandler(log_file))
    logger.info('PIC::PatchImpactChecker::LOG')



res_insn_hunks = []
result_insn_subsys = []
res_cu_tree = []
def do_report(tags, config, proj):
    out_path = './build/projects/' + proj + '/'
    if not os.path.isdir(out_path):
        os.makedirs(out_path)

    res_subsys = {}
    print("Do report for tags:")
    if len(tags) > 0 and config != True:
        setup_logger()
        logger = logging.getLogger('PIC_logger')
        for tag in tags[:-1]:
            applied = []
            print("Get stats tag: %s " % tag)
            pname = "build/%s/%s/diff/series/" % (tag, config)
            if os.path.isdir(pname) != True:
                logger.info("Cannot find patch series!")
                continue
            flist = listdir(pname)

            # load result data
            f = open("build/%s/%s/_insn_impact.json" % (tag, config))
            insn_data = json.load(f)
            f.close()
            f = open("build/%s/%s/_struct_impact.json" % (tag, config))
            struct_data = json.load(f)
            f.close()
            f = open("build/%s/%s/_global_impact.json" % (tag, config))
            glob_data = json.load(f)
            f.close()

            flist_idx_list = {}
            sort_nicely(flist)
            not_found = 0

            for fname in flist:
                pf_name = "build/" + tag + '/' + config + '/diff/series/' + fname
                ppatch = patch.fromfile(pf_name)

                if hasattr(ppatch,"items"):
                    for p in ppatch.items:
                        header_len = len(p.header)
                        commit = ppatch.items[0].header[0].decode("utf-8").split(" ")[1]
                        _index = p.header[header_len-1].decode("utf-8").split(" ")[1]
                        index = _index.split("..")[0]
                        flist_idx_list.update({ index : (fname, commit) })

            # init results and data
            res_insn = {}
            res_insn_subsys = {}
            add = 0
            rm = 0
            hunk_cnt = 0
            cu_dict = build_ssys_tree(insn_data)

            for cu in insn_data.keys():
                hunk_subsys_cnt = 0
                a = cu.split("/")[:-1]
                subsys = cu.split("/")[0]
                if subsys not in res_insn_subsys.keys():
                    res_insn_subsys.update({ subsys : 0 })

                for data in insn_data[cu]:
                    if data['index'].split("..")[0] in flist_idx_list:
                        idx = flist_idx_list[data['index'].split("..")[0]][0]
                        commit = flist_idx_list[data['index'].split("..")[0]][1]
                        if idx not in res_insn.keys():
                            res_insn.update({ idx : [] })
                        add += data['added']
                        rm += data['removed']
                        res_insn[idx].append({
#                                                 'patch'   : data['index'].split("..")[0],
                                                'patch'   : commit,
                                                'file'    : data['file'],
                                                'hunk'    : data['hunk_nr'],
                                                'added'   : data['added'],
                                                'removed' : data['removed']
                                             })

                        if flist_idx_list[data['index'].split("..")[0]][0] not in applied:
                            applied.append(flist_idx_list[data['index'].split("..")[0]][1])
                        if data['added'] != 0 or data['removed'] != 0:
                            hunk_cnt += 1
                            hunk_subsys_cnt += 1
                            name = "/" + "/".join(a)
                            data = dpath.util.get(cu_dict, name)
                            if isinstance(data['hunks'],str):
                                data['hunks'] = 1
                            else:
                                data['hunks'] = data['hunks'] + 1
                            dpath.util.set(cu_dict, a, data)

                    else:
                        logger.info(data)
                        not_found += 1
                res_insn_subsys[subsys] += hunk_subsys_cnt

            res_cu_tree.append((tag, cu_dict))
            res_insn_hunks.append((tag, hunk_cnt))
            result_insn_subsys.append((tag, res_insn_subsys))
            res_struct = []
            for cu in struct_data.keys():
                for data in struct_data[cu]:
                    if data['index'].split("..")[0] in flist_idx_list:
                        idx = flist_idx_list[data['index'].split("..")[0]][0]
                        if idx not in res_struct:
                            res_struct.append(idx)
                        if flist_idx_list[data['index'].split("..")[0]][0] not in applied:
                            applied.append(flist_idx_list[data['index'].split("..")[0]][1])
                    else:
                        not_found += 1


            print(res_struct)
            set(res_struct)
            sort_nicely(res_struct)

            res_glob = []
            for data in glob_data:
                if data[1].split("..")[0] in flist_idx_list:
                    idx = flist_idx_list[data[1].split("..")[0]][0]
                    if idx not in res_glob:
                        res_glob.append(idx)

                    if flist_idx_list[data[1].split("..")[0]][0] not in applied:
                        applied.append(flist_idx_list[data[1].split("..")[0]][1])

                else:
                    not_found += 1

            set(res_glob)
            sort_nicely(res_glob)

            print(len(applied))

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

            logger.info("--------------------------------------------------")
            logger.info('{:>9} {:>}'.format(not_found,
                                    "Hunk indizes could not be resolved."))
            logger.info('{:>9} {:>}'.format(add, "lines added"))
            logger.info('{:>9} {:>}'.format(rm, "lines removed"))

            logger.info('{:>9} {:>}'.format(len(res_insn.keys()), \
                                    "patches with impact on instruction."))
            logger.info('{:>9} {:>}'.format(len(res_glob), \
                                    "patches with impact on globals."))
            logger.info('{:>9} {:>}'.format(len(res_struct), \
                                    "patches with impact on structures."))
            logger.info('{:>9} {:>}'.format(len(flist_idx_list.keys()), "patches total."))
            item_res = {
                         "patches_tot": len(flist),
                         "applied": len(applied),
                         "insn"   : len(res_insn.keys()),
                         "struct" : len(res_struct),
                         "global" : len(res_glob)
                       }
            result.append((tag, item_res))


            res_idx_name = out_path + "patch_details_%s.csv" % tag
            f = open(res_idx_name, 'w')
            for d in res_insn.keys():
                f.write("%s;" % d)
                f.write("%s;" % res_insn[d][0]['patch'])
                for i in res_insn[d]:
                    f.write("%s;%s;" % (i['file'], i['hunk']))
                f.write('\n')
            f.close()
#            with open(res_idx_name, 'w') as outfile:
#                json.dump(res_insn, outfile)


    f = tags[:1]
    l = tags[:-1]


    res_fname = out_path + "res_series_patches_%s.json" % config
    with open(res_fname, 'w') as outfile:
        json.dump(result, outfile)

    res_fname = out_path + "res_series_patches_%s.csv" % config
    f = open(res_fname, 'w')
    f.write("tag;patches_tot;applied;insn;global;struct\n")
    for i in result:
        s = ("%s;%s;%s;%s;%s;%s\n" % (i[0],i[1]['patches_tot'],i[1]['applied'], i[1]['insn'], i[1]['global'], i[1]['struct']))
        f.write(s)
    f.close()

    res_fname = out_path + "res_series_hunks_%s.json" % config
    with open(res_fname, 'w') as outfile:
        json.dump(res_insn_hunks, outfile)

    res_fname = out_path + "used_tags_%s.json" % config
    with open(res_fname, 'w') as outfile:
        json.dump(tags, outfile)

    res_fname = out_path + "res_series_subsys_%s.json" % config
    with open(res_fname, 'w') as outfile:
        json.dump(result_insn_subsys, outfile)

    res_fname = out_path + "res_series_subsys_tree_%s.json" % config
    with open(res_fname, 'w') as outfile:
        json.dump(res_cu_tree, outfile)


    return cu_dict
    print(res_subsys)
    print("Build log written!")

