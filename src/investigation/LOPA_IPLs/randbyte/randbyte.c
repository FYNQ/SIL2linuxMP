#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <fcntl.h>

#define DEV1	"/dev/urandom"
#define DEV2	"/dev/null"

int main(int argc, char **argv)
{
	unsigned char result;
	int fd1, fd2, ret;
	char res_str[10] = {0};

	fd1 = open(DEV1, O_RDONLY);
	fd2 = open(DEV2, O_WRONLY);

	ret = read(fd1, &result, 1);

	sprintf(res_str, "%d", result);

	ret = write(fd2, res_str, strlen(res_str));

	close(fd1);
	close(fd2);

	return ret;
}
