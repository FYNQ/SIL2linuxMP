virtual context
virtual patch
virtual org
virtual report

@match@
identifier f,ret;
position p;
type T1,T2;
@@

T1 f(...) {
 T2 ret;
<+...
* return@p ret
;
...+>
}

@script:python@
p << match.p;
T1 << match.T1;
T2 << match.T2;
@@

if T1 != T2:
 print "%s:%s WARNING: return of wrong type" % (p[0].file,p[0].line)
