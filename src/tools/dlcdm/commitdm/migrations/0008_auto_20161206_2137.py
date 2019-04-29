# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('commitdm', '0007_auto_20161206_2136'),
    ]

    operations = [
        migrations.AlterField(
            model_name='affiliation',
            name='developer',
            field=models.ForeignKey(related_name='affiliation', blank=True, to='commitdm.Developer'),
        ),
        migrations.AlterField(
            model_name='fixestag',
            name='intro_commit',
            field=models.ForeignKey(related_name='fixed_by_commits', blank=True, to='commitdm.Commit', null=True),
        ),
    ]
