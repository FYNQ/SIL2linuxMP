#include <stdlib.h>	/* malloc */

int main (int argc, char **argv) {
	int y = 3;
	int *x;
	x = malloc(sizeof (int));
	*x = 5;
	*x = y;
}
