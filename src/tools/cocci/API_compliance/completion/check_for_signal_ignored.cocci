virtual context
virtual patch
virtual org
virtual report

@assign@
position p;
statement S1,S2;
@@

<+...
(
* if(!wait_for_completion_interruptible_timeout@p(...) || ...) S1 else S2 
|
* if(!wait_for_completion_killable_timeout@p(...) && ...) S1 else S2 
)
...+>

@script:python@
p << assign.p;
@@

print "%s:%s treating signal case as success" % (p[0].file,p[0].line)
