virtual context
virtual patch
virtual org
virtual report

@assign@
identifier f,ret;
typedef bool;
symbol false;
symbol true;
position p;
@@

bool f(...) {
 int ret;
<+...
* return@p ret
;
...+>
}

@script:python@
p << assign.p;
@@

print "%s:%s return should be boolean true/false" % (p[0].file,p[0].line)
