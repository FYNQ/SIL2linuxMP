#!/usr/bin/env python3
import os
import sys
import argparse
import subprocess as sp

import threading
import queue

import re

import pylibmc

def read_domainmap_file(filename):
    domainmap = dict()
    linecounter = 0
    with open(filename) as fp:
        for line in fp:
            if not re.search("^#", line):
                pair = line.split(";")
                if len(pair) == 2:
                    domainmap[pair[0].strip()] = pair[1].strip()
                else:
                    print("ERROR: the aliases file has problem! (line nr. {0})".format(linecounter))
                linecounter += 1

    return domainmap

def read_config_file(filename):
    linecounter = 0
    with open(filename) as fp:
        for line in fp:
            pair = line.split(";")
            name = pair[0].strip()
            alias = pair[1][:-1].strip()
            #print(name, ":", alias)
            if not (Aliases.objects.filter(alias=alias) or Aliases.objects.filter(alias=name)): # alias not in database yet!
                try:
                    new_alias = Aliases(alias=alias, name=name)
                    new_alias.save()
                except:
                    print("ERROR: already got alias: {}".format(name))
            linecounter += 1

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "dlcdm.settings")
    try:
        import django
        django.setup()
        from commitdm.models import Affiliation, Aliases, Commit, Developer, FixesTag, Project
        from django.template.defaultfilters import slugify
    except ImportError:
        # The above import may fail for some other reason. Ensure that the
        # issue is really that Django is missing to avoid masking other
        # exceptions on Python 2.
        try:
            import django
        except ImportError:
            raise ImportError(
                "Couldn't import Django. Are you sure it's installed and "
                "available on your PYTHONPATH environment variable? Did you "
                "forget to activate a virtual environment?"
            )
        raise


    parser = argparse.ArgumentParser(description='Gather DLC data.')
    parser.add_argument("-c", "--check_patch", help="Gather checkpatch.pl data for existing commits",
            action="store_true")

    args = parser.parse_args()

    if args.check_patch:
        import checkpatch_worker as worker
    else:
        import gather_worker as worker


    num_threads = 10

    queue_size = 500
    job_queue = queue.Queue(queue_size)

    dmap = read_domainmap_file("domain-map")

    projects = Project.objects.all()

    for prj in projects:
        print("PROJECT: {}".format(prj.name))

        if prj.alias_file:
            read_config_file(prj.alias_file)


        thread_id = 1
        worker_t = []
        exit_flag = 0

        #Next start a couple of worker threads
        for thread_id in range(0, num_threads):
            tName = "Worker" + str(thread_id)
            print(tName)
            t = worker.Worker(tName, job_queue, prj, dmap)
            t.daemon = True
            t.start()
            worker_t.append(t)

        cur_dir = os.getenv("PWD")
        os.chdir(prj.repo_path)

        sp.getoutput("git remote update >> update.out 2>> update.err")
        sp.getoutput("git reset --hard origin/master >> update.out 2>> update.err")

        if args.check_patch:
            commits = [ c.chash for c in Commit.objects.all() ]
        else:
            commits = sp.getoutput('git log --format="%H" {0}'.format(prj.git_params)).split()

        for c in commits:
            job_queue.put(dict({"commit": c}), block=True)

        for _ in worker_t:
            job_queue.put(dict({"terminate": True}))

        for t in worker_t:
            t.join()

#flush job-queue -- just in case!
        while True:
            if not job_queue.empty():
                nextjob = job_queue.get(False)
                print(nextjob)
            else:
                break

        print("all done!")

        os.chdir(cur_dir)

    # Now, that the database was updated, we want to flush the cached
    # objects in memcached as they are outdated.
    mc = pylibmc.Client(['127.0.0.1:11211'])
    mc.flush_all()
