# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('commitdm', '0014_auto_20170127_1504'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='tag',
            name='project',
        ),
        migrations.RemoveField(
            model_name='commit',
            name='tag',
        ),
        migrations.DeleteModel(
            name='Tag',
        ),
    ]
