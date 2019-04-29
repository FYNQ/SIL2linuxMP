/* check for hardcoded timeout values which are thus HZ dependent
 * only report findings if the value is a digit != 1 as hardcoded
 * 1 seems to be in use for short delays.
 *
 * No patch mode for this as converting the value from C to 
 * msecs_to_jiffies(C) could be changing the effective timeout by
 * more than a factor of 10 so this always needs manual inspection
 *
 * Options:  --no-includes --include-headers 
 */
virtual context
virtual patch
virtual org
virtual report

@ep depends on !patch && (context || org || report)@
identifier f;
constant C;
position p1,p2;
@@

f@p1(...) {
 <+...
(
* schedule_timeout@p2(C)
|
* schedule_timeout_interruptible@p2(C)
|
* schedule_timeout_killable@p2(C)
|
* schedule_timeout_uninterruptible@p2(C)
)
 ...+>
} 

@script:python depends on org@
p1 << ep.p1;
p2 << ep.p2;
timeout << ep.C;
@@

# schedule_timeout(1) for a "short" delay is not HZ dependent
# as it always would be converted to 1 by msecs_to_jiffies as well
# so count this as false positive
if str.isdigit(timeout):
   if (int(timeout) != 1):
      msg="WARNING: timeout is HZ dependent"
      coccilib.org.print_todo(p2[0], msg)

@script:python depends on report@
p1 << ep.p1;
p2 << ep.p2;
timeout << ep.C;
@@

# schedule_timeout(1) for a "short" delay is not HZ dependent
# as it always would be converted to 1 by msecs_to_jiffies as well
# so count this as false positive
if str.isdigit(timeout):
   if (int(timeout) != 1):
      msg="WARNING: timeout (%s) seems HZ dependent" % (timeout)
      coccilib.report.print_report(p2[0], msg)
