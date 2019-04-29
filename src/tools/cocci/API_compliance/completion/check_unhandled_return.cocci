virtual context
virtual patch
virtual org
virtual report

@assign@
identifier call;
expression ret,E1,E2;
constant C;
position p;
statement S1,S2;
@@

<+...
(
*ret = wait_for_completion_timeout@p(...);
|
*ret = wait_for_completion_io_timeout@p(...);
|
*ret = wait_for_completion_killable_timeout@p(...);
|
*ret = wait_for_completion_interruptible_timeout@p(...);
|
*ret = wait_for_completion_interruptible@p(...);
|
*ret = wait_for_completion_killable@p(...);
)
 ... when != if (<+...ret...+>) S1 else S2
     when != if (<+...ret...+>) ret = E1;
     when != if (<+...ret...+>) ret = C;
     when != call(<+...ret...+>)
     when != return ret;
*ret = E2;
...+>

@script:python@
p << assign.p;
@@

print "%s:%s unused return" % (p[0].file,p[0].line)
