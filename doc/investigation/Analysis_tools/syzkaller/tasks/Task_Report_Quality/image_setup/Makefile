.PHONY: clean purge

wheezy.%.img: wheezy create-image.sh
	./create-image.sh $*

wheezy: debian-wheezy.tar prepare-image.sh
	./prepare-image.sh

debian-wheezy.tar: download-image.sh
	./download-image.sh

clean:
	-sudo umount wheezy/run/shm
	-sudo rm -rf wheezy
	-rm wheezy.id_rsa
	-rm wheezy.id_rsa.pub
	-rm wheezy.*.img

purge: clean
	-rm -f debian-wheezy.tar

