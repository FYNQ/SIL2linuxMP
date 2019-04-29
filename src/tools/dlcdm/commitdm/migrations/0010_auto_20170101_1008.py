# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('commitdm', '0009_auto_20161228_0527'),
    ]

    operations = [
        migrations.AlterField(
            model_name='fixestag',
            name='intro_commit',
            field=models.ForeignKey(to='commitdm.Commit', related_name='introduces_bugs', blank=True, null=True),
        ),
    ]
