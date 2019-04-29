virtual context
virtual patch
virtual org
virtual report

@initialize:python@
@@
import os
import psycopg2 

print
print '>>> Python/psycopg2 initializing <<<'

#### postgres-rdbms-related (default) globals ####
DB_NAME = 'testdb'
DB_HOST = 'localhost'
DB_USER  = 'user'
DB_TABLE = 'COCCI'
DB_OUTFILE = 'postgresql.html'
DB_OUTFILE_FORMAT = 'html'

### cocci script name passed via shell environment ###
COCCI_SCRIPT = [x[1] for x in os.environ.items() if x[0] == 'COCCISCRIPT']
if COCCI_SCRIPT:
	COCCI_SCRIPT = COCCI_SCRIPT[0]
	DB_OUTFILE = COCCI_SCRIPT + ".html"
	print COCCI_SCRIPT
else:
	COCCI_SCRIPT = 'Did not specify "COCCISCRIPT=" environ var'

try:
	DB_CMD = "dbname='%s' host='%s' user='%s'" % (DB_NAME, DB_HOST, DB_USER)
	dbconn = psycopg2.connect(DB_CMD)
except psycopg2.Error, e:
	print e.pgerror
else:
	print '>>> Connected to PostgreSQL Sever; Using "%s" database <<<' % DB_NAME

cursor = dbconn.cursor()

SQL_CMD = "DROP TABLE IF EXISTS %s;" % DB_TABLE
cursor.execute(SQL_CMD)

try:
	SQL_CMD = '''
			CREATE TABLE %s (
			SOURCE_FILE TEXT NOT NULL, 
			FUNCTION TEXT NOT NULL, 
			LINE INT NOT NULL, 
			MESSAGE TEXT NOT NULL
			)''' % DB_TABLE
	cursor.execute(SQL_CMD)

except psycopg2.Error, e:
	print e.pgerror
else:
	print '>>> Table "%s" created successfully <<<' % DB_TABLE
	print
 	
try:
	dbconn.commit()
except psycopg2.Error, e:
	print e.pgerror

def function(db_source_file = None, db_func_name = None, 
						 db_source_line = None, db_message = None):
	"""Insert a single cocci data entry in database"""
	
	try:

		SQL_CMD = "INSERT INTO %s (SOURCE_FILE, FUNCTION, LINE, MESSAGE) " % DB_TABLE
		SQL_CMD = SQL_CMD + "VALUES (%s, %s, %s, %s)"
		cursor.execute(SQL_CMD, [db_source_file, db_func_name, db_source_line, db_message])

	except psycopg2.Error, e:
		print e.pgerror

	## debugging
	#	print """
	#			<function(db_source_file='%s', db_func_name='%s', 
	#								db_source_line='%s', db_message='%s')>
	#			""" % (db_source_file, db_func_name, db_source_line, db_message)
	
def insert_sql_record(source, func, line, msg):
	"""Add cocci message to an db table record."""
	#	print source, func, line, msg
	function(db_source_file = source, db_func_name = func, 
					 db_source_line = line, db_message = msg)


@checking_tmo_only@
position p;
identifier timeout;
statement S1,S2;
identifier func;
@@

func(...){
<+...
(
(
* if(!wait_event_interruptible_timeout@p(...) || ...) S1 else S2
|
* if(!wait_event_interruptible_timeout@p(...) && ...) S1 else S2
|
* if(!wait_event_interruptible_lock_irq_timeout@p(...) || ...) S1 else S2
|
* if(!wait_event_interruptible_lock_irq_timeout@p(...) && ...) S1 else S2
)
|
(
* timeout = wait_event_interruptible_timeout@p(...)
|
* timeout = wait_event_interruptible_lock_irq_timeout@p(...)
)
   ... when != if (timeout <= 0 || ...) S1 else S2
       when != if (timeout <= 0 && ...) S1 else S2
       when != if (timeout < 0 || ...) S1 else S2
       when != if (timeout < 0 && ...) S1 else S2
       when != if (-ERESTARTSYS == timeout || ...) S2 else S2
       when != if (-ERESTARTSYS == timeout && ...) S2 else S2
       when != BUG_ON(timeout < 0 )
       when != BUG(timeout < 0 )
)
...+>
}

@script:python@
p << checking_tmo_only.p;
fn << checking_tmo_only.func;
@@

#print "%s:%s treating signal case as success" % (p[0].file,p[0].line)

msg="treating signal case as success" 
insert_sql_record(p[0].file, fn, p[0].line, msg)
try:
	dbconn.commit()
except psycopg2.Error, e:
	print e.pgerror

@finalize:python@
@@
print 
print '>>> Writing table "%s" of PostgresSQL DB "%s" to "%s" <<<' % (DB_TABLE,
      DB_NAME, DB_OUTFILE)

try:

	SQL_CMD = "SELECT * FROM %s;" % DB_TABLE
	cursor.execute(SQL_CMD)

except psycopg2.Error, e:
	print e.pgerror

OS_CMD = '''psql -q -U user -h localhost \
 -d testdb -c "SELECT * FROM %s;" -o %s \
 -P format=%s -P title="| PostgreSQL DB <%s> | SQL Table <%s> | Cocci Script <%s> |" \
 -P footer=on -P numericlocale=on''' % (DB_TABLE, DB_OUTFILE, 
 DB_OUTFILE_FORMAT, DB_NAME, DB_TABLE, COCCI_SCRIPT)
os.system(OS_CMD)

print '>>> Completed writing "%s" <<<' % DB_OUTFILE
cursor.close()
dbconn.close()

