import os
import argparse
import subprocess
import conf as conf
import sys
import logging

sys.path.append('checker')
import check_patch as cp
import report
import wget
import codecs

from git import Repo
from unidiff import PatchSet

command = []

parser = argparse.ArgumentParser(description='Linux kernel patch checker')

parser.add_argument('-t', action='store', dest='tag',
                    help='git tag')

parser.add_argument('-k', action='store', dest='kconfig',
                    help='kernel config')

parser.add_argument('-p', action='store_false', dest='patch', required=False,
                    help='patch to verify')

parser.add_argument('-s', action='store', dest='series', required=False,
                    help='create patch series')


def do_fix(fpath, _line):
    line = _line.decode('utf-8').split(' ')
    fname = line[0]
    if len(fname) > 0:
        print("fix utf-8: %s" % (fpath + fname[1:-1]))
        f = codecs.open(fpath + fname[1:-1], "r",encoding='utf-8',\
                                                errors='replace')
        inbuf = f.read()
        f.close()
        fout = codecs.open(fpath + fname[1:-1], "w",encoding='utf-8', \
                                                   errors='replace')
        fout.write(inbuf)
        fout.close()

def fix_utf(ftype, fpath):
    cmd = "find -iname \"*." + ftype + "\"  -not -path .git | xargs isutf8"
    process = subprocess.Popen(cmd, cwd = fpath, shell=True,
                           stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE)

    # wait for the process to terminate
    for line in process.stdout: do_fix(fpath, line)
    errcode = process.returncode



def setup_logger(tag, kconfig, level):
    log_file = 'build/%s/%s/build.log' % (tag, kconfig)
    logging.basicConfig(filename=log_file, level=logging.INFO, \
                            format='%(asctime)s %(message)s',  \
                            datefmt='%m/%d/%Y %I:%M:%S %p')
    logger = logging.getLogger('PIC_logger')
    logger.setLevel(logging.INFO)
#    logger.addHandler(logging.FileHandler(log_file))
    logger.info('PIC::PatchImpactChecker::LOG')


def check_env():
    print("Check environment setup!")
    gcc_dir = conf.BASE + '/gcc-' + conf.GCC_VER
    if not os.path.isdir(conf.BASE + '/gcc-' + conf.GCC_VER):
        gcc_name = "/gcc-" + conf.GCC_VER + ".tar.gz"
        url = "https://ftp.gnu.org/gnu/gcc/" + "gcc-" + conf.GCC_VER + gcc_name
        print("Download gcc from url: %s" % url)
        wget.download(url, conf.BASE)
        cmd = "tar -xf " + conf.BASE + '/gcc-' + conf.GCC_VER + ".tar.gz"
        print("Extract: %s" % cmd)
        pr = subprocess.Popen(cmd, cwd = conf.BASE, shell = True)
        pr.wait()
        cmd = "cp " + gcc_dir + "/../src/gcc_struct.cc " + gcc_dir + '/gcc'
        pr = subprocess.Popen(cmd, cwd = gcc_dir, shell = True)
        pr.wait()
        pr = subprocess.Popen(cmd, cwd = gcc_dir + '/gcc', shell = True)
        pr.wait()
        cmd = "gcc -g -I`gcc -print-file-name=plugin`/include "
        cmd =  cmd + "-fpic -shared -o structsizes.so gcc_struct.cc"
        print("Compile GCC C plugin")
        pr = subprocess.Popen(cmd, cwd = gcc_dir + '/gcc', shell = True)
        pr.wait()


    if not os.path.isdir(conf.BASE + '/gcc-python-plugin'):
        dst = conf.BASE + '/gcc-python-plugin'
        print("\nClone gcc-python-plugin")
        repo = Repo.clone_from(conf.PPLUGIN_URL, dst, branch='master')
        _cwd = conf.BASE + "/gcc-python-plugin"
        cmd = "git checkout " + conf.PPLUGIN_COMMIT
        pr = subprocess.Popen(cmd, cwd = _cwd, shell = True)
        cmd = "make PYTHON=python3 PYTHON_CONFIG=python3-config"
        pr = subprocess.Popen(cmd, cwd = _cwd, shell = True)
        pr.wait()

    if not os.path.isdir(conf.BASE + '/sparse'):
        print("Clone sparse")
        repo = Repo.clone_from(conf.SPARSE_URL, conf.BASE + '/sparse', branch='master')

        cmd = "git checkout " + conf.SPARSE_COMMIT
        pr = subprocess.Popen(cmd, cwd = conf.BASE + '/sparse', shell = True)

        cmd = 'patch -p1<../src/extract.diff'
        print("Patch sparse")
        pr = subprocess.Popen(cmd, cwd = conf.BASE + '/sparse', shell = True)
        pr.wait()
        pr = subprocess.Popen('make', cwd = conf.BASE + '/sparse', shell = True)
        stdout, stderr = pr.communicate()
        print(pr.stdout)
        pr.wait()


    if not os.path.isdir(conf.LINUX_SRC):
        print("Clone Linux Kernel")
        repo = Repo.clone_from(conf.LINUX_URL, conf.LINUX_SRC, branch='master')

    print("Done")

def is_patched(path, fname):
    cmd = "patch -N --dry-run --silent -p1<../../../../src/Makefile.diff"
    pr = subprocess.Popen(cmd, cwd = path, shell = True, stdout=subprocess.PIPE)
    pr.wait()
    return (pr.returncode)


def write_plg_cmd(linux_path, proj_path):
    f = open(linux_path + '/out_path.txt','w')
    f.write(proj_path)
    f.close()

def main(parse):
    do_build_config = False
    do_build_commit = False
    check_env()
    print("Prepare ...")
    if parse.patch == None:
        print("Missing -p option to define a patch\n")
        return
#    else:
#        if not os.path.isfile(parse.patch):
#            print("Could not find file: %s" % parse.patch)
#            return

    repo = Repo(conf.LINUX_SRC)
    if parse.tag == None:
        print("Current checkout out linux kernel version will be used!")
        print("Source directory: %s" % conf.LINUX_SRC)

        out_dir_commit = str(repo.head.commit)

    elif parse.tag != None:
        out_dir_commit = parse.tag

    if parse.kconfig == None:
        out_dir_config = '/defconfig'
    else:
        command.append('make ' + parse.kconfig)
        out_dir_config = '/' + parse.kconfig

    if not os.path.isdir(conf.LOG_BASE + out_dir_commit):
        os.makedirs(conf.LOG_BASE + out_dir_commit)
        do_build_commit = True
    else:
        do_build_commit = False


    if not os.path.isdir(conf.LOG_BASE + out_dir_commit + out_dir_config):
        os.makedirs(conf.LOG_BASE + out_dir_commit + out_dir_config)
        do_build_config = True
    else:
        do_build_config = False


    setup_logger(parse.tag, parse.kconfig, 0)
    if parse.series != None:
        # multiple file patch series
        pdir = "../build/%s/%s/diff/series/" % (parse.tag, parse.kconfig)
        cmd_pdir = "mkdir -p %s" % pdir
        pr = subprocess.Popen(cmd_pdir, cwd = conf.BASE + '/linux-stable', shell = True)
        pr.wait()
        cmd = "git format-patch %s..%s -o %s > /dev/null" % (parse.tag, parse.series, pdir )
        print("do cmd: %s" % cmd)
        pr = subprocess.Popen(cmd, cwd = conf.BASE + '/linux-stable', shell = True)
        pr.wait()
        pdir = "build/%s/%s/diff/series/" % (parse.tag, parse.kconfig)
        fix_utf('patch', pdir)

    if do_build_config == True or do_build_commit == True:
        print("Clone to working directory")
        proj_path = "%s/build/%s/%s/" % (conf.BASE, parse.tag, parse.kconfig)
        linux_path = "%s/build/%s/%s/linux-stable" % (conf.BASE, parse.tag, parse.kconfig)
        cmd = "git clone %s %s > /dev/null" % (conf.BASE + '/linux-stable', linux_path)
        # reset linux tree
        pr = subprocess.Popen(cmd, cwd = proj_path, shell = True)
        pr.wait()
        write_plg_cmd(linux_path, proj_path)
        if parse.tag != None:
            cmd = "git checkout %s" % parse.tag
            print(cmd)
            pr = subprocess.Popen(cmd, cwd = linux_path, shell = True)
            pr.wait()
            cmd = "patch -p1<%s/src/checker.diff" % conf.BASE
            pr = subprocess.Popen(cmd, cwd = linux_path, shell = True)
            pr.wait()
            print("Check if patch Makefile applies")
            fname = "%s/src/Makefile.diff" % conf.BASE
            if is_patched(linux_path, fname) == 0:
                print("Patch Makefile")
                cmd = "patch -p1<%s" % fname
                pr = subprocess.Popen(cmd, cwd = linux_path, shell = True)
                pr.wait()

            cmd = "cp %s/src/%s %s/arch/x86/configs/" % \
                        (conf.BASE, parse.kconfig, linux_path)
            pr = subprocess.Popen(cmd, cwd = linux_path, shell = True)
            pr.wait()
            cmd = "make %s" % (parse.kconfig)
            pr = subprocess.Popen(cmd, cwd = linux_path, shell = True)
            pr.wait()
            fix_utf("c",  linux_path)
            fix_utf("h",  linux_path)
        else:
            exit()
        cur_dir = conf.BASE + '/checker/'
        command.append('make clean')
        if parse.kconfig == None:
            command.append('make defconfig')
        else:
            command.append('make ' + parse.kconfig)

        cmd = 'make j=1 CC=\'gcc -fplugin=' + conf.PPLUGIN + ' '
        cmd = cmd + '-fplugin-arg-python-script=' + conf.FPLUGIN_ARG + '\' '
        cmd = cmd + 'C=2 CHECK=\'' + conf.CHECK + '\''
#        cmd = cmd + 'C=2 CHECK=\'' + conf.CHECK + '\' 2> /dev/null'
        command.append(cmd)
        command.append('make clean')
        cmd = 'make j=1 CC=\'gcc -fplugin=' + conf.CPLUGIN + ' '
        cmd = cmd + '-fplugin-arg-structsizes-log='
        cmd = cmd + conf.LOG_BASE
#        cmd = cmd + out_dir_commit + out_dir_config + '/struct_def.log' + '\' 2> /dev/null'
        cmd = cmd + out_dir_commit + out_dir_config + '/struct_def.log' + '\''
        command.append(cmd)

        print("Run ...")
        print(command)
        for cmd in command:
            process = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, cwd=linux_path)
            stdout, stderr = process.communicate()
            print(process.stdout)
            process.wait()
        checker = cp.cp(conf.LOG_BASE + out_dir_commit + out_dir_config)
        if parse.series == None:
            checker.evaluate("blub", parse.patch)
        else:
            path = os.getcwd()
            pname = "build/%s/%s/diff/series/" % (parse.tag, parse.kconfig)
            print(pname)
            checker.evaluate("blub", pname)
            report.do_report(parse.tag, parse.kconfig)

    else:
        print("Analyze Patch!")
        checker = cp.cp(conf.LOG_BASE + out_dir_commit + out_dir_config)
        if parse.series == None:
            checker.evaluate("blub", parse.patch)
        else:
            path = os.getcwd()
            pname = "build/%s/%s/diff/series/" % (parse.tag, parse.kconfig)
            checker.evaluate("blub", pname)
            report.do_report(parse.tag, parse.kconfig)


if conf.DEBUG == False:
    parse = parser.parse_args()
    main(parse)
else:
    path = '/home/markus/work_ot/SIL2LinuxMP/src/tools/gcc/investigation/patch_impact_checker/build/v4.10/tinyconfig/'
    patch = '/home/markus/work_ot/SIL2LinuxMP/src/tools/gcc/investigation/patch_impact_checker/tests/v4.10_v4.11-rc1.diff'
    checker = cp.cp(path)
    checker.evaluate("blub", patch)

