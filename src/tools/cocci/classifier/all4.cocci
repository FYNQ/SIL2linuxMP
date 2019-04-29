virtual report

@empty@
identifier work;
type ret_type;
position p;
@@

 ret_type work@p(...)
 {
 }

@script:python@
func << empty.work;
pos << empty.p;
@@

print "e:%s:%s:%s" % (func,pos[0].file,pos[0].line)

@wrapper@
identifier work,other;
type ret_type;
expression E;
position p != empty.p;
@@

 ret_type work@p(...)
 {
(
	other(...);
|
	return other(...);
|
	return E;
)
 }

@script:python@
func << wrapper.work;
pos << wrapper.p;
@@

print "w:%s:%s:%s" % (func,pos[0].file,pos[0].line)

@real@
identifier work;
type ret_type;
position p != {wrapper.p,empty.p};
position p1,p2;
@@

 ret_type work@p(...)
 {@p1
  ...
 }@p2

@script:python@
func << real.work;
pos << real.p;
@@

print "f:%s:%s:%s" % (func,pos[0].file,pos[0].line)

@called@
identifier call,ret;
position p;
@@

(
    ret = call@p(...)
|
    call@p(...)
)

@script:python@
func << called.call;
pos << called.p;
@@

print "c:%s:%s:%s" % (func,pos[0].file,pos[0].line)
