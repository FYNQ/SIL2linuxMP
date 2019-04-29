#!/usr/bin/env python3
import os
import sys
import optparse

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "dlcdm.settings")
    try:
        import django
        django.setup()
        from commitdm.models import Project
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

    parser = optparse.OptionParser()

    parser.add_option("-p", "--project_name", dest="project_name", type="string",
                      help=("Name of the project the commit shall be contributed to."))
    parser.add_option("-r", "--repo_path", dest="repo_path", type="string",
                      help=("Absolute path of the GIT repository."))
    parser.add_option("-g", "--git-params", dest="git_params", type="string",
                      help=("Additional Parameters for GIT."))
    parser.add_option("-a", "--alias-file", dest="aliasfile", type="string",
                      help=("Developer Ailases information."))
    parser.add_option("-s", "--subsys-file", dest="subsys_file", type="string",
                      help=("File containing the subsystem descriptions."))

    parser.set_defaults(repo_path="./")
    parser.set_defaults(git_params="")
    parser.set_defaults(aliasfile="")
    parser.set_defaults(subsys_file="")
    parser.set_defaults(project_name="")
    opts, args = parser.parse_args()

    if not opts.project_name:
        print("You must specify a project name!")
        sys.exit()

    if not Project.objects.filter(name=opts.project_name):
        print("New Project Succesfully added: {}".format(opts.project_name))
        prj = Project(name=opts.project_name,
                repo_path=opts.repo_path,
                alias_file=opts.aliasfile,
                subsys_file=opts.subsys_file,
                git_params=opts.git_params)
        prj.save()

    else:
        print("Project already exists!")

    prj = Project.objects.get(name=opts.project_name)
    print("Project Name: {}".format(prj.name))
    print("Repo Path: {}".format(prj.repo_path))
    print("Alias File: {}".format(prj.alias_file))
    print("Subsys File: {}".format(prj.subsys_file))
    print("GIT log additional parameters: {}".format(prj.git_params))
