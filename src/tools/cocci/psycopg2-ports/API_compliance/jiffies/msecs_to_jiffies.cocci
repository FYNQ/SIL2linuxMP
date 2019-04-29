/* check for incorrect DECLARE_COMPLETION use within a function
 * any on stack completion shoudl be using DECLARE_COMPLETION_ONSTACK
 *
 * Options:  --no-includes --include-headers 
 */
virtual context
virtual patch
virtual org
virtual report

@e depends on patch && !(context || org || report)@
constant C;
expression E;
position p;
@@

<+...
(
- C@p * HZ / 1000
+ msecs_to_jiffies(C)
|
- E@p * HZ / 1000
+ msecs_to_jiffies(E)
)
...+>

@ep depends on !patch && (context || org || report)@
constant C;
expression E;
position p;
@@

<+...
(
* C * HZ@p / 1000
|
* E * HZ@p / 1000
)
...+>

@script:python depends on org@
p << ep.p;
@@

msg="use of msecs_to_jiffies probably perferable"
coccilib.org.print_todo(p[0], msg)

@script:python depends on report@
p << ep.p;
@@

msg="use of msecs_to_jiffies probably perferable"
coccilib.report.print_report(p[0], msg)

