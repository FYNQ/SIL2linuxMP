#include <stdio.h>
#include <stdlib.h>	/* exit */
#include <unistd.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <string.h>

#define DEV1	"/dev/urandom"
#define DEV2	"/dev/null"

int open_device(char *dev_name, int flags)
{
	int fd;
	char retstr[100] = {0};

	fd = open(dev_name, flags);
	if (fd == -1) {
		strcpy(retstr, "Failed to open: ");
		strcat(retstr, dev_name);
		perror(retstr);
		exit(-1);
	}

	return fd;
}

int main(int argc, char **argv)
{
	unsigned char result;
	int fd1, fd2, ret;
	char res_str[10] = {0};

	fd1 = open_device(DEV1, O_RDWR);
	fd2 = open_device(DEV2, O_RDWR);

	ret = read(fd2, &result, sizeof(unsigned char));
	if (ret != sizeof(unsigned char)) {
		if (ret < 0)
			perror("Error Reading: ");
		else if (ret < sizeof(unsigned char))
			printf("Error Reading: too few bytes! %d < %ld\n",
					ret, sizeof(unsigned char));
		else
			printf("Error Reading: too many bytes! %d > %ld\n",
					ret, sizeof(unsigned char));
		exit(-1);
	}

	sprintf(res_str, "%d", result);

	ret = write(fd2, res_str, 2);
	if (ret == -1) {
		perror("Error Writing: ");
		exit(-1);
	}

	close(fd1);
	close(fd2);

	return ret;
}
