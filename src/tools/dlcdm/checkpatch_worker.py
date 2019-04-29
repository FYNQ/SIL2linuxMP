
import threading
import subprocess as sp
from datetime import date, timedelta
import re
import os 
import sys 

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "dlcdm.settings")
import django
from commitdm.models import Affiliation, Aliases, Commit, Developer, FixesTag, Project
from django.template.defaultfilters import slugify

class Worker(threading.Thread):

    def __init__(self, name, job_queue, project):
        threading.Thread.__init__(self)
        self.name = name
        self.job_queue = job_queue
        self.project = project

    def run(self):

        nextjob = {}

        cur_dir = os.getenv("PWD")
        os.chdir(self.project.repo_path)
        try:
            scriptsdir = os.listdir('scripts/')
        except:
            scriptsdir = []

        if "checkpatch.pl" in scriptsdir:

            while not 'terminate' in nextjob:
                nextjob = self.job_queue.get(True)
                if 'commit' in nextjob:
                    c_up = Commit.objects.get(chash=nextjob['commit'])
                    if not (c_up.is_a_merge or c_up.checkpatch_errors or c_up.checkpatch_warnings):
                        cp_total = sp.getoutput('git log -p -1 {} | scripts/checkpatch.pl | grep total'.format(nextjob['commit']))

                        try: 
                            c_up.checkpatch_errors = int(cp_total.split(",")[0].split(" ")[1])
                            c_up.checkpatch_warnings = int(cp_total.split(",")[1].split(" ")[1])
                        except:
                            print(cp_total)
                            c_up.checkpatch_errors = 0
                            c_up.checkpatch_warnings = 0
                        cp_out = ""
                        if c_up.checkpatch_errors or c_up.checkpatch_warnings:
                            cp_out = sp.getoutput('git log -p -1 {} | scripts/checkpatch.pl'.format(nextjob['commit']))
                        c_up.checkpatch_output = cp_out
                        c_up.save()
                else:
                    break

        else:
            while not 'terminate' in nextjob:
                nextjob = self.job_queue.get(True)
            print("No checkpatch.pl for this project!")

        os.chdir(cur_dir)
        print("{} done.".format(self.name))
