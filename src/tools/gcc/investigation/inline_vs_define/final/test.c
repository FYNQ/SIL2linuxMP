#include <stdio.h>
#include "test.h"
#include "timeconst.h"

int main(int argc, char **argv) {
	//unsigned int m = atoi(argv[1]);
	unsigned int m = TIMEOUT;
	printf("%lu\n",msecs_to_jiffies(m));
	return 0;
}	
