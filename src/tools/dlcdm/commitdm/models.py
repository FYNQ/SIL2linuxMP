from django.db import models
from django.core.urlresolvers import reverse

from projects.models import Project

class Developer(models.Model):
    name = models.CharField(max_length=100, unique=True)
    score = models.IntegerField()
    slug = models.SlugField(
            max_length=100,
            unique=True)

    #NOTE: The e-mail used in __str__ may be one of multiple e-mail addresses
    #      used by the developer -- it's just the first in the list!
    def __str__(self):
        return "{}".format(self.name)

    def get_absolute_url(self, prjname):
        return reverse('commitdm_developer_detail',
                kwargs={'slug': self.slug, 'prjname': prjname})

    def get_download_csv_url(self, prjname):
        return reverse('commitdm_individual_developer_csv_export',
                kwargs={'slug': self.slug, 'prjname': prjname})

    class Meta:
        ordering = ['name']


class Affiliation(models.Model):
    email = models.EmailField(unique=True)
    company = models.CharField(max_length=100)
    developer = models.ForeignKey(Developer,
                        blank=True,
                        related_name = 'affiliation')

    def __str__(self):
        return "{} <{}> ({})".format(
                self.developer, self.email, self.company)

    class Meta:
        ordering = ['email']

class Aliases(models.Model):
    alias = models.CharField(max_length=100, unique=True) 
    # NOTE: name can't be a Developer instance, as we read the Aliases from a
    #       config file, and the aliases are there before the Developer
    #       instances are written to the database.
    name = models.CharField(max_length=100) 

    class Meta:
        ordering = ['name']

class Commit(models.Model):
    chash = models.CharField(max_length=40, unique=True)
    is_a_merge = models.BooleanField()
    # I thought that 80 would enough, turns out that 100 is not
    # enough:
    # psycopg2.DataError: value too long for type character varying(100)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    author = models.ForeignKey(Developer,
                               blank=True, 
                               related_name = 'commits')
    authored_date = models.DateField('date authored')
    commited_date = models.DateField('date commited')
    changed_dirs = models.TextField()
    changed_files = models.TextField()
    projects = models.ManyToManyField(
                        Project,
                        blank=True,
                        related_name='commits')
    signed_off = models.ManyToManyField(
                        Developer,
                        blank=True,                                  
                        related_name='signed_commits')
    reviewed_by = models.ManyToManyField(
                        Developer,
                        blank=True,                                  
                        related_name='reviewed_commits')
    acked_by = models.ManyToManyField(
                        Developer,
                        blank=True,                                  
                        related_name='acked_commits')
    tested_by = models.ManyToManyField(
                        Developer,
                        blank=True,                                  
                        related_name='tested_commits')
    reported_by = models.ManyToManyField(
                        Developer,
                        blank=True,                                  
                        related_name='reported_commits')
    lines_added = models.IntegerField()
    lines_removed = models.IntegerField()
    checkpatch_output = models.TextField()
    checkpatch_errors = models.IntegerField()
    checkpatch_warnings = models.IntegerField()

    def __str__(self):
        return "commit: {}; author: {}; authored_date: {}\n".format(
                self.chash, self.author.name, self.authored_date)

    def get_absolute_url(self):
        return reverse('commitdm_commit_detail',
                kwargs={'slug': self.chash})

    def add_to_tag(self, tag, developer):
        if tag == "reviewed_by":
            self.reviewed_by.add(developer)
        elif tag == "reported_by":
            self.reported_by.add(developer)
        elif tag == "signed_off":
            self.signed_off.add(developer)
        elif tag== "acked_by":
            self.acked_by.add(developer)
        elif tag == "tested_by":
            self.tested_by.add(developer)
        else:
            print("Unknown tag: {}".format(tag))

    class Meta:
        ordering = ['-authored_date', 'author__name']

class FixesTag(models.Model):
    fixed_commit = models.ForeignKey(Commit,
                related_name='fixes_commits')
    # 40 is enough for a hash, but sometimes we got
    # URLs in there:
    intro_hash = models.CharField(max_length=100)
    is_external_url = models.BooleanField()
    is_cve = models.BooleanField()
    intro_commit = models.ForeignKey(Commit,
                null=True,
                blank=True,                                  
                related_name='introduces_bugs')
    dtfix = models.DurationField()

    def __str__(self):
        return "{} fixes {} \ntime-to-fix: {}".format(
                self.fixed_commit, self.intro_hash, self.dtfix)

