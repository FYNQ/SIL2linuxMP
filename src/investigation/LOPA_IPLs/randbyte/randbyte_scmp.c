#include <stdio.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <fcntl.h>

#include <seccomp.h>
#include <linux/seccomp.h>      /* SECCOMP_MODE_STRICT */
#include <sys/prctl.h>          /* prctl */

#define DEV1	"/dev/urandom"
#define DEV2	"/dev/null"

int main(int argc, char **argv)
{
	unsigned char result;
	int fd1, fd2;
	char res_str[10] = {0};

	int rc = -1;
	scmp_filter_ctx ctx = NULL;

	fd1 = open(DEV1, O_RDONLY);
	fd2 = open(DEV2, O_WRONLY);

	ctx = seccomp_init(SCMP_ACT_KILL);
	if (ctx == NULL)
	    goto out;

	rc = seccomp_rule_add(ctx, SCMP_ACT_ALLOW, SCMP_SYS(exit_group), 0);
	if (rc != 0)
	      goto out;

	rc = seccomp_rule_add(ctx, SCMP_ACT_ALLOW, SCMP_SYS(close), 1,
	                            SCMP_A0(SCMP_CMP_EQ, fd1));
	if (rc != 0) {
		printf("Failed to setup rule!");
	    goto out;
	}

	rc = seccomp_rule_add(ctx, SCMP_ACT_ALLOW, SCMP_SYS(close), 1,
	                            SCMP_A0(SCMP_CMP_EQ, fd2));
	if (rc != 0) {
		printf("Failed to setup rule!");
	    goto out;
	}

	rc = seccomp_rule_add_exact(ctx, SCMP_ACT_ALLOW, SCMP_SYS(write), 1,
	                            SCMP_A0(SCMP_CMP_EQ, fd2));
	if (rc != 0) {
		printf("Failed to setup rule!");
	    goto out;
	}

	rc = seccomp_rule_add_exact(ctx, SCMP_ACT_ALLOW, SCMP_SYS(read), 1,
	                            SCMP_A0(SCMP_CMP_EQ, fd1));
	if (rc != 0) {
		printf("Failed to setup rule!");
	    goto out;
	}

	rc = seccomp_load(ctx);
	if (rc < 0) {
		printf("Failed to load filter rules!");
	     goto out;
	}

	read(fd1, &result, 1);

	sprintf(res_str, "%d", result);

	write(fd2, res_str, 2);

        rc = seccomp_reset(ctx, SCMP_ACT_KILL);
	if (rc < 0) {
	    printf("Failed to reset seccomp!");
	    goto out;
	}

out:
	seccomp_release(ctx);
	close(fd1);
	close(fd2);
        return -rc;
}
