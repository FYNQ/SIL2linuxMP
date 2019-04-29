virtual report
virtual org

@check_open@
identifier f;
idexpression int fd;
expression E;
statement S;
position p;
@@

f(...) {
<+...
 fd = open@p(...,O_RDWR);
 ... when != fd
 if (fd < 0) 
(
 exit(E);
|
 return E;
|
 {
 ...
?   perror(...);
(
   return E;
|
   exit(E);
)
 }
)
...+>
}

@script: python@
p<<check_open.p;
fn<<check_open.f;
@@
print "OK: open return checked at %s:%s line %s before use of fd" % (p[0].file,fn, p[0].line)
