#!/usr/bin/python3

def read_pmccabe_file(filename):
    cc_dict = dict()
    with open(filename, "r") as f:
        for line in f:
#            print(line.split("\t")[1], line.split(":")[1].strip())
            cc_dict[line.split(":")[1].strip()] = int(line.split("\t")[1])

    return cc_dict

def read_gccplugin_file(filename):
    cc_dict = dict()
    with open(filename, "r") as f:
        for line in f:
            try:
                tmp = line.split(" ")
                cc_dict[tmp[3].split(":")[1][:-1]] = int(tmp[2])
            except:
                print("ERROR in line: {}".format(line))
    return cc_dict


#pmccabe = read_pmccabe_file("pmccabe_v4.9.8")
#gcc = read_gccplugin_file("CC_gcc_plugin.txt")
pmccabe = read_pmccabe_file("v4.9.31/pmccabe_v4.9.31")
gcc = read_gccplugin_file("v4.9.31/GCC_Plugin_output")

for func in pmccabe:
    try:
        if pmccabe[func] == gcc[func]:
            print("SAME CC: {}: {}".format(func, pmccabe[func]))
        elif pmccabe[func] < gcc[func]:
            print("GCC GREATER: {}: {} < {}".format(func, pmccabe[func], gcc[func]))
            print("DIFF: {} GCC".format(gcc[func] - pmccabe[func]))
        else:
            print("PMCCABE GREATER: {}: {} > {}".format(func, pmccabe[func], gcc[func]))
            print("DIFF: {} PMCCABE".format(pmccabe[func] - gcc[func]))

    except KeyError:
        print("WARNING: {} in pmccabe but not gcc-plugin output!".format(func))
