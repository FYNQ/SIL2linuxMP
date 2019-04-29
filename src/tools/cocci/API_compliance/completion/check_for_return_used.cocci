virtual context
virtual patch
virtual org
virtual report

@assign@
position p;
@@

<+...
(
*wait_for_completion_io_timeout@p(...);
|
*wait_for_completion_timeout@p(...);
)
...+>

@script:python@
p << assign.p;
@@

print "%s:%s unused return" % (p[0].file,p[0].line)
