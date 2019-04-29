from django.db import models
from django.core.urlresolvers import reverse

class Project(models.Model):
    name = models.CharField(max_length=100, unique=True)
    repo_path = models.TextField()
    alias_file = models.TextField()
    subsys_file = models.TextField()
    git_params = models.TextField()

    def get_absolute_url(self):
        return reverse('commitdm_commit_list',
                kwargs={'prjname': self.name})

    def __str__(self):
        return "{}({})".format(
                self.name, self.id)

    class Meta:
        ordering = ['name']
