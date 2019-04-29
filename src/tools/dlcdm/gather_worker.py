
import threading
import subprocess as sp
from datetime import date, timedelta
import re
import os 
import sys 

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "dlcdm.settings")
import django
from commitdm.models import Affiliation, Aliases, Commit, Developer, FixesTag
from projects.models import Project
from django.template.defaultfilters import slugify

class Worker(threading.Thread):

    def __init__(self, name, job_queue, project, domainmap):
        threading.Thread.__init__(self)
        self.name = name
        self.job_queue = job_queue
        self.project = project
        self.domainmap = domainmap

    def process_commit(self, line): 
        tmp = line.split(";|;")
        if not len(tmp) >= 3: 
            print("a weird commit: {0}".format(line)) 
            return True, None, None, None, None, None, None
        else: 
            cur_commit = tmp[0].split(" ")[1].strip()
            cur_subj = tmp[1].strip()
            cur_author = tmp[2].strip().replace('"', '').replace(',', '')
            cur_email = tmp[3].strip()
            tmp_date = tmp[4].strip().split("-")
            auth_date = date(int(tmp_date[0]), int(tmp_date[1]), int(tmp_date[2]))
            tmp_date = tmp[5].strip().split("-")
            com_date = date(int(tmp_date[0]), int(tmp_date[1]), int(tmp_date[2]))
            return False, cur_commit, cur_subj, cur_author, cur_email, auth_date, com_date

    def get_company_from_domain(self, domain):
        try:
            return self.domainmap[domain]
        except KeyError:
            return domain

    def check_affiliation(self, developer, email):
        # check if developers affiliation already in DB:
        if not Affiliation.objects.filter(email=email):
            try:
                company = self.get_company_from_domain(email.split("@")[1])
            except IndexError:
                company = email
                print("Weired e-mail format: {}".format(email))
            new_aff = Affiliation(email=email, company=company)

            new_aff.developer = developer
            try:
                new_aff.save()
            except django.db.utils.IntegrityError:
                print("someone was faster: {} already in DB".format(email))

    def check_developer(self, name, email):
        # check if developers name is an alias:
        if Aliases.objects.filter(alias=name): # author not in database yet!
            tmp_alias = Aliases.objects.get(alias=name)
            dev_name = tmp_alias.name
        else:
            dev_name = name

        # check if author already in DB:
        if not Developer.objects.filter(name=dev_name): # author not in database yet!
            slug = slugify(dev_name)
            count = 1
            tmp_slug = slug
            while not count == 0:
                if not Developer.objects.filter(slug__iexact=tmp_slug) and not tmp_slug=="":
                    if tmp_slug != slug:
                        print("Using slug {} instead of {}!".format(tmp_slug, slug))
                    slug=tmp_slug
                    count = 0
                else:
                    tmp_slug = slug + str(count)
                    count += 1

            new_dev = Developer(name=dev_name, slug=slug, score=0)
            try:
                new_dev.save()
            except django.db.utils.IntegrityError:
                print("someone was faster: {} already in DB".format(dev_name))

        try:
            dev = Developer.objects.get(name=dev_name)
        except:
            print("ERROR with Developer: '{}'".format(dev_name))
        self.check_affiliation(dev, email)

        return dev_name

    def process_tag(self, commit_hash, line, cur_commit, tag):
        if tag == "reviewed_by":
            tag_regex = r'[Rr][Ee][Vv][Ii][Ee][Ww][Ee][Dd][-]*[Bb][Yy]: '
        elif tag == "reported_by":
            tag_regex = r'[Rr][Ee][Pp][Oo][Rr][Tt][Ee][Dd][-]*[Bb][Yy]: '
        elif tag == "signed_off":
            tag_regex = r'[Ss][Ii][Gg][Nn][Ee][Dd][-]*[Oo][Ff]*[-]*[Bb][Yy]: '
        elif tag== "acked_by":
            tag_regex = r'[AA][Cc][Kk][Ee][Dd][-]*[Bb][Yy]: '
        elif tag == "tested_by":
            tag_regex = r'[Tt][Ee][Ss][Tt][Ee][Dd][-]*[Bb][Yy]: '
        else:
            print("Unkown Tag: {}", tag)
            return

        tag_author = re.split(tag_regex, line)[1].strip().replace('"','').replace(',','').replace('>','').split(" <")
        if len(tag_author) == 2:
            author_name = self.check_developer(tag_author[0], tag_author[1])
            tmp_dev = Developer.objects.get(name=author_name)
            tmp_c = Commit.objects.get(chash=commit_hash)

            tmp_c.add_to_tag(tag, tmp_dev)
            tmp_c.save()
        else:
            print("Skipped tag, could not parse tag-line: {}".format(line))

    def process_lchange(self, line, commit_hash):
        changes = line.split(",")
        for change in changes:
            if re.search("insertion", change):
                 tmp_c = Commit.objects.get(chash=commit_hash)
                 tmp_c.lines_added += int(change.strip().split(" ")[0])
                 tmp_c.is_a_merge=False
                 tmp_c.save()
            if re.search("deletion", change):
                 tmp_c = Commit.objects.get(chash=commit_hash)
                 tmp_c.lines_removed += int(change.strip().split(" ")[0])
                 tmp_c.is_a_merge=False
                 tmp_c.save()

    def process_fixes(self, line, fix_hash):
        fix_line = line.split(" ")

        if len(fix_line) < 2:
            print("ERROR: failed to get intro hash from '{0}'".format(fix_line))
            return

        if fix_line[1] == "commit" or fix_line[1] == "Commit" \
           or fix_line[1] == "Fixes:" or fix_line[1] == "fixes:":
            try:
                intro_hash = fix_line[2]
            except:
                print("INFO: No hash for Fixes: tag found")
                intro_hash = "Not available!"
        else:
            intro_hash = fix_line[1]

        fix_commit = Commit.objects.get(chash=fix_hash)
        new_fix = FixesTag(fixed_commit=fix_commit, intro_hash=intro_hash, dtfix=timedelta(-1), is_cve=False, is_external_url=False)
        new_fix.save()


    def process_new_commit(self, chash, project):
        try:
            commit_content = sp.check_output(['git', 'log', '--date=short', '--stat', '--dirstat', '-M', '--pretty=format:"commit %H;|; %s;|; %an;|; %ae;|; %ad;|; %cd %n%B"', '-1', chash]).decode("utf-8", "ignore")
        except:
            print("sp.check_output() returned error code on commit: {}".format(chash))
            return

        lines = commit_content.split('\n')

        ret, cur_commit, cur_subj, cur_author, cur_email, auth_date, com_date = self.process_commit(lines[0])

        author_name = self.check_developer(cur_author, cur_email)
        tmp_dev = Developer.objects.get(name=author_name)

        new_c = Commit(chash=cur_commit,
                       is_a_merge=True,
                       subject=cur_subj[:100],
                       message="\n".join(lines[1:]),
                       author = tmp_dev,
                       authored_date=auth_date,
                       commited_date=com_date,
                       lines_added=0,
                       lines_removed=0,
                       checkpatch_output="",
                       checkpatch_errors=0,
                       checkpatch_warnings=0
                       )
        new_c.save()
        new_c.projects.add(project)
        new_c.save()

        dirs = []
        files = []

        for line in lines[1:]:
            if line:
                if re.search("\A[Ss][Ii][Gg][Nn][Ee][Dd][-]*[Oo][Ff]*[-]*[Bb][Yy]: ", line.strip()):
                    self.process_tag(cur_commit, line, cur_commit, "signed_off")
                if re.search("\A[Rr][Ee][Vv][Ii][Ee][Ww][Ee][Dd][-]*[Bb][Yy]: ", line.strip()):
                    self.process_tag(cur_commit, line, cur_commit, "reviewed_by")
                if re.search("\A[Rr][Ee][Pp][Oo][Rr][Tt][Ee][Dd][-]*[Bb][Yy]: ", line.strip()):
                    self.process_tag(cur_commit, line, cur_commit, "reported_by")
                if re.search("\A[Tt][Ee][Ss][Tt][Ee][Dd][-]*[Bb][Yy]: ", line.strip()):
                    self.process_tag(cur_commit, line, cur_commit, "tested_by")
                if re.search("\A[AA][Cc][Kk][Ee][Dd][-]*[Bb][Yy]: ", line.strip()):
                    self.process_tag(cur_commit, line, cur_commit, "acked_by")
                if re.search("file[s]* changed, ", line.strip()):
                    self.process_lchange(line, cur_commit)
                if re.search("\A[0-9]*.[0-9]%\s", line.strip()):
                    try:
                        dirs.append(line.split("% ")[1])
                    except:
                        print("Unable to append dir: {0}".format(line))
                if re.search("\A[\w\/\.\_\-]*\s\|\s[0-9]*\s[+]*[-]*", line.strip()):
                    try:
                        files.append(line.split("|")[0].strip())
                    except:
                        print("Unable to append file: {0}".format(line))
                if re.search("\A[Ff][Ii][Xx][Ee][Ss]:", line.strip()):
                    self.process_fixes(line, cur_commit)

        new_c = Commit.objects.get(chash=cur_commit)
        new_c.changed_dirs = ", ".join(dirs)
        new_c.changed_files = ", ".join(files)
        new_c.save()

    def run(self):

        nextjob = {}

        cur_dir = os.getenv("PWD")
        os.chdir(self.project.repo_path)

        while not 'terminate' in nextjob:
            nextjob = self.job_queue.get(True)
            if 'commit' in nextjob:
                if not Commit.objects.filter(chash=nextjob['commit']): # commit not in database yet!
                    self.process_new_commit(nextjob['commit'], self.project)
                else:
                    projects = Commit.objects.get(chash=nextjob['commit']).projects.all()
                    if not self.project in projects:
                        commit = Commit.objects.get(chash=nextjob['commit'])
                        commit.projects.add(self.project)
                        commit.save()
            else:
                break

        os.chdir(cur_dir)
        print("{} done.".format(self.name))
