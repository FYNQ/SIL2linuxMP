/* simple scanner for raw_spin_lock/unlock sequences
 * Options:  --no-includes --include-headers 
 */
virtual context
virtual patch
virtual org
virtual report
virtual strict

@ep@
position p;
@@

* raw_spin_lock@p(...);
* ...
* raw_spin_unlock(...)

@script:python@
p << ep.p;
@@

msg="RAW LOCK SEQUENCE"
coccilib.report.print_report(p[0], msg)
