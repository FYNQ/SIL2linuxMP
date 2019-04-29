virtual context
virtual patch
virtual org
virtual report

@assign@
expression E1,E2;
constant C;
position p;
statement S1;
@@

<+...
(
* if@p(E1!=E2 && E1!=E2) S1
|
* if@p(E1!=E2 || E1!=E2) S1
|
* if@p(E1==E2 && E1==E2) S1
|
* if@p(E1==E2 || E1==E2) S1
|
* if@p(E1<=E2 && E1<=E2) S1
|
* if@p(E1<=E2 || E1<=E2) S1
|
* if@p(E1>=E2 && E1>=E2) S1
|
* if@p(E1>=E2 || E1>=E2) S1
|
* if@p(E1>E2 && E1>E2) S1
|
* if@p(E1>E2 || E1>E2) S1
|
* if@p(E1==C && E1==C) S1
|
* if@p(E1==C || E1==C) S1
|
* if@p(E1==C && E1==C) S1
|
* if@p(E1==C || E1==C) S1
|
* if@p(E1<=C && E1<=C) S1
|
* if@p(E1<=C || E1<=C) S1
|
* if@p(E1>=C && E1>=C) S1
|
* if@p(E1>=C || E1>=C) S1
|
* if@p(E1>C && E1>C) S1
|
* if@p(E1>C || E1>C) S1
)
...+>

@script:python@
p << assign.p;
@@

print "%s:%s redundant logic expression" % (p[0].file,p[0].line)
