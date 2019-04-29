#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <netlink/netlink.h>
#include <netlink/route/link.h>
#include <netlink/route/link/veth.h>

int main(int argc, char **argv)
{
	int err;
	struct nl_sock *sk;

	assert(argc == 4);

	sk = nl_socket_alloc();
	assert(sk != NULL);

	err = nl_connect(sk, NETLINK_ROUTE);
	assert(err == 0);

	err = rtnl_link_veth_add(sk, argv[1], argv[2], atoi(argv[3]));
	assert(err == 0);

	nl_close(sk);

	return EXIT_SUCCESS;
}
