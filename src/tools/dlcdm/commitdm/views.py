from django.shortcuts import render, get_object_or_404, get_list_or_404, redirect
from django.http import Http404
from django.views.generic import DetailView, ListView, View
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

from .models import Commit, Developer, FixesTag
from projects.models import Project

from projects.utils import StreamDataView, PageLinkMixin

import datetime
import os
import subprocess as sp

class PaginateMixin():
    page_kwarg = 'page'
    paginate_by = 50

    def paginate_helper(self, paginator, page_nr):
        try:
            page = paginator.page(page_nr)
        except PageNotAnInteger:
            page = paginator.page(1)
        except EmptyPage:
            page = paginator.page(paginator.num_pages)

        if page.has_previous():
            prev_url = "?{pkw}={n}".format(
                    pkw = self.page_kwarg,
                    n=page.previous_page_number())
        else:
            prev_url = None

        if page.has_next():
            next_url = "?{pkw}={n}".format(
                    pkw = self.page_kwarg,
                    n=page.next_page_number())
        else:
            next_url = None

        return page, prev_url, next_url

class CommitList(View, PaginateMixin):
    template_name = 'commitdm/commit_list.html'

    def get(self, request, prjname):
        commits = get_list_or_404(Commit, projects__name=prjname)
        paginator = Paginator(
                commits, self.paginate_by)
        page_nr = request.GET.get(self.page_kwarg)
        page, prev_url, next_url = self.paginate_helper(paginator, page_nr)

        context = {'prjname': prjname, 'paginator': paginator,
                'commit_list': page, 'next_page_url': next_url,
                'previous_page_url': prev_url}
        return render(
            request,
            self.template_name,
            context)

class CommitDetail(DetailView):
    model = Commit
    slug_field = 'chash'

class FixesList(View, PaginateMixin):
    template_name = 'commitdm/fixestag_list.html'

    def get(self, request, prjname):
        fixes = get_list_or_404(FixesTag, fixed_commit__projects__name=prjname)
        paginator = Paginator(
                fixes, self.paginate_by)
        page_nr = request.GET.get(self.page_kwarg)
        page, prev_url, next_url = self.paginate_helper(paginator, page_nr)

        context = {'prjname': prjname, 'paginator': paginator,
                'fixes_list': page, 'next_page_url': next_url,
                'previous_page_url': prev_url}
        return render(
            request,
            self.template_name,
            context)

class DeveloperDetail(View, PaginateMixin):
    template_name = 'commitdm/developer_detail.html'

    def get(self, request, prjname, slug):
        developer = get_object_or_404(
                Developer,
                slug__iexact=slug)
        commits = get_list_or_404(developer.commits, projects__name=prjname)

        paginator = Paginator(commits, self.paginate_by)
        page_nr = request.GET.get(self.page_kwarg)
        page, prev_url, next_url = self.paginate_helper(paginator, page_nr)

        context = {'prjname': prjname, 'developer': developer,
                'paginator': paginator, 'commit_list': page,
                'next_page_url': next_url, 'previous_page_url': prev_url}
        return render(
                request,
                self.template_name,
                context)

class DeveloperList(View, PaginateMixin):
    template_name = 'commitdm/developer_list.html'

    def get(self, request, prjname):
        developers = Developer.objects.filter(commits__projects__name=prjname).distinct()
        if not developers:
            raise Http404("Invalid query.")

        paginator = Paginator(
                developers, self.paginate_by)
        page_nr = request.GET.get(self.page_kwarg)
        page, prev_url, next_url = self.paginate_helper(paginator, page_nr)

        context = {'paginator': paginator, 'developer_list': page,
                'next_page_url': next_url, 'previous_page_url': prev_url, 'prjname': prjname}
        return render(
            request,
            self.template_name,
            context)

import csv
import io
from django.http import StreamingHttpResponse

class StreamCommitData(StreamDataView):
    model = Commit
    csv_fields = ["chash", "author", "authored_date", "lines_added", "lines_removed", "is_a_merge", "introduces_bugs" ]
    csv_labels = ["hash", "author", "authored_date", "lines_added", "lineds_removed", "is_a_merge", "nr_introduced_bugs" ]
    csv_additional = [None, None, None, None, None, None, "count"]
    filename = "commit_data.csv"

class StreamCheckpatchData(StreamDataView):
    model = Commit
    csv_fields = ["chash", "checkpatch_errors", "checkpatch_warnings", "is_a_merge"]
    csv_labels = ["hash", "checkpatch_errors", "checkpatch_warnings", "is_a_merge"]
    csv_additional = [None, None, None, None]
    filename = "checkpatch_data.csv"

class StreamFixesData(StreamDataView):
    queryset = FixesTag.objects.filter(dtfix__gt=datetime.timedelta(days=-1))
    csv_fields = ["fixed_commit", "fixed_commit", "fixed_commit", "intro_hash", "intro_commit", "intro_commit", "intro_commit", "dtfix"]
    csv_labels = ["fixed_commit__hash", "fixed_commit__author", "fixed_commit__authored_date", "intro_hash", "intro_commit__hash", "intro_commit__author", "intro_commit__authored_date", "time_to_fix"]
    csv_additional = ["chash", "author", "authored_date", None, "chash", "author", "authored_date", "days"]
    filename = "fixes_data.csv"
    commit_prefix = "fixed_commit__"

class StreamDeveloperData(StreamDataView):
    model = Developer
    csv_fields = ["name", "commits", "signed_commits", "reviewed_commits", "acked_commits", "tested_commits", "reported_commits"]
    csv_labels = ["name", "commits", "signed_commits", "reviewed_commits", "acked_commits", "tested_commits", "reported_commits"]
    csv_additional = [None, "count", "count", "count", "count", "count", "count"]
    filename = "developer_data.csv"
    commit_prefix = "commits__"

class StreamIndividualDeveloperData(View):
    def get(self, request, prjname, slug, from_date=None, to_date=None, year=None, month=None):
        developer = get_object_or_404(
                Developer,
                slug__iexact=slug)

        if from_date and to_date:
            tmp = from_date.split("-")
            try:
                start_date = datetime.date(int(tmp[0]), int(tmp[1]), int(tmp[2]))
            except ValueError as err:
                raise Http404("Invalid Start Date: {}".format(err))

            tmp = to_date.split("-")
            try:
                end_date =  datetime.date(int(tmp[0]), int(tmp[1]), int(tmp[2]))
            except ValueError as err:
                raise Http404("Invalid End Date: {}".format(err))

            commits = developer.commits.filter(projects__name=prjname, authored_date__range=(start_date, end_date)).distinct()
        elif year and month:
            commits = developer.commits.filter(projects__name=prjname, authored_date__year=year, authored_date__month=month).distinct()
        else:
            commits = get_list_or_404(developer.commits, projects__name=prjname)

        def stream():
            buffer_ = io.StringIO()
            writer = csv.writer(buffer_)
            writer.writerow(["hash", "author", "authored_date", "is_a_merge"])
            for commit in commits:
                writer.writerow([commit.chash, commit.author.name, commit.authored_date, commit.is_a_merge])
                buffer_.seek(0)
                data = buffer_.read()
                buffer_.seek(0)
                buffer_.truncate()
                yield data

        response = StreamingHttpResponse(
                stream(), content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="commits_{}_data.csv"'.format(slug)
        return response

class StreamStableFixTime(View):
    def get(self, request, prjname, from_version, to_version, ref_version):
        cur_dir = os.getenv("PWD")
        project = Project.objects.get(name=prjname)
        os.chdir(project.repo_path)

        ref_hash = sp.getoutput('git log -1 --pretty=format:"%H" {}'.format(ref_version.replace("_",".")))

        vcommits = sp.getoutput('git log --pretty=format:"%H" {0}..{1}'.format(from_version.replace("_", "."), to_version.replace("_", ".")))
        os.chdir(cur_dir)

        ref_obj = get_object_or_404(Commit, chash=ref_hash)

        filter_dict = {
                   'projects__name': prjname,
                   'chash__in': vcommits.split(),
                   }

        objs = Commit.objects.filter(**filter_dict).distinct()

        def stream():
            buffer_ = io.StringIO()
            writer = csv.writer(buffer_)
            writer.writerow(["hash", "dt", "changed_directories"])
            for commit in objs:
                delta = commit.authored_date - ref_obj.authored_date
                writer.writerow([commit.chash, delta.days, commit.changed_dirs.replace(",", "")])
                buffer_.seek(0)
                data = buffer_.read()
                buffer_.seek(0)
                buffer_.truncate()
                yield data

        response = StreamingHttpResponse(
                stream(), content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="stable_fix_time.csv"'
        return response
