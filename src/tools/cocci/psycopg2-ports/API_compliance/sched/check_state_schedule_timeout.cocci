/* check for incorrect DECLARE_COMPLETION use within a function
 * any on stack completion shoudl be using DECLARE_COMPLETION_ONSTACK
 *
 * Options:  --no-includes --include-headers 
 */
virtual context
virtual patch
virtual org
virtual report

@st depends on patch@
expression E;
@@

<+...
(
- __set_current_state(TASK_INTERRUPTIBLE);
- schedule_timeout(E);
+ schedule_timeout_interruptible(E);
|
- __set_current_state(TASK_KILLABLE);
- return schedule_timeout(E);
+ schedule_timeout_killable(E);
|
- __set_current_state(TASK_UNINTERRUPTIBLE);
- schedule_timeout(E);                                       
+ schedule_timeout_uninterruptible(E);
)
...+>

@ep depends on (report || org)@
expression E;
position p;
@@

<+...
(
* __set_current_state(TASK_INTERRUPTIBLE);
* schedule_timeout@p(E);
|
* __set_current_state(TASK_KILLABLE);
* schedule_timeout@p(E);
|
* __set_current_state(TASK_UNINTERRUPTIBLE);
* schedule_timeout@p(E);
)
...+>

@script:python depends on org@
p1 << ep.p;
@@

if(p1[0].file != "./kernel/time/timer.c"):
   msg="consolidation with schedule_timeout_*() recommended"
   coccilib.org.print_todo(p1[0], msg)

@script:python depends on report@
p1 << ep.p;
@@

if(p1[0].file != "./kernel/time/timer.c"):
   msg="\n\tconsolidation with schedule_timeout_*() recommended"
   coccilib.report.print_report(p1[0], msg)
