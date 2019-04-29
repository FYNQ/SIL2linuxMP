from pylab import plot, show, savefig, xlim, figure, hold, ylim, legend, boxplot, setp, axes
import re
import pandas as pd

def process_stat_line(statline):
    fields = statline.split("; ")
    try:
        tmp = pd.DataFrame([[fields[1], int(fields[2]), int(fields[3]), fields[4]]], columns=['chash', 'nrfiles', 'nrfuncs', 'funcs'])
    except:
        tmp = pd.DataFrame(columns=['chash', 'nrfiles', 'nrfuncs', 'funcs'])
    finally:
        return tmp

def process_func_mcc(mccline):
    fields = mccline.split("; ")
    try:
       tmp = pd.DataFrame([[fields[1], fields[2], fields[3], int(fields[4]), int(fields[5])]], columns=['chash', 'path', 'func', 'mcc', 'nrlines'])
    except:
       tmp = pd.DataFrame(columns=['chash', 'path', 'func', 'mcc', 'nrlines'])
    finally:
        return tmp


def get_max_names(funcfixes):
    maxfixes = max(list(funcfixes.values()))
    maxlist = []
    for f in funcfixes:
        if funcfixes[f] == maxfixes:
            maxlist.append(f)

    return maxlist

def read_bug_info_file(filename):

    c_mcc_stat_fixes = pd.DataFrame(columns=['chash', 'nrfiles', 'nrfuncs', 'funcs'])
    c_mcc_stat_intro = pd.DataFrame(columns=['chash', 'nrfiles', 'nrfuncs', 'funcs'])
    func_mcc_stat_fixes = pd.DataFrame(columns=['chash', 'path', 'func', 'mcc', 'nrlines'])
    func_mcc_stat_intro = pd.DataFrame(columns=['chash', 'path', 'func', 'mcc', 'nrlines'])
   
    with open(filename, 'r') as fp_in:
        for line in fp_in:
            if re.search("^FIX", line):
                ret = process_stat_line(line)
                if not ret.empty:
                    c_mcc_stat_fixes = c_mcc_stat_fixes.append(ret, ignore_index=True)
            elif re.search("^BUGFUNMCCFIXHASH", line):
                ret = process_func_mcc(line)
                if not ret.empty:
                    func_mcc_stat_fixes = func_mcc_stat_fixes.append(ret, ignore_index=True)
            elif re.search("^INTRO", line):
                ret = process_stat_line(line)
                if not ret.empty:
                    c_mcc_stat_intro = c_mcc_stat_intro.append(ret, ignore_index=True)
            elif re.search("^BUGFUNMCCINTROHASH", line):
                ret = process_func_mcc(line)
                if not ret.empty:
                    func_mcc_stat_intro = func_mcc_stat_intro.append(ret, ignore_index=True)
            else:
                print("{0}".format(line))

    return c_mcc_stat_fixes, c_mcc_stat_intro, func_mcc_stat_fixes, func_mcc_stat_intro


c_fixes_stat, c_intro_stat, func_fixes_stat, func_intro_stat = read_bug_info_file("junk8.stdout")


fixed_functions = set(func_fixes_stat.func)

nr_fixes = {}
for fixfunc in fixed_functions:
    tmp = func_fixes_stat[func_fixes_stat.func == fixfunc]
    nr_fixes[fixfunc] = len(tmp)

#print(max(nr_fixes.values()))

names = get_max_names(nr_fixes)
print(names)

fig = figure()
ax = axes()
hold=True
bp = boxplot(list(nr_fixes.values()))
show()

