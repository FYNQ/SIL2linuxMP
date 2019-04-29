#include <stdio.h>	/* printf, fprintf, perror */
#include <stdlib.h>	/* malloc, srand, rand */
#include <string.h>	/* memset */
#include <sys/mman.h>	/* mlockall */
#include <sys/types.h>	/* getpid */
#include <unistd.h>	/* getpid */


#define BUFFERSIZE 4096

int main(int argc, char ** argv) {
	char *buffer = NULL;
	int rpattern = 0;
	int i = 0;

	/* lock into ram */
	if(mlockall(MCL_CURRENT|MCL_FUTURE) != 0) {
		perror("mlockall:");
		return -1;
	}

	/* perpare random pattern */
	srand((int)getpid());
	rpattern = rand();

	/* allocate */
	buffer=malloc(BUFFERSIZE);
	if(!buffer) 
		return -1;

	/* set and check */	
	memset(buffer, rpattern, BUFFERSIZE);
	for(i=0; i<BUFFERSIZE-1; i++) {
		if(buffer[i] != (char)rpattern)
			fprintf(stderr,"memset failed");
	}
	/* do something with this buffer */	

	free(buffer);
	printf("done\n");
	return 0;
}
