#define _GNU_SOURCE
#include <stdio.h>     /* printf */
#include <sys/types.h> /* open */
#include <sys/stat.h>  /* open, S_IRUSR, S_IWUSR */
#include <fcntl.h>     /* open, O_EXCL, O_RDWR, fcntl */
#include <unistd.h>    /* read, write, close, sleep, fcntl */
#include <string.h>    /* strncpy */
#include <stdlib.h>    /* exit */
#include <errno.h>     /* perror */

#include <signal.h>    /* signals  */
#include <sys/mman.h>


/* Handler for accessing mmap out of defined range
 *
 * Compile: gcc -Wall -O2 mmap_range_handler.c -o mmap_range_handler 
 * Create /tmp/junk file by: echo "asdfghjkl" > /tmp/junk
 * */


#define EXCLFNAME "/tmp/junk"

void my_signal_handler(int sig)
{
    /* Do not use printf here!  */
    write(STDERR_FILENO, "SEGFAULT!\n", 10);
    /* restore default behavior */
    signal(SIGSEGV, my_signal_handler); 
    abort();
}

int main()
{
    int fd;
    char *addr;
    size_t pagesize;
    int i = 0;
    /* setup sigsegv handler */
    signal(SIGSEGV, my_signal_handler);
    /* open file  */
    fd = open(EXCLFNAME, O_SYNC|O_CREAT|O_RDWR, S_IRUSR|S_IWUSR);

    if(fd < 0) {
        perror("open");
        exit(EXIT_FAILURE);
    }
    pagesize = sysconf(_SC_PAGE_SIZE);
    printf("Page size: %zu", pagesize);
    addr = mmap(NULL, pagesize, PROT_READ | PROT_WRITE, MAP_PRIVATE, fd, 0);
    if (addr == MAP_FAILED){
        perror("mmap");
        exit(EXIT_FAILURE);
    }
    /* Access memory */
    for (i = 4096; i < 10*pagesize; i++){
        printf("index: %d\n", i);
        *(addr + i) = 0x0;
    }
    /* restore default behavior */
    signal(SIGSEGV, SIG_DFL);
}
