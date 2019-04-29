#ifndef _CONST_P_H
#define _CONST_P_H

#include "timeconst.h"

extern inline unsigned long __msecs_to_jiffies(const unsigned int m);
unsigned long msecs_to_jiffies(const unsigned int m)
{
	if(__builtin_constant_p(m)){
		if((int)m < 0)
			return 0;
#if HZ <= MSEC_PER_SEC
		return (m) * HZ / MSECS_PER_SEC;
#else
		return (m) * 2 * HZ / MSECS_PER_SEC;
#endif
	} else
		__msecs_to_jiffies(m);
}
#endif
