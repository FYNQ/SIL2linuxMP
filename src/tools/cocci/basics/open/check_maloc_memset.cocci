virtual report
virtual org

@check_open@
identifier f;
idexpression char *b;
expression E,err;
position p;
@@

f(...) {
<+...
 b = malloc@p(E);
 ... when != fd
 if (b == NULL)
(
 exit(err);
|
 return err;
|
 {
 ...
?   perror(...);
(
   return err;
|
   exit(err);
)
 }
)
 memset(b,0,E);
...+>
}

@script: python@
p<<check_open.p;
fn<<check_open.f;
@@
print "OK: %s:%s checked malloc erturn (line %s) and memset to 0 before use" % (p[0].file,fn, p[0].line)
