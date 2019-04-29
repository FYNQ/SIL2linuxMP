from django.shortcuts import render

from .models import Project

from django.views.generic import ListView
from .utils import StreamDataView, PageLinkMixin

class ProjectList(PageLinkMixin, ListView):
    model = Project
    paginate_by=10

