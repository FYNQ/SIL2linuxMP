virtual context
virtual patch
virtual org
virtual report

@assign@
identifier f;
unsigned long ret;
position p;
@@

f(...) {
<+...
(
* ret = wait_for_completion_killable_timeout@p(...);
|
* ret = wait_for_completion_interruptible_timeout@p(...);
)
...+>
}

@script:python@
p << assign.p;
@@

print "%s:%s unsigned long return assigned to long" % (p[0].file,p[0].line)
