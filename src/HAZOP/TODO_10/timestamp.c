/* NTP updates during standby - resolution is to
 * simply record both timestamps as well as mandate
 * the use of ajdtimex rather than settimeofday or
 * hwclock -s 
 *
 * compile: gcc -O2 HAZOP_10_timestamp.c -o HAZOP_10_timestamp -lrt 
 */
#include <stdio.h>	/* snprintf */
#include <sys/types.h>	/* open */
#include <sys/stat.h>	/* open, S_IRUSR, S_IWUSR */
#include <time.h>	/* clock_gettime, CLOCK_MONOTONIC, CLOCK_REALTIME */
#include <fcntl.h>	/* open, O_EXCL, O_RDWR, fcntl */
#include <unistd.h>	/* read, write, close, sleep, fcntl */
#include <stdlib.h>	/* exit */
#include <errno.h>	/* perror */

#define EXCLFNAME "/tmp/junk"	/* if it exists - fail */
#define TESTDATA 0.0012345	/* dummy data */
#define MINBLOCK 512		/* see open() O_DIRECT Note */
#define NUMLOOPS 3600 /* roughly 1h time for an NTP jump */

int main(char argc, char **argv) {
	int fd = -1;
	struct timespec abs_now;
	struct timespec wall_now;
	int ret=0;
	int len=0;
	int testrun = NUMLOOPS;
	char wbuffer[MINBLOCK] = {0};

	fd = open(EXCLFNAME, O_SYNC|O_EXCL|O_CREAT|O_RDWR, S_IRUSR|S_IWUSR);
	if(fd < 0) {
		perror("open");
		exit(-1);
	}

	while(testrun--) {
		ret = clock_gettime(CLOCK_MONOTONIC, &abs_now);
		if(ret < 0) {
			perror("clock_gettime:MONOTONIC");
			exit(-1);
		}
		ret = clock_gettime(CLOCK_REALTIME, &wall_now);
		if(ret < 0) {
			perror("clock_gettime:REALTIME");
			exit(-1);
		}
		ret = snprintf(wbuffer,MINBLOCK,"%f,%d:%d,%d:%d\n",
			       TESTDATA,
			       wall_now.tv_sec,wall_now.tv_nsec,
			       abs_now.tv_sec,abs_now.tv_nsec);
		if(ret < 0) {
			perror("snprintf");
			exit(-1);
		} else 
			len = ret;

		ret = write(fd, wbuffer, len);
		if(ret < 0) {
			perror("write");
			exit(-1);
		}
		sleep(1);
	}
	close(fd);
	return 0;
}
