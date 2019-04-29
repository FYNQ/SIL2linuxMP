/* from man 3 seccomp_init */
/* printf not allowed here due to printf calling fstat (__NR_fstat == 5)
 * -> kill the process
 * [3886337.574134] audit: type=1326 audit(1449073613.800:3): auid=1000 uid=0 
 *                  gid=0 ses=1227 pid=20433 comm="2" exe="/root/seccomp/2" 
 *                  sig=9 syscall=5 compat=0 ip=0x7f8c5fe3af84 code=0x0
 */
#include <seccomp.h>
#include <linux/seccomp.h>	/* SECCOMP_MODE_STRICT */
#include <stdio.h>		/* NULL */
#include <sys/prctl.h>		/* prctl */

int main(int argc, char *argv[])
{
	int rc = -1;
	scmp_filter_ctx ctx;

	ctx = seccomp_init(SCMP_ACT_KILL);
	if (ctx == NULL)
		goto out;

	prctl(PR_SET_SECCOMP, SECCOMP_MODE_STRICT);
	printf("safe print message - killed !\n");

	rc = seccomp_reset(ctx, SCMP_ACT_KILL);
	if (rc < 0)
		goto out;

out:
	seccomp_release(ctx);
	return -rc;
}
