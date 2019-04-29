#include <stdio.h>

int bar(void)
{
	int x=2;
	if (x) {
		printf("1\n");
	} else {
		printf("2|3\n");
	}	
	return 0;
}

int foo(void)
{
	int x=2;
	if (x) {
		printf("2|3\n");
	}
}

