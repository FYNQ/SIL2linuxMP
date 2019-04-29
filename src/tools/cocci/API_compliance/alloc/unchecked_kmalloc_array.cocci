/// check for missing NULL check before memset
//  ./drivers/staging/rdma/hfi1/chip.c:10132 
//  unsafe memset from allocation at 10131
//  in -next-20151214
//  reported-by Mike Marciniszyn <mike.marciniszyn@intel.com> 

virtual context
virtual org
virtual report

@badmemset@
expression mem,E;
position p1,p2;
identifier f;
statement S;
@@

<+...
*mem = kmalloc_array@p1(...);
  ... when != if (!mem || ...) S
      when != if (... && !mem) S
      when != if (mem == NULL || ...) S
      when != if (... && mem == NULL) S
      when != if (unlikely(mem == NULL)) S
      when != if (unlikely(!mem)) S
      when != if (likely(!mem)) S
      when != if (likely(mem == NULL)) S
(
*f@p2(...,mem,...);
|
E = mem;
|
mem = E;
)
...+>

@script:python@
p1 << badmemset.p1;
p2 << badmemset.p2;
@@

print "%s:%s unsafe use from unchecked allocation at %s" % (p1[0].file,p2[0].line,p1[0].line)
