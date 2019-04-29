# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('commitdm', '0004_auto_20161206_1641'),
    ]

    operations = [
        migrations.AddField(
            model_name='fixestag',
            name='intro_hash',
            field=models.CharField(max_length=100, default='NO COMMIT GIVEN'),
            preserve_default=False,
        ),
        migrations.AlterField(
            model_name='fixestag',
            name='fixed_commit',
            field=models.ForeignKey(to='commitdm.Commit', related_name='fixes_commits'),
        ),
        migrations.AlterField(
            model_name='fixestag',
            name='intro_commit',
            field=models.ForeignKey(blank=True, to='commitdm.Commit', related_name='fixed_by_commits'),
        ),
    ]
