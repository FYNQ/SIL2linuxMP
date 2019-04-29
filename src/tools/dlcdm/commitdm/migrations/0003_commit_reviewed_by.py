# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('commitdm', '0002_auto_20161205_1844'),
    ]

    operations = [
        migrations.AddField(
            model_name='commit',
            name='reviewed_by',
            field=models.ManyToManyField(related_name='reviewed_commits', to='commitdm.Developer', blank=True),
        ),
    ]
