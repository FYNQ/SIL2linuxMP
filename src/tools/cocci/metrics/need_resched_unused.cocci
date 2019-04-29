//scan for need_resched()s that are unused and thus
//ither usless or a bug.
//this script should not return any findings (which the noted
//exceptions below).
//
//this results in the following false positives which are
//all do{}while(need_resched()); cases not handled by cocci.
//other than those it should be sound:
// need_resched() in ./include/net/busy_poll.h line 112 not used
// need_resched() in ./kernel/sched/core.c line 3453 not used
// need_resched() in ./kernel/sched/core.c line 3573 not used
// need_resched() in ./kernel/sched/core.c line 3546 not used
// need_resched() in ./kernel/sched/core.c line 3406 not used
//
// Comments:
// Options: --no-includes --include-headers

virtual context
virtual org
virtual report

@need_resched exists@
identifier func,val;
statement S1,S2;
expression E1,E2;
position p;
@@

(
  if(<+... need_resched()@p ...+>) S1 else S2
|
  while (<+... need_resched()@p ...+>) S1
// Do while not supported :(
//|
//  do { ... } while (<+... need_resched()@p ...+>);
|
  val = need_resched()@p ? E1 : E2;
|
  func(..., need_resched()@p, ...);
|
  return <+... need_resched()@p ...+>;
)

@need_resched_unused exists@
position p != need_resched.p;
@@

* need_resched()@p

@script:python@
p << need_resched_unused.p;
@@
print "need_resched() in %s line %s not used" % (p[0].file,p[0].line)

