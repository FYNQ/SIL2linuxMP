# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('commitdm', '0008_commit_changed_files'),
    ]

    operations = [
        migrations.AddField(
            model_name='commit',
            name='checkpatch_errors',
            field=models.IntegerField(default=0),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='commit',
            name='checkpatch_output',
            field=models.TextField(default=''),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='commit',
            name='checkpatch_warnings',
            field=models.IntegerField(default=0),
            preserve_default=False,
        ),
    ]
