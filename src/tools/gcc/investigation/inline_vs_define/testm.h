#define HZ 100
#define MSECS_PER_SEC 1000
#define TIMEOUT 100

#define msecs_to_jiffies(m)      			\
  (__builtin_constant_p (m) 				\
  ? ((m) * HZ / MSECS_PER_SEC ) : __msecs_to_jiffies(m))

unsigned long __msecs_to_jiffies(int m)
{
	return m * HZ / MSECS_PER_SEC ;
}
