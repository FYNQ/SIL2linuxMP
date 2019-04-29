#!/usr/bin/env python3

import argparse
import matplotlib.pyplot as plt
import re

from datetime import datetime


def get_timestamp(line):
    """Takes a line and returns a tuple of timestamp and rest of line"""
    year, month, line = line.split('/', 2)
    day, line = line.split(' ', 1)
    hour, minute, line = line.split(':', 2)
    second, line = line.split(' ', 1)

    timestamp = datetime(int(year), int(month), int(day), int(hour), int(minute), int(second))

    return timestamp, line


def parse_line(line):
    fields = {}
    for field in line.split(','):
        name, value = field.strip().split(' ')
        fields[name] = int(value)
    return fields


LINE_REGULAR = 0
LINE_CRASH = 1
LINE_OTHER = 999


def get_line_type(line):
    if "crash:" in line:
        return LINE_CRASH
    if line.startswith("VMs"):
        return LINE_REGULAR
    return LINE_OTHER


def parse_file(filename):
    total_crashes = []
    unique_crashes = []
    unique_crash_count = 0
    known_crashes = []
    coverage = []
    executed = []
    with open(filename, "r") as logfile:
        for line in logfile:
            line = line.strip()
            try:
                timestamp, line = get_timestamp(line)
            except:
                continue
            line_type = get_line_type(line)
            if line_type == LINE_REGULAR:
                parsed = parse_line(line)
                # print(timestamp, parsed)
                total_crashes.append((timestamp, parsed["crashes"]))
                coverage.append((timestamp, parsed["cover"]))
                executed.append((timestamp, parsed["executed"]))
                unique_crashes.append((timestamp, unique_crash_count))
            if line_type == LINE_CRASH:
                crash_name = line.split(':', 1)[1]
                crash_name = crash_name.replace(' [corrupted]','') # no longer double-count the crashes if they're [corrupted] or not
                if crash_name not in known_crashes:
                    unique_crash_count += 1
                    known_crashes.append(crash_name)

    # print("Found the following unique crashes:")
    # for c in known_crashes:
    #    print(c)

    return total_crashes, unique_crashes, coverage, executed


def plot_single(total_crashes, unique_crashes, coverage, executed):
    f, axarr = plt.subplots(3, sharex=True)
    axarr[0].plot(*zip(*total_crashes))
    axarr[0].plot(*zip(*unique_crashes))
    axarr[0].legend(["Total Crashes", "Unique Crashes"])
    axarr[0].set_title('Crashes')
    axarr[0].set_yscale("log", nonposy='clip')

    axarr[1].set_title('Coverage')
    axarr[1].plot(*zip(*coverage))

    axarr[2].set_title('Executed')
    axarr[2].plot(*zip(*executed))

    plt.gcf().autofmt_xdate()
    plt.show()


def normalize_date_tuple_list(l, start, zero):
    return [(zero + (d-start), x) for d,x in l]


def plot_double(total_crashes_1, unique_crashes_1, coverage_1, executed_1, name_1, total_crashes_2, unique_crashes_2, coverage_2, executed_2, name_2):
    start_date_1 = total_crashes_1[0][0]
    start_date_2 = total_crashes_2[0][0]

    zero_date = datetime(2000,1,1)

    total_crashes_1 = normalize_date_tuple_list(total_crashes_1, start_date_1, zero_date)
    total_crashes_2 = normalize_date_tuple_list(total_crashes_2, start_date_2, zero_date)
    unique_crashes_1 = normalize_date_tuple_list(unique_crashes_1, start_date_1, zero_date)
    unique_crashes_2 = normalize_date_tuple_list(unique_crashes_2, start_date_2, zero_date)
    coverage_1 = normalize_date_tuple_list(coverage_1, start_date_1, zero_date)
    coverage_2 = normalize_date_tuple_list(coverage_2, start_date_2, zero_date)
    executed_1 = normalize_date_tuple_list(executed_1, start_date_1, zero_date)
    executed_2 = normalize_date_tuple_list(executed_2, start_date_2, zero_date)

    f, axarr = plt.subplots(4, sharex=True)
    axarr[0].set_title('Total Crashes')
    axarr[0].set_yscale("log", nonposy='clip')
    axarr[0].plot(*zip(*total_crashes_1))
    axarr[0].plot(*zip(*total_crashes_2))
    axarr[0].legend([name_1, name_2])

    axarr[1].set_title('Unique Crashes')
    axarr[1].plot(*zip(*unique_crashes_1))
    axarr[1].plot(*zip(*unique_crashes_2))
    axarr[1].legend([name_1, name_2])

    axarr[2].set_title('Coverage')
    axarr[2].plot(*zip(*coverage_1))
    axarr[2].plot(*zip(*coverage_2))
    axarr[2].legend([name_1, name_2])

    axarr[3].set_title('Executed')
    axarr[3].plot(*zip(*executed_1))
    axarr[3].plot(*zip(*executed_2))
    axarr[3].legend([name_1, name_2])

    plt.gcf().autofmt_xdate()
    plt.show()

    pass


def main(args):
    if args.csv:
        zero_date = datetime(2000,1,1)
        for log in args.logfiles:
            t, u, c, e = [normalize_date_tuple_list(x, x[0][0], zero_date) for x in parse_file(log)]
            with open(log + ".csv", "w+") as f:
                print("timestamp, total, unique, coverage, executed", file=f)
                for i in range(len(t)):
                    assert t[i][0] == u[i][0]
                    print(t[i][0], t[i][1], u[i][1], c[i][1], e[i][1], file=f, sep=",")

        return

    logfile_num = len(args.logfiles)
    if logfile_num == 1:
        plot_single(*parse_file(args.logfiles[0]))
    if logfile_num == 2:
        log1_results = parse_file(args.logfiles[0])
        log2_results = parse_file(args.logfiles[1])
        plot_double(*(log1_results + (args.logfiles[0],) + log2_results + (args.logfiles[1],)))

    if logfile_num > 2:
        print("Don't know how to deal with", len(args.logfiles), "logfiles")
        exit(-1)


def parse_arguments():
    parser = argparse.ArgumentParser(description='Plot finding graph from syzkaller log')
    parser.add_argument('logfiles', nargs='+')
    parser.add_argument('--csv', action='store_true')
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_arguments()
    main(args)

