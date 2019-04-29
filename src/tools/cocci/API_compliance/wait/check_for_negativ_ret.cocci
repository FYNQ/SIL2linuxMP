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
*ret = * ret = wait_event_timeout@p(...);
|
* ret = wait_event_freezable_timeout@p(...);                                    
)
  ... when != ret = E;
      when != ret = C;
      when != ret = func(...);
      when != if (...) { ... ret = ...; ... } 
      when any
(
*if (ret <= 0 || ...) S1 else S2
|
*if (ret < 0 || ...) S1 else S2
|
*WARN_ON(ret <= 0) 
|
*WARN_ON(ret < 0) 
)
...+>

@script:python@
p << assign.p;
@@

print "%s:%s incorrect check for negative return" % (p[0].file,p[0].line)
