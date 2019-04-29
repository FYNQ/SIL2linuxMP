virtual context
virtual patch
virtual org
virtual report

@assign@
expression ret,E;
identifier func;
constant C;
position p;
statement S1,S2;
@@

<+...
(
*ret = wait_for_completion_interruptible@p(...);
|
*ret = wait_for_completion_killable@p(...);
)
  ... when != ret = E;
      when != ret = C;
      when != ret = func(...);
      when != if (...) { ... ret = ...; ... } 
      when any
(
*if (ret >= 0 || ...) S1 else S2
|
*if (ret > 0 || ...) S1 else S2
)
...+>

@script:python@
p << assign.p;
@@

print "%s:%s incorrect check for postiive return" % (p[0].file,p[0].line)
