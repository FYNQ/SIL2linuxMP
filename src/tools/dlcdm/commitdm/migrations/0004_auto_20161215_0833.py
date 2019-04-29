# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('commitdm', '0003_project'),
    ]

    operations = [
        migrations.AlterField(
            model_name='commit',
            name='subject',
            field=models.CharField(max_length=200),
        ),
    ]
