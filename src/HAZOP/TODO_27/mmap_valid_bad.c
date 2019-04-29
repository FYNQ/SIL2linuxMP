/* Clarify munmap semantics
 *
 * Compile: gcc -O2 mmap_valid_bad.c -o mmap_valid_bad
 *
 * munamp returns no error if the unmaped area is larger
 * than the initial mmaped area. But has destructive
 * side-effects
 *
 * hofrat@debian:~/C$ ./a.out 
 * map 7f959054f000
 * ret 0
 * Segmentation fault
 */

#include <stdio.h>
#include <sys/mman.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <fcntl.h>

int main (int argc, char **argv) {
	void *addr=NULL;
	void *map=NULL;
	int fd=-1;
	int ret = -1;

	fd=open("/tmp/junk",O_RDWR);
	/* valid mapping */
	map = mmap(0, 8092, PROT_WRITE|PROT_READ ,MAP_SHARED , fd, 0);
	if (map == MAP_FAILED) {
		close(fd);
		perror("Error mmapping the file");
	}
	printf("map %lx\n",map);
	/* unmapping succeeds anyway */
	ret = munmap(map, 16384);
	printf("ret %d\n",ret);
	return 0;
}
