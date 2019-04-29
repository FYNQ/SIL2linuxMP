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
	BPF_STMT(BPF_RET+BPF_K, SECCOMP_RET_KILL),

	/* load syscall */
	BPF_STMT(BPF_LD+BPF_W+BPF_ABS, offsetof(struct seccomp_data, nr)),

	/* list of allowed syscalls 
	 * - check with strace for
	 * everything that happens 
	 * after prctl() */
	Allow(write),
	Allow(fstat),
	Allow(mmap),
	Allow(exit_group), 

	/* and if we don't match above, die */
	BPF_STMT(BPF_RET+BPF_K, SECCOMP_RET_KILL),
};

struct sock_fprog filterprog = {
	.len = sizeof(filter)/sizeof(filter[0]),
	.filter = filter
};

scmp_filter_ctx setup_scmp(void){
	scmp_filter_ctx ctx;

	ctx = seccomp_init(SCMP_ACT_KILL);
	if (ctx == NULL)
		exit(1);


	/* limit to syscall subset */
	if (prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0)) {
		perror("Could not start seccomp:");
		exit(1);
	}
	if (prctl(PR_SET_SECCOMP, SECCOMP_MODE_FILTER, &filterprog) == -1) {
		perror("Could not start seccomp:");
		exit(1);
	}
	return ctx;
}

int drop_scmp(scmp_filter_ctx ctx) {
	int ret = 0;
	if (seccomp_reset(ctx, SCMP_ACT_KILL) < 0)
		ret = -1;
	seccomp_release(ctx);
	return ret;
}

int main(int argc, char *argv[])
{
	scmp_filter_ctx ctx;
	ctx = setup_scmp();

	printf("Hello, World!\n");

	return drop_scmp(ctx);
}
