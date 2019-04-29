#!/usr/bin/env python3
import os
import sys
import re
import subprocess as sp


if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "dlcdm.settings")
    try:
        import django
        django.setup()
        from commitdm.models import Commit, Tag
        from projects.models import Project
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

    for prj in Project.objects.all():
        cur_dir = os.getenv("PWD")
        os.chdir(prj.repo_path)

        prj_tags = sp.getoutput("git tag").split()

        for t in reversed(prj_tags):

            newt = Tag(tag=t, project=prj)
            newt.save()

            vhashes = sp.getoutput('git log --format="%H" {}'.format(t)).split()
            for h in vhashes:
                try:
                    tmpc = Commit.objects.get(chash=h)
                    newt.commits.add(tmpc)
                except:
                    print("Could not find: {}".format(h))
            newt.save()

        os.chdir(cur_dir)
