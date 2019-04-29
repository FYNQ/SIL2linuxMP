#include <sys/types.h>	/* open */
#include <sys/stat.h>	/* open */
#include <fcntl.h>	/* open */
#include <stdlib.h>	/* exit */

#define FNAME "/tmp/junk"

int main(int argc, char **argv){
	int fd;
	fd = open(FNAME,O_RDWR);
	printf("%d\n",fd);
	if(fd < 0) {
		perror("open failed with %d\n",fd);
		exit(-1);
	}
	close(fd);
	return 0;
}
