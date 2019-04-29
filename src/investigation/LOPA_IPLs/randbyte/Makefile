
all:
	gcc -Wall -o randbyte randbyte.c
	gcc -Wall -o randbyte_fail randbyte_fail.c
	gcc -Wall -o randbyte_eh_fail randbyte_eh_fail.c
	gcc -Wall -o randbyte_eh_sanity_fail randbyte_eh_sanity_fail.c
	gcc -Wall -o randbyte_scmp randbyte_scmp.c -lseccomp
	gcc -Wall -o randbyte_scmp_fail randbyte_scmp_fail.c -lseccomp

clean:
	rm randbyte randbyte_fail randbyte_eh_fail randbyte_eh_sanity_fail randbyte_scmp randbyte_scmp_fail
