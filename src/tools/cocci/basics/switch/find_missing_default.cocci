
Julia Lawals solution using positional variable inheritance.

Here is my solution for the switch without detection problem.  It is
probably pretty much the same as what Nicholas already proposed:

<snip>
I see no benefit from doing that.  The case is only there to satisfy the
SmPL parser, which for some reason doesn't allow just ...  There is no
intent to restrict what is matched in any way.
<snip>

@ok exists@
position p;
expression E;
@@
switch@p (E) {
default: ...
}

@bad exists@
position p != ok.p;
expression E,e;
@@
switch@p (E) {
case e: ...
}

@script: python@
p<<bad.p;
@@
print p[0].file, p[0].line

The false positives were due to a problem in
parsing_c/control_flow_c_build.ml
patch posted on cocci
  May 10 Julia Lawall "Re: [Cocci] Question about the use of "...when !=" in
    SmPL"
