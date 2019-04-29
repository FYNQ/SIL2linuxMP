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
@@

<+...
- hrtimer_run_queues();
- raise_softirq(TIMER_SOFTIRQ);
+ run_local_timers();
...+>

@ep depends on (report || org)@
position p;
@@

<+...
* hrtimer_run_queues();
* raise_softirq@p(TIMER_SOFTIRQ);
...+>

@script:python depends on org@
p1 << ep.p;
@@

if(p1[0].line != "./kernel/time/timer.c"):
   msg="consolidation with run_local_timers() recommended"
   coccilib.org.print_todo(p1[0], msg)

@script:python depends on report@
p1 << ep.p;
@@

if(p1[0].line != "./kernel/time/timer.c"):
   msg="consolidation with run_local_timers() recommended"
   coccilib.org.print_todo(p1[0], msg)
