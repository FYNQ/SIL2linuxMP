virtual report

@empty@
identifier work;
parameter list[number] pl;
type ret_type;
position p;
@@

 ret_type work@p(pl)
 {
 }

@script:python@
count << empty.number;
func << empty.work;
ftype << empty.ret_type;
pos << empty.p;
@@
print "empty:%s:%s:%s (%s:%s)" % (pos[0].file,pos[0].line,func,ftype,count)

@wrapper@
identifier work,other;
parameter list[number] pl;
type ret_type;
position p;
@@

 ret_type work@p(pl)
 {
(
	other(...);
|
	return other(...);
)
 }

@script:python@
count << wrapper.number;
func << wrapper.work;
ftype << wrapper.ret_type;
pos << wrapper.p;
@@
print "wrapper:%s:%s:%s (%s:%s)" % (pos[0].file,pos[0].line,func,ftype,count)

@real@
identifier work;
parameter list[number] pl;
type ret_type;
position p != {wrapper.p,empty.p};
@@

 ret_type work@p(pl)
 {
  ...
 }

@script:python@
count << real.number;
func << real.work;
ftype << real.ret_type;
pos << real.p;
@@
print "function:%s:%s:%s (%s:%s)" % (pos[0].file,pos[0].line,func,ftype,count)

