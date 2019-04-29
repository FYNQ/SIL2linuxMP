#!/usr/bin/env python3
import os
import sys
import re
import subprocess as sp

def process_fixes(fix):

    if re.match("[0-9a-z]{40}", fix.intro_hash):
        tmp_hash = fix.intro_hash[:40] # valid hash
    elif re.match("[0-9a-z]{7}", fix.intro_hash):
        tmp_hash = fix.intro_hash[:7] # short hash
    elif re.match("http[s]*://", fix.intro_hash): # URL
        fix.is_external_url=True
        fix.save()
        return
    elif re.match("CVE-[0-9]{4}-[0-9]{4}[0-9]*", fix.intro_hash): # CVE
        fix.is_cve=True
        fix.save()
        return
    else:
        print("INVALID hash: {}".format(fix.intro_hash))
        return

    if tmp_hash:
        try:
            intro_hash = sp.getoutput('git log {0} --format="%H" -1'.format(tmp_hash))
        except:
            print("ERROR: failed to find intro hash in git using Fixes: '{0}'".format(fix.intro_hash))
            return

        try:
            intro_commit = Commit.objects.get(chash=intro_hash)
        except:
            print("ERROR: intro hash not in DB (Fixes: '{0}')".format(intro_hash))
            return

        fix.intro_hash = intro_hash
        fix.intro_commit = intro_commit
        fix.dtfix = fix.fixed_commit.authored_date - intro_commit.authored_date
        fix.is_cve=False
        fix.is_external_url=False
        fix.save()

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "dlcdm.settings")
    try:
        import django
        django.setup()
        from commitdm.models import Commit, FixesTag, Project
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

    django.setup()

    fixes = FixesTag.objects.filter(intro_commit__isnull=True)

    for fix in fixes:
        prj = fix.fixed_commit.projects.first()
        cur_dir = os.getenv("PWD")
        os.chdir(prj.repo_path)

        process_fixes(fix)

        os.chdir(cur_dir)
