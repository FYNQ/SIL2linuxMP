#include <stdio.h>
#inclued "testm.h"

int main(int argc, char **argv) {
	int m = TIMEOUT;
	//int m = atoi(argv[1]);
	printf("%lu\n",msecs_to_jiffies(m));
	return 0;
}	
