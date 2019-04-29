/* using O_SYNC|O_DIRECT for critical files
 * so that read-back is reliably 
 * a possible alternative would be mmaping those
 * files (not auditable though). 
 * This also should make posix_fallocate() unnecessary.
 *
 * Compile: gcc -O2 OSYNC_ODIRECT_open.c -o OSYNC_ODIRECT_open
 */
#define _GNU_SOURCE
#include <stdio.h>	/* printf */
#include <sys/types.h>	/* open */
#include <sys/stat.h>	/* open, S_IRUSR, S_IWUSR */
#include <fcntl.h>	/* open, O_EXCL, O_RDWR, fcntl */
#include <unistd.h>	/* read, write, close, sleep, fcntl */
#include <string.h>	/* strncpy */
#include <stdlib.h>	/* exit */
#include <errno.h>	/* perror */

#define EXCLFNAME "/tmp/junk"
#define TESTSTR "abcdefghij"
#define MINBLOCK 512

int main(char argc, char **argv) {
	int fd = -1;
	int ret=0;
	char wbuffer[MINBLOCK] = {0};
	char rbuffer[MINBLOCK] = {0};

	/* something to read back */	
	strncpy(wbuffer,TESTSTR,sizeof(TESTSTR));

	fd = open(EXCLFNAME, O_SYNC|O_EXCL|O_CREAT|O_RDWR, S_IRUSR|S_IWUSR);
	if(fd < 0) {
		perror("open");
		exit(-1);
	}
	if(fd)
		printf("%s opened successfully RW\n", EXCLFNAME);
	ret = write(fd, wbuffer, sizeof(wbuffer));
	if(ret < 0) {
		perror("write");
		exit(-1);
	}
	printf("write returned %d\n",ret);

	ret = lseek(fd,0,SEEK_SET);
	if(ret < 0) {
		perror("lseek");
		exit(-1);
	}
	ret = read(fd, rbuffer, sizeof(wbuffer));
	if(ret < 0) {
		perror("read");
		exit(-1);
	}
	printf("read returned %d\n",ret);

	if(strcmp(wbuffer,rbuffer) == 0)
		printf("%s,%s: match \n",wbuffer,rbuffer);
	
	close(fd);
	return 0;
}
