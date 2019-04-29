#include <stdio.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <linux/errno.h> /* EACCES */

#include <seccomp.h>
#include <linux/seccomp.h>      /* SECCOMP_MODE_STRICT */
#include <sys/prctl.h>          /* prctl */

#define TMPFILE	"/tmp/foobar"

int main(int argc, char **argv)
{
	int fd;

	int rc = -1;
	scmp_filter_ctx ctx = NULL;

	ctx = seccomp_init(SCMP_ACT_KILL);
	if (ctx == NULL)
	    goto out;

	rc = seccomp_rule_add(ctx, SCMP_ACT_ALLOW, SCMP_SYS(open), 1, 
			SCMP_CMP(1, SCMP_CMP_MASKED_EQ, O_RDWR, O_RDWR));
	if (rc != 0) {
		printf("Failed to setup open rule!");
	      goto out;
	}

	rc = seccomp_rule_add(ctx, SCMP_ACT_ALLOW, SCMP_SYS(exit_group), 0);
	if (rc != 0) {
		printf("Failed to setup exit_group rule!");
	      goto out;
	}

	rc = seccomp_rule_add(ctx, SCMP_ACT_ALLOW, SCMP_SYS(close), 0,
	                            SCMP_A0(SCMP_CMP_EQ, fd));
	if (rc != 0) {
		printf("Failed to setup close rule!");
		goto out;
	}

	rc = seccomp_load(ctx);
	if (rc < 0) {
		printf("Failed to load filter rules!");
	     goto out;
	}

	fd = open(TMPFILE, O_RDONLY);
	   if (fd < 0) {
		printf("Error opening file!");
	        goto out;

	}

        rc = seccomp_reset(ctx, SCMP_ACT_KILL);
	if (rc < 0) {
	    printf("Failed to reset seccomp!");
	    goto out;
	}

out:
	seccomp_release(ctx);
	close(fd);
        return -rc;
}
