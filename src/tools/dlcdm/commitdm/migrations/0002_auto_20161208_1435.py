# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('commitdm', '0001_squashed_0008_auto_20161206_2137'),
    ]

    operations = [
        migrations.AddField(
            model_name='commit',
            name='message',
            field=models.TextField(default=''),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='commit',
            name='subject',
            field=models.CharField(default='empty', max_length=100),
            preserve_default=False,
        ),
        migrations.AlterField(
            model_name='fixestag',
            name='intro_hash',
            field=models.CharField(max_length=100),
        ),
    ]
