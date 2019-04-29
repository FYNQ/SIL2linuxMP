# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Project',
            fields=[
                ('id', models.AutoField(verbose_name='ID', serialize=False, auto_created=True, primary_key=True)),
                ('name', models.CharField(unique=True, max_length=100)),
                ('repo_path', models.TextField()),
                ('alias_file', models.TextField()),
                ('subsys_file', models.TextField()),
                ('git_params', models.TextField()),
            ],
            options={
                'ordering': ['name'],
            },
        ),
    ]
