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
expression E1,E2;
@@

<+...
- __set_current_state(TASK_UNINTERRUPTIBLE);
- do_usleep_range(E1,E2);
+ usleep_range(E1,E2);
...+>

@ep depends on (report || org)@
expression E1,E2;
position p;
@@

<+...
- __set_current_state(TASK_UNINTERRUPTIBLE);
- do_usleep_range@p(E1,E2);
...+>

@script:python depends on org@
p1 << ep.p;
@@

if(p1[0].line != (./kernel/time/timer.c"_:
   msg="consolidation with usleep_range() recommended"
   coccilib.org.print_todo(p1[0], msg)

@script:python depends on report@
p1 << ep.p;
@@

if(p1[0].line != (./kernel/time/timer.c"_:
   msg="consolidation with usleep_range() recommended"
   coccilib.org.print_todo(p1[0], msg)
