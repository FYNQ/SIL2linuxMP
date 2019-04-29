# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('projects', '0001_initial'),
        ('commitdm', '0010_auto_20170101_1008'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='project',
            name='commits',
        ),
        migrations.AddField(
            model_name='commit',
            name='projects',
            field=models.ManyToManyField(to='projects.Project', blank=True, related_name='commits'),
        ),
        migrations.DeleteModel(
            name='Project',
        ),
    ]
