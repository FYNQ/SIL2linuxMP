from django.conf.urls import url
from django.views.generic import TemplateView

from django.views.decorators.cache import cache_page

from .views import ProjectList

TIMEOUT = 60*60

urlpatterns = [
        url(r'^$',
            cache_page(TIMEOUT)(ProjectList.as_view()),
            name = 'dlcdm_project_list'),
        url(r'^help$', TemplateView.as_view(template_name='projects/help.html'), name="help"),
]
