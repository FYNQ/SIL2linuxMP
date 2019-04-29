/// check read_x_poll_timeout*() sleep_us settings
// read_x_poll_timeout() is a tigh loop if sleep_us == 0
// and uses highresolution timers (usleep_range()) otherwise
// 1) tighloop case:
//    check if the timeout_us value is resonable - if a tighloop
//    is requested it should not potentially run for hundresds of
//    microseconds.
//
// Confidence: Moderate
// Copyright: (C) 2016 Nicholas Mc Guire, OSADL.  GPLv2.
// Comments:
// Options: --no-includes --include-headers

virtual org
virtual report

@checknull@
expression E1,E2,E3,E5;
position p;
@@

(
  readb_poll_timeout@p(E1,E2,E3,0,E5)
|
  readb_poll_timeout_atomic@p(E1,E2,E3,0,E5)
|
  readw_poll_timeout@p(E1,E2,E3,0,E5)
|
  readw_poll_timeout_atomic@p(E1,E2,E3,0,E5)
|
  readl_poll_timeout@p(E1,E2,E3,0,E5)
|
  readl_poll_timeout_atomic@p(E1,E2,E3,0,E5)
|
  readq_poll_timeout@p(E1,E2,E3,0,E5)
|
  readq_poll_timeout_atomic@p(E1,E2,E3,0,E5)
|
  readb_relaxed_poll_timeout@p(E1,E2,E3,0,E5)
|
  readb_relaxed_poll_timeout_atomic@p(E1,E2,E3,0,E5)
|
  readw_relaxed_poll_timeout@p(E1,E2,E3,0,E5)
|
  readw_relaxed_poll_timeout_atomic@p(E1,E2,E3,Er,E5)
|
  readl_relaxed_poll_timeout@p(E1,E2,E3,0,E5)
|
  readl_relaxed_poll_timeout_atomic@p(E1,E2,E3,0,E5)
|
  readq_relaxed_poll_timeout@p(E1,E2,E3,0,E5)
|
  readq_relaxed_poll_timeout_atomic@p(E1,E2,E3,0,E5)
)  

@script:python depends on report@
p << checknull.p;
timeout << checknull.E5;
@@

msg = "WARNING: tight poll loop of %s ?" % (timeout)
coccilib.report.print_report(p[0], msg)

@script:python depends on org@
p << checknull.p;
timeout << checknull.E5;
@@

msg = "WARNING: tight poll loop of %s ?" % (timeout)
coccilib.org.print_todot(p[0], msg)
