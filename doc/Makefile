.PHONY: all clean

SUBDIRS := $$(find . -name Makefile | grep -v '^./Makefile' | sed -e 's@/Makefile@@' | sort | uniq)

all:
	for DIR in $(SUBDIRS); do $(MAKE) -C $$DIR $@; done

clean:
	for DIR in $(SUBDIRS); do $(MAKE) -C $$DIR $@; done

