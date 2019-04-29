import sys
import time
import argparse
import threading
import logging
import subprocess
import multiprocessing
from git import Repo

sys.path.append('checker')
import report_series
import conf

defconfig = "tinyconfig"


parser = argparse.ArgumentParser(description='Linux kernel patch checker')

parser.add_argument('-f', action='store', dest='finish',
                                help='last git tag')

parser.add_argument('-k', action='store', dest='kconfig',
                                 help='kernel config')

parser.add_argument('-s', action='store', dest='start', required=False,
                                   help='first git tag')

parser.add_argument('-p', action='store', dest='proj', required=False,
                                   help='project name')


job_lst = []
job_handle = []

def setup_logger():
    log_file = 'build/build.log'
    logging.basicConfig(filename=log_file, level=logging.INFO)
    logger = logging.getLogger('check_series_logger')
    logger.setLevel(logging.INFO)
     #    logger.addHandler(logging.FileHandler(log_file))
    logger.info('PIC::CHECK SERIES::LOG')


def get_tags(fname):
    with open(fname) as f:
        content = f.readlines()

    content = [x.strip() for x in content]
    return content


def run_cmd(cmd, path):

    print('cmd: %s' % cmd)
    print('path: %s' % path)
#    pr = subprocess.Popen(cmd, cwd = os.path.dirname(path), shell = True)
    pr = subprocess.Popen(cmd, cwd = path, shell=True)
    job_handle.append(pr)
    #pr.wait()


repo = Repo("./linux-stable")
_tags  = repo.git.execute(["git", "tag", "-l", "--sort=v:refname"])
tags = get_tags(conf.BASE + '/tags.txt')
do_tags = []


# Define a function for the thread
def start_thread(cmd, path):
    pr = subprocess.Popen(cmd, cwd = path, shell=True)
    job_handle.append(pr)
    pr.wait()

def progress_bar(i):
    if (i%4) == 0:
        sys.stdout.write('\b/')
    elif (i%4) == 1:
         sys.stdout.write('\b-')
    elif (i%4) == 2:
          sys.stdout.write('\b\\')
    elif (i%4) == 3:
          sys.stdout.write('\b|')

    sys.stdout.flush()
    time.sleep(0.2)


import threading

class start_run(threading.Thread):
    def __init__(self, cmd, path):
        threading.Thread.__init__(self)
        self.cmd = cmd
        self.path = path

    def run(self):
        pr = subprocess.Popen(self.cmd, cwd = self.path, shell=True)
        pr.wait()

def isTreadAlive(threads):
    for t in threads:
        if t.isAlive():
            return True
        return False

def run_job(cmd, path):
    print("run_job: %s" % cmd)
    logger = logging.getLogger('check_series_logger')
    print("path: %s" % path)
    logger.info("run job: %s" % cmd)
    pr = subprocess.Popen(cmd, cwd = conf.BASE , shell=True)
    pr.wait()



# multiprocessing pool version
def do_mp(start, end, kconfig, proj):
    setup_logger()
    # raise ulimit for open files
#    run_cmd('./', "ulimit -n 9999")
    print("Start tag: %s - End tag: %s" % (start, end))
    append = False
    threads = []
    for tag in tags:
        if start == str(tag):
            append = True
        if end == str(tag):
            do_tags.append(str(tag))
            break
        if append == True:
            do_tags.append(str(tag))

    print("i---------------")
    print(do_tags)
    a = zip(do_tags,do_tags[1:])

    work = []
    for i in a:
        cmd_ch = "python3 run_checker.py "
        vers = "-k %s -t %s -s %s" % (kconfig, i[0], i[1])
        cmd = cmd_ch + vers
        path_name = "build/%s/%s" % (i[0], kconfig)
        work.append((cmd,path_name))

    pool = multiprocessing.Pool(2)
    res = pool.starmap(run_job, work)
    pool.close()
    pool.join()
    report_series.do_report(do_tags, kconfig, proj)

# multithreaded version
def do(start, end):
    # raise ulimit for open files
    run_cmd('./', "ulimit -n 9999")
    print("Start tag: %s - End tag: %s" % (start, end))
    append = False
    threads = []
    for tag in tags:
        if start == str(tag):
            append = True
        if end == str(tag):
            do_tags.append(str(tag))
            break
        if append == True:
            do_tags.append(str(tag))

    a = zip(do_tags,do_tags[1:])
    for i in a:
        cmd_ch = "python3 run_checker.py "
        vers = "-k %s -t %s -s %s" % (defconfig, i[0], i[1])
        job_lst.append(cmd_ch + vers)
    for i in job_lst:
        thread = start_run(i,'.')
        threads += [thread]
        thread.start()

    cnt = 0
    while(1):
        progress_bar(cnt)
        if isTreadAlive(threads) == False:
            break
        cnt += 1
    report_series.do_report(do_tags, defconfig)
    print("series_checker done!")



parse = parser.parse_args()
#do(start,end)
do_mp(parse.start, parse.finish, parse.kconfig, parse.proj)
