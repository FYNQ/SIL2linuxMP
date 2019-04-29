// scan for loops (initially) on mutex owner that
// don´t check for rescheduling.
// see thread at: http://lkml.org/lkml/2016/3/17/46
//
// Comments:
// Options: --no-includes --include-headers

virtual context
virtual org
virtual report

@resched_spin exists@
identifier target;
position p;
@@

(
* while@p (...) {
          ...
          if (need_resched() || ...)
(
		 goto target;
|
                 break;
)
          ...
          \(cpu_relax\|cpu_relax_lowlatency\)();
  }
|
* while@p (...) {
          ...
          if (need_resched() || ...)
                  break;
          ...
  }
|
* while@p (!need_resched()) {
          ...
          \(cpu_relax\|cpu_relax_lowlatency\)();
  }
|
* for (;;) {
          ...
          if (need_resched() || ...)
(
		 goto target;
|
                 break;
)
          ...
          \(cpu_relax\|cpu_relax_lowlatency\)();
  }
)

@script:python@
p << resched_spin.p;
@@
print "%s:%s " % (p[0].file,p[0].line)

