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
* ret = wait_event_hrtimeout@p(...);
|
* ret = wait_event_interruptible_hrtimeout@p(...);
|
* ret = wait_event_interruptible_locked@p(...);
|
* ret = wait_event_interruptible_locked_irq@p(...);
|
* ret = wait_event_interruptible_exclusive_locked@p(...);
|
* ret = wait_event_interruptible_exclusive_locked_irq@p(...);
|
* ret = wait_event_killable@p(...);
|
* ret = wait_event_interruptible_lock_irq_cmd@p(...);
|
* ret = wait_event_interruptible_lock_irq@p(...);
)
  ... when != ret = E;
      when != ret = C;
      when != ret = func(...);
      when != if (...) { ... ret = ...; ... } 
      when any
(
*if (ret > 0 || ...) S1 else S2
|
*WARN_ON(ret > 0) 
)
...+>

@script:python@
p << assign.p;
@@

print "%s:%s incorrect check for positive return" % (p[0].file,p[0].line)
