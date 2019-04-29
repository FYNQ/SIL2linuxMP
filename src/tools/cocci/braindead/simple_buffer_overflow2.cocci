// extension suggested by Julia Lawal
// check in the sizeof for the T as well 
// now this finds 3 cases in the kernel
//
virtual context
virtual patch
virtual org
virtual report

@uses_first@
identifier f;
type T;
idexpression T s;
identifier e;
position p;
@@

f(...){
<+...
(
* memcpy@p(&s.e,...,sizeof(s));
|
* memcpy@p(&s.e,...,sizeof(T));
)
...+>
}


@script:python@
p << uses_first.p;
fn << uses_first.f;
@@

print "%s:%s.%s WARNING: memcpy copying entire struct to first element" % (p[0].file,fn,p[0].line)

