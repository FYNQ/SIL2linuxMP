///Find conditions where if and else branch (partially or fully) match
// There can be false positives for partial branch matching e.g.
// 1 if (cond) {
// 2	i=3;
// 3	var = array[i];
// 4	i++;
// 5	var += array[i];
// 6 } else {
// 7	i=1;
// 8	var = array[i];
// 9	i++;
// 10	var += array[i];
// 11 }
// in which case lines 4 and 9 would be reported
// In the linux kernel though it did not see to actually report
// false positives.
//
// Comments:
// Options: --no-includes --include-headers

virtual context
virtual org
virtual report

@cond@
identifier f;
statement S1;
position p1,p2;
@@

f@p1
<+...
* if@p2 (...) S1 else S1
...+>

@script:python@
p1 << cond.p1;
p2 << cond.p2;
fn << cond.f;
@@

print "%s:%s:%s WARNING: condition with no effect (if branch == else)" % (p1[0].file,fn,p2[0].line)
