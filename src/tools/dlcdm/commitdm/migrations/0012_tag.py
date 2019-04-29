# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('commitdm', '0011_auto_20170105_1021'),
    ]

    operations = [
        migrations.CreateModel(
            name='Tag',
            fields=[
                ('id', models.AutoField(primary_key=True, serialize=False, verbose_name='ID', auto_created=True)),
                ('tag', models.CharField(max_length=100, unique=True)),
                ('commits', models.ManyToManyField(blank=True, related_name='version_tags', to='commitdm.Commit')),
            ],
        ),
    ]
