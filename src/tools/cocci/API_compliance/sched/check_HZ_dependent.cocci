/* check for incorrect DECLARE_COMPLETION use within a function
 * any on stack completion shoudl be using DECLARE_COMPLETION_ONSTACK
 *
 * Options:  --no-includes --include-headers 
 */
virtual context
virtual patch
virtual org
virtual report

//@ep depends on !patch && (context || org || report)@
@ep@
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

if str.isdigit(timeout):
   msg="WARNING: timeout is HZ dependent"
   coccilib.org.print_todo(p2[0], msg)

@script:python depends on report@
p1 << ep.p1;
p2 << ep.p2;
timeout << ep.C;
@@

if str.isdigit(timeout):
   msg="WARNING: timeout is HZ dependent"
   coccilib.report.print_report(p2[0], msg)

