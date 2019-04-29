/* from man 3 seccomp_init */
/* write is allowed but the folowing
 *[3887310.689313] audit: type=1326 audit(1449074587.417:10): auid=1000 uid=0 
 *                 gid=0 ses=1227 pid=20581 comm="3" exe="/root/seccomp/3" 
 *                 sig=9 syscall=231 compat=0 ip=0x7f124a527ab9 code=0x0
 */
#include <seccomp.h>
#include <unistd.h>		/* STDOUT_FILENO, write */
#include <string.h>		/* strlen */
#include <linux/seccomp.h>	/* SECCOMP_MODE_STRICT */
#include <stdio.h>		/* NULL */
#include <sys/prctl.h>		/* prctl */

int main(int argc, char *argv[])
{
	int rc = -1;
	scmp_filter_ctx ctx;
	char msg[] = "safe print message ?\n";

	ctx = seccomp_init(SCMP_ACT_KILL);
	if (ctx == NULL)
		goto out;

	prctl(PR_SET_SECCOMP, SECCOMP_MODE_STRICT);
	write(STDOUT_FILENO,msg,strlen(msg));

	rc = seccomp_reset(ctx, SCMP_ACT_KILL);
	if (rc < 0)
		goto out;

out:
	seccomp_release(ctx);
	return -rc;
}
