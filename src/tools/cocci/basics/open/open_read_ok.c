#include <stdio.h>	/* printf */
#include <stdlib.h>	/* malloc */
#include <string.h>	/* memset */
#include <unistd.h>	/* read */
#include <sys/types.h>	/* open */
#include <sys/stat.h>	/* open */
#include <fcntl.h>	/* open */
#include <stdlib.h>	/* exit */
#include <errno.h>	/* EAGAIN */

#define FNAME "/tmp/junk"
#define BUFFSIZE 4096

int main(int argc, char **argv)
{
	int fd;
	int len = 0;
	int off = 0;
	char *buff;

	buff = malloc(BUFFSIZE);
	if (!buff)
		return -1;

	memset(buff, 0, BUFFSIZE);

	fd = open(FNAME, O_RDWR);
	if (fd < 0) {
		perror("open failed");
		exit(-1);
	}

	do {
		len = read(fd, buff + off, BUFFSIZE);
		if (len < 0 && len != -EAGAIN) {
			perror("read failed");
			exit(-1);
		}
		off += len;
	} while (len > 0);

	printf("buff: %s\n", buff);

	close(fd);
	free(buff);
	return 0;
}
