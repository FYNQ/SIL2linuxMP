from django.http import Http404
from django.views.generic import View
from django.shortcuts import get_object_or_404, get_list_or_404
import csv
import io
import datetime
import subprocess as sp
from django.http import StreamingHttpResponse, HttpResponse
import os

from django.core.exceptions import ImproperlyConfigured
from .models import Project

class StreamDataView(View):
    model = None
    queryset = None
    csv_fields = []
    csv_labels = []
    csv_additional = []
    filename = None
    commit_prefix = ''
    cache_path ="/tmp/csv_cache"
    try_cached = True
 
    def build_csv_row(self, obj, index):
        if not self.csv_additional[index]:
            return obj.__getattribute__(self.csv_fields[index])
        else:
            if callable(obj.__getattribute__(self.csv_fields[index]).__getattribute__(self.csv_additional[index])):
                    return obj.__getattribute__(self.csv_fields[index]).__getattribute__(self.csv_additional[index]).__call__()
            else:
                    return obj.__getattribute__(self.csv_fields[index]).__getattribute__(self.csv_additional[index])

    def get(self, request, prjname, from_date=None, to_date=None, year=None, month=None, from_version=None, to_version=None):

        if from_date and to_date:
            cache_path = self.cache_path + "/" + prjname + "/" + from_date + "/" + to_date + "/"
        elif year and month:
            cache_path = self.cache_path + "/" + prjname + "/" + year + "/" + month + "/"
        elif from_version and to_version:
            cache_path = self.cache_path + "/" + prjname + "/" + from_version + "/" + to_version + "/"
        else:
            cache_path = self.cache_path + "/" + prjname + "/"

        cache_file = cache_path + self.filename
        
        if not os.path.isfile(cache_file) or not self.try_cached:
            os.makedirs(cache_path, exist_ok=True)

            if self.model is None and self.queryset is None:
                raise ImproperlyConfigured(
                    "Either model or queryset need to be configured "
                    "for {}".format(self.__class__.__name__))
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

                commit_prefix = self.commit_prefix
                filter_dict = {
                                    commit_prefix + 'projects__name': prjname,
                                    commit_prefix + 'authored_date__range': (
                                        start_date, end_date
                                        )
                                }


                if self.model is not None:
                    objs = self.model.objects.filter(**filter_dict).distinct()
                else:
                    objs = self.queryset.filter(**filter_dict).distinct()
            elif year and month:
                commit_prefix = self.commit_prefix
                filter_dict = {
                                    commit_prefix + 'projects__name': prjname,
                                    commit_prefix + 'authored_date__year': year,
                                    commit_prefix + 'authored_date__month': month,
                                }
                if self.model is not None:
                    objs = self.model.objects.filter(**filter_dict).distinct()
                else:
                    objs = self.queryset.filter(**filter_dict).distinct()
            elif from_version and to_version:
                commit_prefix = self.commit_prefix

                cur_dir = os.getenv("PWD")
                project = Project.objects.get(name=prjname)
                os.chdir(project.repo_path)
                vcommits = sp.getoutput('git log --pretty=format:"%H" {0}..{1}'.format(
                     from_version.replace("_","."),
                     to_version.replace("_",".")))
                os.chdir(cur_dir)

                filter_dict = {
                            commit_prefix + 'projects__name': prjname,
                            commit_prefix + 'chash__in': vcommits.split(),
                             }
                if self.model is not None:
                    objs = self.model.objects.filter(**filter_dict).distinct()
                else:
                    objs = self.queryset.filter(**filter_dict).distinct()

            else:
                commit_prefix = self.commit_prefix
                filter_dict = {
                                    commit_prefix + 'projects__name': prjname,
                                }
                if self.model is not None:
                    objs = self.model.objects.filter(**filter_dict).distinct()
                else:
                    objs = self.queryset.filter(**filter_dict).distinct()

            def stream():
                buffer_ = io.StringIO()
                writer = csv.writer(buffer_)
                writer.writerow(self.csv_labels)
                with open(cache_file, 'w', encoding="utf-8") as cachefile:
                    fwriter = csv.writer(cachefile)
                    fwriter.writerow(self.csv_labels)
                    csv_fields = self.csv_fields
                    for obj in objs:
                        tmp = [ self.build_csv_row(obj, i) for i in range(0, len(csv_fields)) ]
                        writer.writerow(tmp)
                        fwriter.writerow(tmp)
                        buffer_.seek(0)
                        data = buffer_.read()
                        buffer_.seek(0)
                        buffer_.truncate()
                        yield data

            response = StreamingHttpResponse(
                    stream(), content_type='text/csv')
            response['Content-Disposition'] = 'attachment; filename="{}"'.format(self.filename)
            return response

        else: #cached file exists
            buf = []
            with open(cache_file, 'rb') as cachefile:
                for line in cachefile:
                    buf.append(line)

            response = HttpResponse(buf, content_type='text/csv')
            response['Content-Disposition'] = 'attachment; filename="{}"'.format(self.filename)
            return response


class PageLinkMixin:
    page_kwarg = 'page'

    def _page_urls(self, page_number):
        return "?{pkw}={n}".format(
                pkw=self.page_kwarg,
                n=page_number)

    def first_page(self, page):
        #don't show on first page
        if page.number > 1:
            return self._page_urls(1)
        return None

    def last_page(self, page):
        last = page.paginator.num_pages
        if page.number < last:
            return self._page_urls(last)
        return None

    def previous_page(self, page):
        if (page.has_previous() and page.number >2):
            return self._page_urls(
                    page.previous_page_number())
        return None

    def next_page(self, page):
        last = page.paginator.num_pages
        if (page.has_next() and page.number < last-1):
            return self._page_urls(
                    page.next_page_number())
        return None

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        page = context.get('page_obj')
        if page is not None:
            context.update({
                'first_page_url': self.first_page(page),
                'previous_page_url': self.previous_page(page),
                'next_page_url': self.next_page(page),
                'last_page_url': self.last_page(page),
                })
        return context
