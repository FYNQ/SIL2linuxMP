/* match the entire content of a switch case body */
virtual report
virtual org

@rule@
position p;
statement S;
@@
switch (...)
{
 case...:...
* default:...@p
}

@script: python@
p<<rule.p;
@@
print "%s %s" % (p[0].file, p[0].line)

