/* check for incorrect DECLARE_COMPLETION use within a function
 * any on stack completion shoudl be using DECLARE_COMPLETION_ONSTACK
 *
 * Options:  --no-includes --include-headers 
 */
virtual context
virtual patch
virtual org
virtual report

@r@
expression e != 1;
identifier i;
@@

#define i e

@ep@
identifier f;
identifier r.i;
constant C;
position p;
@@

f(...) {
 <+...
(
* schedule_timeout(\(i\|1\|C@p\))
|
* schedule_timeout_interruptible(\(i\|1\|C@p\))
|
* schedule_timeout_killable(\(i\|1\|C@p\))
|
* schedule_timeout_uninterruptible(\(i\|1\|C@p\))
)
 ...+>
}

@script:python depends on org && ep@
p << ep.p;
timeout << ep.C;
@@

if str.isdigit(timeout):
   msg="WARNING: timeout is HZ dependent"
   coccilib.org.print_todo(p[0], msg)

@script:python depends on report && ep@
p << ep.p;
timeout << ep.C;
@@

if str.isdigit(timeout):
   msg="WARNING: timeout (%s) is HZ dependent" % (timeout)
   coccilib.report.print_report(p[0], msg)

