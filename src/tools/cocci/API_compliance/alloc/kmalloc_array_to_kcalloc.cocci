/// check for kmalloc_array+memset usage and
// consolidate to kcalloc.
// 
// the when block is probably wrong/broken - but it seems
// to trigger false positives or miss cases if simplified
// TODO: review this mess...

virtual context
virtual org
virtual report

@needzeromem@
expression mem;
position p;
statement S;
@@

<+...
*mem = kmalloc_array@p(...);
  ... when != if (!mem || ...) S
      when != if (... && !mem) S
      when != if (mem == NULL || ...) S
      when != if (... && mem == NULL) S
      when != if (unlikely(mem == NULL)) S
      when != if (unlikely(!mem)) S
      when != if (likely(!mem)) S
      when != if (likely(mem == NULL)) S
*memset(mem,0,...); 
...+>

@script:python@
p << needzeromem.p;
@@

print "%s:%s should this be using kcalloc ?" % (p[0].file,p[0].line)
