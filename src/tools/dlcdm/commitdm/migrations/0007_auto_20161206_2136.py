# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('commitdm', '0006_remove_fixestag_intro_commit'),
    ]

    operations = [
        migrations.AddField(
            model_name='fixestag',
            name='intro_commit',
            field=models.ForeignKey(default='Null', related_name='fixed_by_commits', blank=True, to='commitdm.Commit'),
            preserve_default=False,
        ),
        migrations.AlterField(
            model_name='affiliation',
            name='developer',
            field=models.ForeignKey(null=True, related_name='affiliation', blank=True, to='commitdm.Developer'),
        ),
    ]
