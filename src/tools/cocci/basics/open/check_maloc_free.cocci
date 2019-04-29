virtual report
virtual org

@check_open@
identifier f,call;
idexpression char *b;
expression E;
statement S;
position p;
@@

f(...) {
<+...
 b = malloc(...);
 ...
 free@p(b);
 ... when != b
 return E ;
...+>
}


@script: python@
p<<check_open.p;
fn<<check_open.f;
@@
print "OK: malloced buffer freed in %s:%s line %s" % (p[0].file,fn, p[0].line)
