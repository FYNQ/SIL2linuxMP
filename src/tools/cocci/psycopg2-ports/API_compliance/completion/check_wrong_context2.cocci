/* check for incorrect DECLARE_COMPLETION use within a function
 * any on stack completion shoudl be using DECLARE_COMPLETION_ONSTACK
 *
 * Options:  --no-includes --include-headers 
 */
virtual context
virtual patch
virtual org
virtual report

@ep depends on !patch && (context || org || report)@
identifier f;
position p1,p2,p3,p4;
@@

f@p1(...) {
 <+...
(
 spin_lock@p2(...);
 ... when != spin_unlock(...);
|
 spin_lock_bh@p2(...);
 ... when != spin_unlock_bh(...);
|
 spin_lock_irq@p2(...);
 ... when != spin_unlock_irq(...);
|
 spin_lock_irqsave@p2(...);
 ... when != spin_unlock_irqrestore(...);
)
(
* wait_for_completion@p3(...)
|
* wait_for_completion_io@p3(...)
|
* wait_for_completion_timeout@p3(...)
|
* wait_for_completion_io_timeout@p3(...)
|
* wait_for_completion_interruptible_timeout@p3(...)
|
* wait_for_completion_killable_timeout@p3(...)
|
* wait_for_completion_killable@p3(...)
)
 ;
(
 ... when != spin_lock(...);
 spin_unlock@p4(...);
|
 ... when != spin_lock_bh(...);
 spin_unlock_bh@p4(...);
|
 ... when != spin_lock_irq(...);
 spin_unlock_irq@p4(...);
|
 ... when != spin_lock_irqsave(...);
 spin_unlock_irqrestore@p4(...);
)
 ...+>
} 

@script:python depends on org@
p1 << ep.p1;
p2 << ep.p2;
p3 << ep.p3;
p4 << ep.p4;
@@

msg="WARNING: invalid context for wait_for_completion call"
coccilib.org.print_todo(p2[0], msg)

@script:python depends on report@
p1 << ep.p1;
p2 << ep.p2;
p3 << ep.p3;
p4 << ep.p4;
@@

msg="WARNING: invalid context for wait_for_completion call"
coccilib.report.print_report(p2[0], msg)

