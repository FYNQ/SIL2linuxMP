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
constant C1,C2;
@@

<+...
+ set_current_state(C1);
while(...) {
        ...
-       set_current_state(C1);
        ... when != set_current_state(C2)
}                                                                               
...+>

@ep depends on (report || org)@
constant C1,C2;
position p;
@@

<+...
+ set_current_state(C1);
while(...) {
        ...
-       set_current_state@p(C1);
        ... when != set_current_state(C2)
}                                                                               
...+>

@script:python depends on org@
p1 << ep.p;
@@

msg="state repeatedly set inside loop"
coccilib.org.print_todo(p1[0], msg)

@script:python depends on report@
p1 << ep.p;
@@

msg="state repeatedly set inside loop"
coccilib.report.print_report(p1[0], msg)
