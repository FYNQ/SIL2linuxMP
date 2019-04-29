// From: Lars-Peter Clausen <lars@metafoo.de>
// on Cocci@systeme.lip6.fr 12/03/2015
virtual report                                                                  
virtual org

@r1@
identifier fops;
identifier fn;
position p;
@@
struct tty_operations fops@p = {
    ...,
    .cleanup = fn,
    ...
};

@notfound@
identifier fops;
identifier fn;
position p != r1.p;
@@
*struct tty_operations fops@p = {
    ...
};

@script:python@
p << notfound.p;
@@

print "%s:%s no cleanup method provided" % (p[0].file,p[0].line)
