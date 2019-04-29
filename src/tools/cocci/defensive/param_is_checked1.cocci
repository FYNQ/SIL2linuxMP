// Find functions passing a pointer where the
// pointer is checked before used in the called function
// V1: very incomplete - just playing with this for now
//     basically it works - needs some extensions to 
//     make it complete though.
//
// Comments:
// Options: --no-includes --include-headers

virtual context
virtual org
virtual report

// it must be checked on ALL paths ! */
@match exists@
type T;
identifier ptr;
identifier f;
identifier i;
position p;
@@
void f(...,T *ptr,...)
{                                                                              
<+...
*	if@p(!ptr)
		return;
...+>
}

@script:python@
p << match.p;
fn << match.f;
@@

print "%s:%s void function %s checks pointer argument" % (p[0].file,p[0].line,fn)
