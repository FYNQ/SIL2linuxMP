import argparse
import json
import os
from shutil import copyfile
import subprocess
import random


parser = argparse.ArgumentParser()

parser.add_argument("--w", dest="warnings_list_filename",help="Directory where your results are stored")
parser.add_argument("--min_conf", dest="kernel_minimal_config_list",help="File that contains the filenames for minimal config")
parser.add_argument("--o",dest="output_filename", help="Directory where your results are stored")
parser.add_argument("--lts", action="store_true", dest="lts",help="Add this flag if your input is minimal config list from LTS")
parser.add_argument("--all", action="store_true", dest="all",help="Add this flag if you want to choose 100 errors from list of total warnings")
args = parser.parse_args()

if args.warnings_list_filename:
    warnings_list_filename=args.warnings_list_filename

if args.lts:
    lts=True

all = False
if args.all:
    all=True

if args.kernel_minimal_config_list:
    kernel_minimal_config_list=args.kernel_minimal_config_list
    output_filename=kernel_minimal_config_list.split("/")[0].split("_")[0]+"_warnings_minimal_set.txt"

if args.output_filename:
    output_filename=args.output_filename

def load(fname):
    with open(fname, 'r') as infile:
        data = json.load(infile)

    filelist = []
    for file in data.keys():
        filelist.append(os.path.normpath(file[:-4]))

    return filelist


def parse_errors_filename(filename):
    cocci_names=[]
    linux_filename_with_error=[]
    line_with_error=[]
    cocci_warnings=[]
    with open(filename, 'r') as f:
        for line in f.readlines():
            line_parsed = line.rstrip().split(":")
            if len(line_parsed)==2:
                continue
            cocci_names.append(line_parsed[0])
            linux_filename_with_error.append(os.path.normpath( line_parsed[1]))
            line_with_error.append(line_parsed[2])
            cocci_warnings.append(line.rstrip())

    return cocci_names, linux_filename_with_error, line_with_error,cocci_warnings

def compare(warning_list, kernel_minimal_config_list):
    cocci_names, linux_filename_with_error, line_with_error, cocci_warnings = parse_errors_filename(
        warning_list)
    warning_subset_filename = []
    for id, filename in enumerate(linux_filename_with_error):
        matching = [s for s in kernel_minimal_config_list if filename == s]

        if len(matching)==1:
            warning_subset_filename.append(cocci_warnings[id])
    return warning_subset_filename

def save_minimal_set_of_warnings(warning_subset_filename,output):
    file = open(output, "w")
    for warning in warning_subset_filename:
        file.write(warning+"\n")
    file.close()

def generate_subset_of_100(mylist):
    #random.seed(9001)
    rand_smpl = [mylist[i] for i in sorted(random.sample(range(len(mylist)), 100))]
    return rand_smpl


def main():
    """Main function
    """

    if all:
        cocci_names, linux_filename_with_error, line_with_error, cocci_warnings = parse_errors_filename(warnings_list_filename)
        minimal_set = cocci_warnings
        output_filename_100 = 'all_100.txt'
    else:
        minimal_config_list = []
        if lts:
            minimal_config_list = load(kernel_minimal_config_list)
        else:
            with open(kernel_minimal_config_list) as f:
                minimal_config_list = f.read().splitlines()
        minimal_set = compare(warnings_list_filename,minimal_config_list)
        print(output_filename+" "+ str(len(minimal_set)))
        save_minimal_set_of_warnings(minimal_set, output_filename)
        output_filename_100 = output_filename.replace('.txt', '_100.txt')

    minimal_set_100=generate_subset_of_100(minimal_set)
    save_minimal_set_of_warnings(minimal_set_100, output_filename_100)



if __name__ == '__main__':
    main()
