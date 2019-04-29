virtual context
virtual patch
virtual org
virtual report

@assign@
identifier f;
int ret;
position p;
@@

f(...) {
<+...
(
* ret = wait_for_completion_timeout@p(...);
|
* ret = wait_for_completion_io_timeout@p(...);
)
...+>
}

@script:python@
p << assign.p;
@@

print "%s:%s int return assigned to unsigned long" % (p[0].file,p[0].line)
