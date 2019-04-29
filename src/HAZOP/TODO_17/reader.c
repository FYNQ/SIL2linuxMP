/* open a file O_EXCL|O_CREAT|O_RDWR for owner              
 * and then simply wait so that the other test
 * case (reader) has an opportunity
 *
 * reader side
 *
 * compile: gcc -O2 IO_Setu__As_well_as_3023_reader.c
 *              -o IO_Setu__As_well_as_3023_reader
 */
#include <stdio.h>	/* printf */
#include <sys/types.h>	/* open */
#include <sys/stat.h>	/* open, S_IRUSR, S_IWUSR */
#include <fcntl.h>	/* open, O_EXCL, O_RDWR */
#include <unistd.h>	/* read, write, close, sleep */
#include <stdlib.h>	/* exit */
#include <errno.h>	/* perror */

#define EXCLFNAME "/tmp/junk"

int main(char argc, char **argv) {
	int fd = -1;

	fd = open(EXCLFNAME, O_RDONLY, S_IRUSR|S_IWUSR);
	if(fd < 0) {
		perror("open");
		exit(-1);
	}
	if(fd)
		printf("%s opened successfully RO\n", EXCLFNAME);
	close(fd);
	return 0;
}
