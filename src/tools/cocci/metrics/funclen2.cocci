/* brute foce length of functions that explicidly return
 * 
 * hofrat@debian01:~/git/dlcdm/linux-stable$ cut -f 5 -d ":"
../funlen3_4_4_56.log | sort -n | uniq -c | more
 *  187 1
 *   32 2
 *   47 3
 *18493 4
 * 5420 5
 * 2123 6
 *  693 7
 *  420 8
 *  221 9
 *  110 10
 *  100 11
 *  ...
 *    1 52
 *    1 66
 *    1 146
 * as of 4.4.56 - very few long functions in this categorie
 * mean=4.626655, sd=1.802031
 */
virtual report

@l2@
identifier f;
position p1,p2;
@@

f@p1(...) {
 return...;
 ...when != return...;
}@p2
 
@script:python@
p1 << l2.p1;
p2 << l2.p2;
func << l2.f;
@@
len = (int(p2[0].line) - int(p1[0].line) + 1)
print "%s:%s:%s:%s:%d" % (p1[0].file,func,p1[0].line,p2[0].line,len)
