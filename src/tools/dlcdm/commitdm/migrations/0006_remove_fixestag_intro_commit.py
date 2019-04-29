# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('commitdm', '0005_auto_20161206_1701'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='fixestag',
            name='intro_commit',
        ),
    ]
