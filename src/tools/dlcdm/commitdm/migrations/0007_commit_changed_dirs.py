# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('commitdm', '0006_auto_20161217_1718'),
    ]

    operations = [
        migrations.AddField(
            model_name='commit',
            name='changed_dirs',
            field=models.TextField(default=''),
            preserve_default=False,
        ),
    ]
