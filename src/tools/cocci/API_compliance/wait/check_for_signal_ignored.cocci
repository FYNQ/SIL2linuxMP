virtual context
virtual patch
virtual org
virtual report

@checking_tmo_only@
position p;
identifier timeout;
statement S1,S2;
@@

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

@script:python@
p << checking_tmo_only.p;
@@

print "%s:%s treating signal case as success" % (p[0].file,p[0].line)
