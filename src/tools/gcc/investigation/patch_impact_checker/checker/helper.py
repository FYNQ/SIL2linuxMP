import os
import re
import json
import patch
import os

from os import listdir


""" Functions to sort patches with format [0-9] at the beginning
"""

def tryint(s):
    try:
        return int(s)
    except:
        return s
def alphanum_key(s):
    return [ tryint(c) for c in re.split('([0-9]+)', s) ]

def sort_nicely(l):
    l.sort(key=alphanum_key)

""" Create Dict with compile units and its offset patch/hunk information.
"""

def prep_patch_info(ppath):
    flist = listdir(ppath)
    sort_nicely(flist)
    patch_info = {}
    patch_data = {}
    for fitem in flist:
        fname = ppath + fitem
        ppatch = patch.fromfile(fname)
        if isinstance(ppatch,bool):
            print("File %s moved no patches?!" % fitem)
            continue
        ppatch.name = "patch"
        patch_data.update({ fitem : ppatch })
        for item in ppatch.items:
            hunks = []
            cu_name =  '/'.join(item.target.decode("utf-8").split('/')[1:])
            if not cu_name.endswith((".c",".h")):
                continue
            header_len = len(item.header)
            _index = item.header[header_len-1].decode("utf-8").split(" ")[1]
            commit = item.header[0].decode("utf-8").split(" ")[1]
            index = _index.split("..")[0]
            if cu_name not in patch_info:
                patch_info.update({ cu_name : [] })
            for hunk in item.hunks:
                linestgt = hunk.linestgt
                linessrc = hunk.linessrc
                startsrc = hunk.startsrc
                hunks.append((index, (startsrc, linestgt - linessrc), commit))
            patch_info[cu_name].append(hunks)

    return patch_info, patch_data




""" Get lengths for analyzed C functions
    Take LOC information of first and last statement in C function
"""
def get_fun_len(gcc_out):
    data = {}
    for cu in gcc_out:
        data.update({ cu[:-5] : {} })
        for func in gcc_out[cu]:
            if len(gcc_out[cu][func]) > 0:
                start = gcc_out[cu][func][0]['loc']
                for line in gcc_out[cu][func]:
                    end = line['loc']

                data[cu[:-5]].update({ func : {'start': start, 'end' : end}})
    return data

def prep_patch_info_old(patches):
    patch_info = {}
    for item in patches.items:
        hunks = []
        cu_name =  '/'.join(item.target.decode("utf-8").split('/')[1:])
        _index = item.header[len(item.header)-1].decode("utf-8").split(" ")[1]
        index = _index.split("..")[0]
        if cu_name not in patch_info:
            patch_info.update({ cu_name : [] })
        for hunk in item.hunks:
            hunks.append((index,(hunk.startsrc, hunk.linestgt - hunk.linessrc)))
        patch_info[cu_name].append(hunks)

    return patch_info


def get_offset(patch_info, cu_name, index):
    result = 0
    if cu_name in patch_info.keys():
        patches = patch_info[cu_name]
        for hunks in patches:
            for hunk in hunks:
                if index == hunk[0]:
                    return result
                result += hunk[1][1]

    return result

def get_mod_cnt(hunk, offset):
    cnt = 0
    added = 0
    removed = 0
    for line in hunk.text:
        l_nr = hunk.startsrc + offset
        _line = str(line.decode("utf-8"))
        if _line.startswith('+'):
            added += 1
        elif _line.startswith('-'):
            removed += 1
        cnt = cnt + 1
    return added, removed




def get_mod_lines(hunk, offset):
    cnt = 0
    added = []
    removed = []
    for line in hunk.text:
        l_nr = hunk.startsrc + offset + cnt
        _line = str(line.decode("utf-8"))
        if _line.startswith('+'):
            added.append(l_nr)
        elif _line.startswith('-'):
            removed.append(l_nr)
        cnt += 1
    return added, removed


def find_func_by_loc(data, loc):
    for func in data.keys():
        if (loc >= int(data[func]['start'])) and (loc <= int(data[func]['end'])):
            return func, data[func]

    return None, None


def prep_fun_len_data(len_fname):
    """Returns dict with file, function, from -> to line numbers

    Function that reads cocci function length output and returns created dict.
    """
    if os.path.isfile(len_fname):
        with open(len_fname) as f:
            content = f.readlines()
        data = []
        for x in content:
            junks = x.split(" ")
            fname = junks[0].split(":")[0]
            func_name = junks[0].split(":")[1]
            fr = junks[2].split(":")[0]
            to = junks[2].split(":")[1].rstrip('\n')
            data.append({ "file" : fname, "func" : func_name, "from": fr, "to" : to })

        return data
    else:
        return None


def load_json(base, fname):
    """ Returns content from a json file

        If file not exists return None
    """
    if os.path.isfile(base + fname):
        with open(base + fname) as data:
            try:
                d = json.load(data)
            except:
                print("Error file: %s%s" %(base,fname))
                return None
        return d
    else:
#        print("No file: %s%s" %(base,fname))
        return None


def red(t):
    res = []
    t = re.sub("[\(\[].*?[\)\]]", "", t)
    t = re.sub("[\<].*?[\>]", "", t)
    t =t.replace("*","").replace("(","").replace(")","")
#    t= t .replace(":"," ").replace("."," ")
    d = t.split(" ")
    filt = ['struct', 'enum', '( ... )', 'void', '*', 'const', 'char', 'short',
            'int','long', 'union', 'unsigned' , 'signed', 'restricted', 'bool']

    for i in filt:
        if i in d:
            d.remove(i)


#    return t
#    res = list(set(d) - set(filt))
#    b = res[::-1]
    return " ".join(d)



def get_ranges(nums):
    ranges = sum((list(t) for t in zip(nums, nums[1:]) if t[0]+1 != t[1]), [])
    iranges = iter(nums[0:1] + ranges + nums[-1:])
    res = (', '.join([str(n) + '=' + str(next(iranges)) for n in iranges]))
    return res

