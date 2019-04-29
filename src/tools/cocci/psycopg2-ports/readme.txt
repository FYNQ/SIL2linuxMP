
Development System 
===================

	o Ubuntu 14.04LTS
	o Python 2.7.6
	o PostgreSQL 9.3.8
	o Coccinelle 1.0.0 w/ Python and Str regexp support 

PSYCOPG2-POSTGRESQL Setup
==========================

1. Install python-psycopg2

	<code>
	$ sudo apt-get install python-psycopg2
	</code>

2. Install PostgreSQL server

	<code>
	$ sudo apt-get install postgresql
	</code>

3. Create a user account for the PostgreSQL server

3.1 Username

	<code>
	$ sudo -u postgres createuser user
	Shall the new role be a superuser? (y/n) n
	Shall the new role be allowed to create databases? (y/n) y
	Shall the new role be allowed to create more new roles? (y/n) n
	</code>

	
3.2 Disable password authentication for this user for localhost 
	 (127.0.0.1) TCP connections:

	<code>	
	$ cat /etc/postgresql/9.3/main/pg_hba.conf
	[...]
	 91 # IPv4 local connections:
	 92 host    all    all    127.0.0.1/32    trust
	[...]
	</code>

	i.e. specify "trust" for the connection METHOD.

	Also note that, by default, the coccinelle scripts connect 
	with PostgreSQL RDBMS using the "user" username and w/o 
	password authentication.

4. Restart the PostgreSQL server in order for these changes to 
	 take effect:

	<code>
	$ sudo service postgresql restart
	* Restarting PostgreSQL 9.1 databaser server         [ OK ]
	</code>

5. Create a database object for the new user:

	<code>
	$ sudo -u postgres createdb testdb -O user
	</code>

	By default, the coccinelle scripts use this database object name.

Testing with coccinelle scripts
================================

Launch with, say:

	$ COCCISCRIPT=foo.cocci spatch --sp-file foo.cocci foo.c

Notes:

	o The command should result in an output file, foo.cocci.html, 
	  containing the contents of the PostgreSQL database. 

	o If no "COCCISCRIPT=" env arg was specified, then the default 
	  output file will labelled "postgresql.html". This env var
	  mechanism is also required if the name of the cocci script
	  used should appear in the output ".html" file.

	o Test were mainly run against 'drivers/scsi'.


TODO: 
=====

The following files haven't been ported yet. Not even their 
prestine/original versions will run.

* Under "src/tools/cocci/psycopg2-ports/API_compliance/completion":

	- check_wrong_context2.cocci
	- duplicate_init_completion.cocci drivers/scsi
	- false_declare_completion.cocci 
	- false_init_compltion.cocci 

  They all emit the following error:

	Fatal error: exception Failure("False should not be in the final result.
	Perhaps your rule doesn't contain any +/-/* code, or you have a failed
	dependency.  If the problem is not clear, try the option --debug-parse-cocci.")


* Under "src/tools/cocci/psycopg2-ports/API_compliance/jiffies"

	$ spatch --sp-file msecs_to_jiffies.cocci $DIR
	init_defs_builtins: /usr/local/share/coccinelle/standard.h
	warning: line 19: should HZ be a metavariable?
	warning: line 22: should HZ be a metavariable?
	warning: line 35: should HZ be a metavariable?
	warning: line 37: should HZ be a metavariable?
	Fatal error: exception Failure("False should not be in the final result.
	Perhaps your rule doesn't contain any +/-/* code, or you have a failed
	dependency.  If the problem is not clear, try the option --debug-parse-cocci.")


* Under "src/tools/cocci/psycopg2-ports/API_compliance/sched"

	- check_HZ_dependent_ignore_1.cocci 
	- check_HZ_dependent_ignore_1_strict.cocci 
	- check_run_local_timers.cocci 
	- check_state_schedule_timeout.cocci
	- check_usleep_range.cocci 

  They all emit the following error:

	Fatal error: exception Failure("False should not be in the final result.
	Perhaps your rule doesn't contain any +/-/* code, or you have a failed
	dependency.  If the problem is not clear, try the option --debug-parse-cocci.")


* Under "src/tools/cocci/psycopg2-ports/API_compliance/typechecking/"

	- Shouldn't the  "list_all_funcs.cocci" file perform some 
	  kind of comparison checks?



