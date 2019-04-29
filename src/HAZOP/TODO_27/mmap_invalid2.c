/* Clarify munmap semantics
 *
 * Compile: gcc -O2 mmap_invalid1.c -o mmap_invalid2
 *
 * mmunmap of an valid address (in this case a failure
 * of mmap encoded as MMAP_INVALID) returns failure
 *
 * munmap reports correctly if the mapping was assigned correctly
 * so for applications that are bespoke this is ok.
 * ret -1
 * ret -1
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
	/* invalid mapping (RW + ANONYMOUS)*/
	addr = mmap(0, 8092, PROT_WRITE|PROT_READ , MAP_ANONYMOUS, fd, 0);
	printf("ret %d\n",addr);
	/* unmapping fails properly */
	ret = munmap(addr, 8192);
	printf("ret %d\n",ret);
	return 0;
}
