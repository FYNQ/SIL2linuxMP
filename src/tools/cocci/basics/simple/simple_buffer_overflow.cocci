//Dan Carpenter <dan.carpenter@oracle.com>
//<snip>
//> It's pretty common to treat the first member of a struct as special.
//> What annoys me is when people do
//>
//> struct foo {
//>       int one, two, three;
//>       whatever;
//> };
//>
//> memcpy(&foo.one, src, sizoef(struct foo));
//>
//> Argh!?  These triger buffer overflows warnings in Smatch and I don't
//> see the point since &foo.one is less readable than &foo!  Oh well, I
//> think these were common enough, I had to treat it as idiomatic and add a
//> special case for them.
//><snip>
// 
// looks like most of this was fixed in the mean time !
// anyway its a nice patter for a buffer overflow !

virtual context
virtual patch
virtual org
virtual report

@uses_first@
identifier f;
idexpression s;
identifier e;
expression E;
position p;
@@

f(...){
<+...
* memcpy@p(&s.e,...,sizeof(s));
...+>
}


@script:python@
p << uses_first.p;
@@

print "%s:%s ugly memset" % (p[0].file,p[0].line)

