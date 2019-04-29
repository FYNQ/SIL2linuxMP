/// check read_x_poll_timeout*() sleep_us settings
// read_x_poll_timeout() is a tigh loop if sleep_us == 0
// and uses highresolution timers (usleep_range()) otherwise
// *) check min max for numeric arguments
//    1) min == max >> 2 +1 -> check for < 10us
//    2) max > 20000
//
// Confidence: Moderate
// Copyright: (C) 2016 Nicholas Mc Guire, OSADL.  GPLv2.
// Comments:
// Options: --no-includes --include-headers

virtual org
virtual context
virtual report

@checkrange@
expression E4,E5;
position p;
@@

(
*  readb_poll_timeout@p(...,E4,E5)
|
*  readb_poll_timeout_atomic@p(...,E4,E5)
|
*  readw_poll_timeout@p(...,E4,E5)
|
*  readw_poll_timeout_atomic@p(...,E4,E5)
|
*  readl_poll_timeout@p(...,E4,E5)
|
*  readl_poll_timeout_atomic@p(...,E4,E5)
|
*  readq_poll_timeout@p(...,E4,E5)
|
*  readq_poll_timeout_atomic@p(...,E4,E5)
|
*  readb_relaxed_poll_timeout@p(...,E4,E5)
|
*  readb_relaxed_poll_timeout_atomic@p(...,E4,E5)
|
*  readw_relaxed_poll_timeout@p(...,E4,E5)
|
*  readw_relaxed_poll_timeout_atomic@p(...,Er,E5)
|
*  readl_relaxed_poll_timeout@p(...,E4,E5)
|
*  readl_relaxed_poll_timeout_atomic@p(...,E4,E5)
|
*  readq_relaxed_poll_timeout@p(...,E4,E5)
|
*  readq_relaxed_poll_timeout_atomic@p(...,E4,E5)
)  

@script:python depends on context@
p << checkrange.p;
timeout_us << checkrange.E5;
sleep_us << checkrange.E4;
@@

if str.isdigit(sleep_us):
   max = int(sleep_us)
   min = (max>>2)+1
   msg = "INFO: usleep_range(%d,%d) for %s total delay" % (min,max,timeout_us)
else:
   msg = "INFO: usleep_range max %s for %s total delay" % (sleep_us,timeout_us)

@script:python depends on report@
p << checkrange.p;
timeout << checkrange.E5;
sleep_us << checkrange.E4;
@@

if str.isdigit(sleep_us):
   if(0 < int(sleep_us) < 40):
      max = int(sleep_us)
      min = (max>>2)+1
      msg = "WARNING: usleep_range min (%d) less than 10us - consider increasing sleep_us to atleast 40 (now %d)" % (min,max)
      coccilib.report.print_report(p[0], msg)
   if(int(sleep_us) > 20000):
      msg = "WARNING: usleep_range max (%s) greater than 20ms - readx_poll_timout the right API here (uses hrtimers)?" % (sleep_us)
      coccilib.report.print_report(p[0], msg)

@script:python depends on org@
p << checkrange.p;
timeout << checkrange.E5;
sleep_us << checkrange.E4;
@@

if str.isdigit(sleep_us):
   if(0 < int(sleep_us) < 40):
      max = int(sleep_us)
      min = (max>>2)+1
      msg = "WARNING: usleep_range min (%d) less than 10us - consider increasing sleep_us to atleast 40 (now %d)" % (min,max)
      coccilib.org.print_todo(p[0], msg)
   if(int(sleep_us) > 20000):
      msg = "WARNING: usleep_range max (%s) greater than 20ms - readx_poll_timout the right API here (uses hrtimers)?" % (sleep_us)
      coccilib.org.print_todo(p[0], msg)
