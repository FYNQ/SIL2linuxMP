# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    replaces = [('commitdm', '0001_initial'), ('commitdm', '0002_auto_20161205_1844'), ('commitdm', '0003_commit_reviewed_by'), ('commitdm', '0004_auto_20161206_1641'), ('commitdm', '0005_auto_20161206_1701'), ('commitdm', '0006_remove_fixestag_intro_commit'), ('commitdm', '0007_auto_20161206_2136'), ('commitdm', '0008_auto_20161206_2137')]

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Affiliation',
            fields=[
                ('id', models.AutoField(primary_key=True, verbose_name='ID', serialize=False, auto_created=True)),
                ('email', models.EmailField(max_length=254, unique=True)),
                ('company', models.CharField(max_length=100)),
            ],
            options={
                'ordering': ['email'],
            },
        ),
        migrations.CreateModel(
            name='Aliases',
            fields=[
                ('id', models.AutoField(primary_key=True, verbose_name='ID', serialize=False, auto_created=True)),
                ('alias', models.CharField(max_length=100, unique=True)),
                ('name', models.CharField(max_length=100)),
            ],
            options={
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='Commit',
            fields=[
                ('id', models.AutoField(primary_key=True, verbose_name='ID', serialize=False, auto_created=True)),
                ('chash', models.CharField(max_length=40, unique=True)),
                ('is_a_merge', models.BooleanField()),
                ('authored_date', models.DateField(verbose_name='date authored')),
                ('commited_date', models.DateField(verbose_name='date commited')),
                ('lines_added', models.IntegerField()),
                ('lines_removed', models.IntegerField()),
            ],
            options={
                'ordering': ['-authored_date', 'author__name'],
            },
        ),
        migrations.CreateModel(
            name='Developer',
            fields=[
                ('id', models.AutoField(primary_key=True, verbose_name='ID', serialize=False, auto_created=True)),
                ('name', models.CharField(max_length=100, unique=True)),
                ('score', models.IntegerField()),
                ('slug', models.SlugField(max_length=100, unique=True)),
            ],
            options={
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='FixesTag',
            fields=[
                ('id', models.AutoField(primary_key=True, verbose_name='ID', serialize=False, auto_created=True)),
                ('dtfix', models.DurationField()),
                ('fixed_commit', models.ForeignKey(to='commitdm.Commit', related_name='fixes_commits')),
                ('intro_hash', models.CharField(max_length=100, default='NO COMMIT GIVEN')),
            ],
        ),
        migrations.AddField(
            model_name='commit',
            name='acked_by',
            field=models.ManyToManyField(to='commitdm.Developer', related_name='acked_commits', blank=True),
        ),
        migrations.AddField(
            model_name='commit',
            name='author',
            field=models.ForeignKey(blank=True, to='commitdm.Developer', related_name='commits'),
        ),
        migrations.AddField(
            model_name='commit',
            name='reported_by',
            field=models.ManyToManyField(to='commitdm.Developer', related_name='reported_commits', blank=True),
        ),
        migrations.AddField(
            model_name='commit',
            name='signed_off',
            field=models.ManyToManyField(to='commitdm.Developer', related_name='signed_commits', blank=True),
        ),
        migrations.AddField(
            model_name='commit',
            name='tested_by',
            field=models.ManyToManyField(to='commitdm.Developer', related_name='tested_commits', blank=True),
        ),
        migrations.AddField(
            model_name='affiliation',
            name='developer',
            field=models.ForeignKey(blank=True, to='commitdm.Developer', related_name='affiliation'),
        ),
        migrations.AddField(
            model_name='commit',
            name='reviewed_by',
            field=models.ManyToManyField(to='commitdm.Developer', related_name='reviewed_commits', blank=True),
        ),
        migrations.AddField(
            model_name='fixestag',
            name='intro_commit',
            field=models.ForeignKey(null=True, blank=True, to='commitdm.Commit', related_name='fixed_by_commits'),
        ),
    ]
