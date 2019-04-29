// and the simple version from Julia Lawal
// find all if that have no else
virtual report
virtual org

@ifonly@
function f;
statement S1;
position p;
@@
f (...){
<...
*if@p (...) S1
...>
}

@script: python@
p<<ifonly.p;
@@
print "%s:%s if with no else" % (p[0].file, p[0].line)

