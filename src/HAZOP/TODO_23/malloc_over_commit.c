#define _GNU_SOURCE
#include <stdio.h>     /* printf */
#include <sys/types.h> /* open */
#include <sys/stat.h>  /* open, S_IRUSR, S_IWUSR */
#include <fcntl.h>     /* open, O_EXCL, O_RDWR, fcntl */
#include <unistd.h>    /* read, write, close, sleep, fcntl */
#include <string.h>    /* strncpy */
#include <stdlib.h>    /* exit */
#include <errno.h>     /* perror */
#include <malloc.h>    /* mallopt */
#include <signal.h>    /* signals  */
#include <sys/mman.h>


/* Handler for accessing memory out of defined range
 *
 * Compile: gcc -Wall -O0 malloc_over_commit.c -o mmap_over_commit
 *
 * */

#define TOP_PAD   1
#define EXCLFNAME "/tmp/junk"

void my_signal_handler(int sig)
{
    /* Do not use printf here!  */
    write(STDERR_FILENO, "SEGFAULT!\n", 10);
    signal(SIGSEGV, my_signal_handler); // reset the signal handler for SIGSEGV
    abort();
}

int main(int argc, char *argv[])
{
    int i = 0;
    char *ptr;
    size_t pagesize;

    /* 
     * setup sigsegv handler 
     */

    signal(SIGSEGV, my_signal_handler);
    if(strcmp(argv[1], "on") == 0){
        /* mallopt set M_TOP_PAD */
        if (mallopt(M_TOP_PAD, 0x0) != 1){
            perror("mallopt() failed with M_TOP_PAD");
        }
    }
    pagesize = sysconf(_SC_PAGE_SIZE);

    printf("malloc one page \n");
    ptr =  malloc(0x1000);
    memset(ptr, -1, pagesize);
    for (i = 0x1000; i < 5*pagesize; i++){
        printf("index: 0x%x\n", i);
        *(ptr + i) = 0x0;
    }
 
    signal(SIGSEGV, SIG_DFL);  // restore default behavior
}
