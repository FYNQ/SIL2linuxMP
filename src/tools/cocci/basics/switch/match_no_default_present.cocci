virtual report
virtual org

@hascase@
position p;
@@
switch@p (...)
{
 case...:...
}

@hasdefault@
@@
switch (...)
{
 default:...
}

@script: python depends on hascase && !hasdefault@
p<<hascase.p;
@@
print "%s %s" % (p[0].file, p[0].line)

