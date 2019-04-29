virtual report

@sempty@
identifier work;
parameter list[number] pl;
type ret_type;
position p;
@@

static inline ret_type work@p(pl) 
 {
 }

@script:python@
func << sempty.work;
count << sempty.number;
ftype << sempty.ret_type;
pos << sempty.p;
@@
print "empty static inline:%s:%s:%s (%s:%s)" % (pos[0].file,pos[0].line,func,ftype,count)

@empty@
identifier work;
parameter list[number] pl;
type ret_type;
position p != sempty.p;
@@

inline ret_type work@p(pl) 
 {
 }

@script:python@
func << empty.work;
count << empty.number;
ftype << empty.ret_type;
pos << empty.p;
@@
print "empty inline:%s:%s:%s (%s:%s)" % (pos[0].file,pos[0].line,func,ftype,count)

@swrapper@
identifier work,other;
parameter list[number] pl;
type ret_type;
position p;
@@

 static inline ret_type work@p(pl)
 {
(
	other(...);
|
	return other(...);
)
 }

@script:python@
count << swrapper.number;
func << swrapper.work;
ftype << swrapper.ret_type;
pos << swrapper.p;
@@
print "static wrapper:%s:%s:%s (%s:%s)" % (pos[0].file,pos[0].line,func,ftype,count)

@wrapper@
identifier work,other;
parameter list[number] pl;
type ret_type;
position p != swrapper.p;
@@

 inline ret_type work@p(pl)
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

@sreal@
identifier work;
parameter list[number] pl;
type ret_type;
position p != {wrapper.p,empty.p};
position p1,p2;
@@

 static inline ret_type work@p(pl)
 {@p1
  ...
 }@p2

@script:python@
count << sreal.number;
func << sreal.work;
ftype << sreal.ret_type;
pos << sreal.p;
start << sreal.p1;
end << sreal.p2;
@@
print "static inline function:%s:%s:%s (%s:%s) len %d" % (pos[0].file,pos[0].line,func,ftype,count,int(end[0].line)-int(start[0].line))

@real@
identifier work;
parameter list[number] pl;
type ret_type;
position p != {wrapper.p,empty.p,sempty.p,swrapper.p,sreal.p};
position p1,p2;
@@

 inline ret_type work@p(pl)
 {@p1
  ...
 }@p2

@script:python@
count << real.number;
func << real.work;
ftype << real.ret_type;
pos << real.p;
start << real.p1;
end << real.p2;
@@
print "inline function:%s:%s:%s (%s:%s) len %d" % (pos[0].file,pos[0].line,func,ftype,count,int(end[0].line)-int(start[0].line))

