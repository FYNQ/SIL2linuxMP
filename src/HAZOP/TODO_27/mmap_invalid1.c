/* Clarify munmap semantics
 *
 * Compile: gcc -O2 mmap_invalid1.c -o mmap_invalid2
 *
 * munmap of an invalid address returns success - no
 * side-effects other than persistent mappings.
 *
 * hofrat@debian:~/C$ ./a.out 
 * ret -1
 * ret 0
 */
#include <stdio.h>
#include <sys/mman.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <fcntl.h>

int main (int argc, char **argv) {
	void *addr=NULL;
	int fd=-1;
	int ret = -1;

	fd=open("/tmp/junk",O_RDONLY);
	/* invalid mapping - files can not be ANON 
	 * compile warning is not relevant for this */
	ret = mmap(0, 8092, PROT_WRITE|PROT_READ , MAP_ANONYMOUS, fd, 0);
	printf("ret %d\n",ret);
	/* unmapping succeeds anyway */
	ret = munmap(0, 8192);
	printf("ret %d\n",ret);
	return 0;
}
