// Find functions where return type and signature do not match
// V2: with the suggestions/improvements from Julia Lawal added this
// now finds about 10 times as many bad cases ...
//
// Comments:
// Options: --no-includes --include-headers

virtual context
virtual org
virtual report

@match exists@
type T1,T2;
idexpression T1 call;
idexpression T2 ret;
identifier f;
position p0,p1;
@@

f@p0(...) {
<+...
* ret = call@p1(...)
...+>
}

@script:python@
p0 << match.p0;
p1 << match.p1;
fn << match.f;
T1 << match.T1;
T2 << match.T2;
@@

print "%s:%s WARNING: assignment of of wrong type - %s != %s" % (p0[0].file,p0[0].line,T1,T2)
