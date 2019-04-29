PRJ	:= example
CC	:= gcc
CFLAGS	:= -Wall -Wextra -O2
LDFLAGS	:= -static
SHELL	:= bash

.PHONY: default all clean test

default: test

all: $(PRJ)

clean:
	$(RM) $(PRJ)

test:
	$(MAKE) --no-print-directory clean
	$(MAKE) --no-print-directory all
	sudo ip link add veth0 type veth peer name veth1
	sudo unshare --fork --net bash -c 'sleep 2 && ip link list' & sleep 1 && sudo ./$(PRJ) veth1 $$(pidof unshare) && wait
