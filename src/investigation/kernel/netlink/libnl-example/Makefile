PRJ	:= rtnl_link_veth_add
CC	:= gcc
CFLAGS	:= -Wall -Wextra -O2
CFLAGS	+= $(shell pkg-config --cflags libnl-3.0 libnl-route-3.0)
LDLIBS	:= $(shell pkg-config --libs libnl-3.0 libnl-route-3.0)

.PHONY: default all clean test

default: test

all: $(PRJ)

clean:
	$(RM) $(PRJ)

test:
	## sudo apt-get install libnl-3-dev libnl-route-3-dev
	$(MAKE) --no-print-directory clean
	$(MAKE) --no-print-directory all
	sudo NLDBG=4 NLCB=debug ./$(PRJ) veth0 veth1 $(shell pidof init)
	ip link list
	sudo ip link delete veth0
