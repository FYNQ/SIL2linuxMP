virtual context
virtual patch
virtual org
virtual report

@assign@
identifier f;
unsigned int ret;
position p;
@@

f(...) {
<+...
(
* ret = wait_for_completion_interruptible@p(...);
|
* ret = wait_for_completion_killable@p(...);
)
...+>
}

@script:python@
p << assign.p;
@@

print "%s:%s int return assigned to unsigned int" % (p[0].file,p[0].line)
