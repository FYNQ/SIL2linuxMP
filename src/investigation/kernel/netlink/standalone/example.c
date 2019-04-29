#include <asm/types.h>
#include <assert.h>
#include <linux/netlink.h>
#include <linux/rtnetlink.h>
#include <net/if.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <sys/socket.h>
#include <sys/types.h>

int main(int argc, char **argv)
{
	int fd;
	int ret;
	struct sockaddr_nl sa;
	struct request_struct {
		struct nlmsghdr nh;
		struct ifinfomsg ifi;
		char attrbuf[512];
	} req;
	struct rtattr *rta;
	unsigned int pid = 1500;

	assert(argc == 3);
	pid = atoi(argv[2]);

	/* TODO SOCK_RAW vs SOCK_DGRAM */
	fd = socket(AF_NETLINK, SOCK_RAW, NETLINK_ROUTE);
	assert(fd > 0);

	memset(&sa, 0, sizeof(sa));
	sa.nl_family = AF_NETLINK;
	sa.nl_groups = RTMGRP_LINK | RTMGRP_IPV4_IFADDR;

	ret = bind(fd, (struct sockaddr *) &sa, sizeof(sa));
	assert(ret != -1);

	memset(&req, 0, sizeof(req));
	req.nh.nlmsg_len = NLMSG_LENGTH(sizeof(struct ifinfomsg));
	req.nh.nlmsg_flags = NLM_F_REQUEST;
	req.nh.nlmsg_type = RTM_NEWLINK;
	req.ifi.ifi_family = AF_UNSPEC;
	req.ifi.ifi_index = if_nametoindex(argv[1]);
	req.ifi.ifi_change = 0xffffffff; /* ??? */
	rta = (struct rtattr *)(((char *) &req) + NLMSG_ALIGN(req.nh.nlmsg_len));
	rta->rta_type = IFLA_NET_NS_PID;
	rta->rta_len = RTA_LENGTH(sizeof(unsigned int));
	req.nh.nlmsg_len = NLMSG_ALIGN(req.nh.nlmsg_len) + RTA_LENGTH(sizeof(pid));
	memcpy(RTA_DATA(rta), &pid, sizeof(pid));

	ret = send(fd, &req, req.nh.nlmsg_len, 0);
	assert(ret == req.nh.nlmsg_len);

	return EXIT_SUCCESS;
}
