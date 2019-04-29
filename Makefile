.PHONY: all doc clean

all: doc pm_docs wi

doc:
	$(MAKE) -i -k -C doc

pm_docs:
	$(MAKE) -i -k -C pm/pm_docs

wi:
	$(MAKE) -i -k -C pm/working_instructions

clean:
	$(MAKE) -C doc $@

