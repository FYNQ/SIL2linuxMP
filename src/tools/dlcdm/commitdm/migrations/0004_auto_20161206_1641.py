# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('commitdm', '0003_commit_reviewed_by'),
    ]

    operations = [
        migrations.RenameField(
            model_name='fixestag',
            old_name='fixed_hash',
            new_name='fixed_commit',
        ),
        migrations.RenameField(
            model_name='fixestag',
            old_name='intro_hash',
            new_name='intro_commit',
        ),
    ]
