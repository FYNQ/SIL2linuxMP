/* check for incorrect use of multiple init_completion on the
 * same struct completion and switch the reinitializations to use 
 * reinit_completion()
 *
 * Options: --no-includes --include-headers
 */
virtual context
virtual patch
virtual org
virtual report

/* mark first call to init_completion */
@c@
expression cmp;
position p;
@@

 init_completion@p(cmp)

/* flag incorrect reinitializations */
@d depends on patch && !(context || org || report)@
expression E,c.cmp;
identifier f;
position c.p,p1;
@@

  init_completion@p(cmp)
  <+...
(
  E = cmp
|
  E = &cmp
|
  f(..., cmp,...)
|
  f(..., &cmp,...)
)
  ...+>
- init_completion@p1(cmp)
+ reinit_completion(cmp)

@dp depends on !patch && (context || org || report)@
identifier f;
expression E,c.cmp;
position c.p,p1;
@@

  init_completion@p(cmp)
  <+...
(
  E = cmp
|
  E = &cmp
|
  f(..., cmp,...)
|
  f(..., &cmp,...)
)
  ...+>
  init_completion@p1(cmp)

@script:python depends on org@
p << dp.p1;
@@

msg="WARNING: possible reinit by init_completion"
coccilib.org.print_todo(p[0], msg)

@script:python depends on report@
p << dp.p1;
@@

msg="WARNING: possible reinit by init_completion"
coccilib.report.print_report(p[0], msg)
