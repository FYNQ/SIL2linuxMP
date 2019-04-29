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
virtual strict

@ep depends on !patch && (context || org || report || strict)@
constant C;
position p;
@@

(
schedule_timeout@p(C)
|
schedule_timeout_interruptible@p(C)
|
schedule_timeout_killable@p(C)
|
schedule_timeout_uninterruptible@p(C)
)

@script:python depends on org@
p << ep.p;
timeout << ep.C;
@@

# schedule_timeout(1) for a "short" delay is not HZ dependent
# as it always would be converted to 1 by msecs_to_jiffies as well
# so count this as false positive
if str.isdigit(timeout):
   if (int(timeout) != 1):
      msg="WARNING: timeout is HZ dependent"
      coccilib.org.print_todo(p[0], msg)

@script:python depends on report@
p << ep.p;
timeout << ep.C;
@@

# schedule_timeout(1) for a "short" delay is not HZ dependent
# as it always would be converted to 1 by msecs_to_jiffies as well
# so count this as false positive
if str.isdigit(timeout):
   if (int(timeout) != 1):
      msg="WARNING: timeout (%s) seems HZ dependent" % (timeout)
      coccilib.report.print_report(p[0], msg)

@script:python depends on strict@
p << ep.p;
timeout << ep.C;
@@

# schedule_timeout(1) for a "short" delay is not HZ dependent
# as it always would be converted to 1 by msecs_to_jiffies as well
# so count this as false positive
if str.isdigit(timeout):
   if (int(timeout) != 1):
      msg="WARNING: timeout (%s) is HZ dependent" % (timeout)
      coccilib.report.print_report(p[0], msg)
elif (timeout != "HZ"):
   msg="INFO: timeout (%s) may be HZ dependent" % (timeout)
   coccilib.report.print_report(p[0], msg)
