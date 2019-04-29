/* function length in .c files that do not explicidly return
 * entire kernel 4.4.56 
 * mean=21.53162, sd=34.62905, 
 * Min.   :   1.00  
 * 1st Qu.:   7.00  
 * Median :  13.00  
 * Mean   :  21.53  
 * 3rd Qu.:  25.00  
 * Max.   :4443.00  
 */
 
virtual report

@l1@
identifier f;
position p1,p2;
@@

/* these are effectively void funcs on ly! */
f@p1(...) {
 ...when != return...;
}@p2
 
@script:python@
p1 << l1.p1;
p2 << l1.p2;
func << l1.f;
@@
len = (int(p2[0].line) - int(p1[0].line) + 1)
print "%s:%s:%s:%s:%d" % (p1[0].file,func,p1[0].line,p2[0].line,len)
