# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Affiliation',
            fields=[
                ('id', models.AutoField(serialize=False, primary_key=True, auto_created=True, verbose_name='ID')),
                ('email', models.EmailField(unique=True, max_length=254)),
                ('company', models.CharField(max_length=100)),
            ],
            options={
                'ordering': ['email'],
            },
        ),
        migrations.CreateModel(
            name='Aliases',
            fields=[
                ('id', models.AutoField(serialize=False, primary_key=True, auto_created=True, verbose_name='ID')),
                ('alias', models.CharField(unique=True, max_length=100)),
                ('name', models.CharField(unique=True, max_length=100)),
            ],
            options={
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='Commit',
            fields=[
                ('id', models.AutoField(serialize=False, primary_key=True, auto_created=True, verbose_name='ID')),
                ('chash', models.CharField(unique=True, max_length=40)),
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
                ('id', models.AutoField(serialize=False, primary_key=True, auto_created=True, verbose_name='ID')),
                ('name', models.CharField(unique=True, max_length=100)),
                ('score', models.IntegerField()),
                ('slug', models.SlugField(unique=True, max_length=100)),
            ],
            options={
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='FixesTag',
            fields=[
                ('id', models.AutoField(serialize=False, primary_key=True, auto_created=True, verbose_name='ID')),
                ('dtfix', models.DurationField()),
                ('fixed_hash', models.ForeignKey(to='commitdm.Commit', related_name='+')),
                ('intro_hash', models.ForeignKey(to='commitdm.Commit', related_name='+')),
            ],
        ),
        migrations.AddField(
            model_name='commit',
            name='acked_by',
            field=models.ManyToManyField(blank=True, related_name='acked_commits', to='commitdm.Developer'),
        ),
        migrations.AddField(
            model_name='commit',
            name='author',
            field=models.ForeignKey(blank=True, related_name='commits', to='commitdm.Developer'),
        ),
        migrations.AddField(
            model_name='commit',
            name='reported_by',
            field=models.ManyToManyField(blank=True, related_name='reported_commits', to='commitdm.Developer'),
        ),
        migrations.AddField(
            model_name='commit',
            name='signed_off',
            field=models.ManyToManyField(blank=True, related_name='signed_commits', to='commitdm.Developer'),
        ),
        migrations.AddField(
            model_name='commit',
            name='tested_by',
            field=models.ManyToManyField(blank=True, related_name='tested_commits', to='commitdm.Developer'),
        ),
        migrations.AddField(
            model_name='affiliation',
            name='developer',
            field=models.ForeignKey(blank=True, related_name='affiliation', to='commitdm.Developer'),
        ),
    ]
