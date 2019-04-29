# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('commitdm', '0013_tag_project'),
    ]

    operations = [
        migrations.AlterModelOptions(
            name='tag',
            options={'ordering': ['tag']},
        ),
        migrations.RemoveField(
            model_name='tag',
            name='commits',
        ),
        migrations.AddField(
            model_name='commit',
            name='tag',
            field=models.ForeignKey(to='commitdm.Tag', default='', blank=True, related_name='commits'),
            preserve_default=False,
        ),
    ]
