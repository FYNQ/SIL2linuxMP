virtual context
virtual patch
virtual org
virtual report

@assign@
constant C;
position p;
@@

<+...
(
* C@p == C
|
* C@p != C
|
* C@p <= C
|
* C@p < C
)
...+>

@script:python@
p << assign.p;
@@

print "%s:%s bad/useless conditional" % (p[0].file,p[0].line)
