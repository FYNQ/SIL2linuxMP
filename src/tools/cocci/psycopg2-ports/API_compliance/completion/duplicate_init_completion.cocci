/* drop unecessary duplicated init_compltion calls
 * in patch mode one must be check that it is actually
 * the second init_completion that can be removed and not
 * the first.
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

/* flag duplicate initializations */
@d depends on patch && !(context || org || report)@
expression E,c.cmp;
identifier f;
position c.p,p1;
@@

  init_completion@p(cmp)
  ... when != E = cmp
      when != E = &cmp
      when != f(..., cmp, ...)
      when != f(..., &cmp, ...)
- init_completion@p1(cmp);

@dp depends on !patch && (context || org || report)@
identifier f;
expression E,c.cmp;
position c.p,p1;
@@

  init_completion@p(cmp)
  ... when != E = cmp
      when != E = &cmp
      when != f(..., cmp, ...)
      when != f(..., &cmp, ...)
  init_completion@p1(cmp);

@script:python depends on org@
p << dp.p1;
@@

msg="WARNING: possible duplicate init_completion"
coccilib.org.print_todo(p[0], msg)

@script:python depends on report@
p << dp.p1;
@@

msg="WARNING: possible duplicate init_completion"
coccilib.report.print_report(p[0], msg)
