/* from man 3 seccomp_init */
/* limit it to the system calls needed for writeing of a message
 */
#include <seccomp.h>
#include <linux/filter.h>	/* filter */
#include <unistd.h>		/* STDOUT_FILENO, write */
#include <string.h>		/* strlen */
#include <stdlib.h>		/* exit */
#include <linux/seccomp.h>	/* SECCOMP_MODE_STRICT */
#include <stdio.h>		/* NULL,perror */
#include <errno.h>		/* errno */
#include <sys/prctl.h>		/* prctl */
#include <sys/socket.h>		/* struct sock_fprog */
#include <sys/syscall.h>	/* SyS_* */
#include <stddef.h>		/* offsetof */

/* see https://eigenstate.org/notes/seccomp for the source of these macros*/
#define ArchField offsetof(struct seccomp_data, arch)

#define Allow(syscall) \
	BPF_JUMP(BPF_JMP+BPF_JEQ+BPF_K, SYS_##syscall, 0, 1), \
	BPF_STMT(BPF_RET+BPF_K, SECCOMP_RET_ALLOW)

struct sock_filter filter[] = {
	/* validate arch */
	BPF_STMT(BPF_LD+BPF_W+BPF_ABS, ArchField),
	BPF_JUMP(BPF_JMP+BPF_JEQ+BPF_K, AUDIT_ARCH_X86_64, 1, 0),
	BPF_STMT(BPF_RET+BPF_K, SECCOMP_RET_TRAP),

	/* load syscall */
	BPF_STMT(BPF_LD+BPF_W+BPF_ABS, offsetof(struct seccomp_data, nr)),

	/* list of allowed syscalls */
	Allow(write),
	Allow(exit_group), 

	/* and if we don't match above, die */
	BPF_STMT(BPF_RET+BPF_K, SECCOMP_RET_KILL),
};

struct sock_fprog filterprog = {
	.len = sizeof(filter)/sizeof(filter[0]),
	.filter = filter
};

int main(int argc, char *argv[])
{
	int rc = -1;
	scmp_filter_ctx ctx;
	char msg[] = "safe Hello, World!\n";

	/* for debuging SCMP_ACT_TRAP for
	 * production SCMP_ACT_KILL */
	ctx = seccomp_init(SCMP_ACT_TRAP);
	if (ctx == NULL)
		goto out;

	/* limit to syscall subset */
	if (prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0)) {
		perror("Could not start seccomp:");
		exit(1);
	}
	if (prctl(PR_SET_SECCOMP, SECCOMP_MODE_FILTER, &filterprog) == -1) {
		perror("Could not start seccomp:");
		exit(1);
	}

	write(STDOUT_FILENO,msg,strlen(msg));

	rc = seccomp_reset(ctx, SCMP_ACT_KILL);
	if (rc < 0)
		goto out;

out:
	seccomp_release(ctx);
	return -rc;
}
