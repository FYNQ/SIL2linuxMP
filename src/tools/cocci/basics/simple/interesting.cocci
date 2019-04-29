virtual report
virtual org

@interesting@
type T;
identifier x;
expression E;
position p;
@@

<+...
(
T *x;
| 
x = malloc(...)
| 
 *x =@p E;
)
...+>

@script: python@
p<<interesting.p;
@@
print "*x assigned at %s %s" % (p[0].file, p[0].line)
