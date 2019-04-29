virtual report
virtual org

@check_open@
identifier f,call;
idexpression int fd;
expression E;
statement S;
position p;
@@

f(...) {
<+...
 fd = open(...,O_RDWR);
 ... when != fd = E;
     when != fd = C;
     when != fd = call(...)
     when != fd++;
     when != fd--;
     when != fd+=E;
     when != fd-=E;
 close@p(fd);
...+>
}


@script: python@
p<<check_open.p;
fn<<check_open.f;
@@
print "OK: fd opened was closed %s:%s line %s" % (p[0].file,fn, p[0].line)
