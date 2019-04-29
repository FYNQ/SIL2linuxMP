/* Sanity thread stack address check
 *
 * compile: gcc -O2 -lpthread pthread_cond_timedwait_impl.c -o pthread_cond_timedwait_impl
 * usage: ./pthread_cond_timedwait_impl
 *
 * enter "start" to start thread
 * enter "inc" to increment gx variable
 *
 */


#define _GNU_SOURCE     /* To get pthread_getattr_np() declaration */
#include <pthread.h>    /* Thread lib */
#include <stdio.h>      /* snprintf */
#include <stdlib.h>
#include <unistd.h>     /* read, write, close, sleep, fcntl */
#include <errno.h>      /* perror */
#include <sys/mman.h>   /* mmap */
#include <string.h>     /* memset */
#include <time.h>       /* clock_gettime */

#include "common.h"

#define handle_error_en(en, msg) \
        do { errno = en; perror(msg); exit(EXIT_FAILURE); } while (0)


#define TIMEOUT     3  /* in seconds */


int gx = 0;
pthread_mutex_t mtx = PTHREAD_MUTEX_INITIALIZER;
pthread_cond_t cond = PTHREAD_COND_INITIALIZER;


static void *
thread_start(void *arg)
{
    int s = 0;
    struct timespec time_out;
    struct timespec now;
    pthread_condattr_t cattr;

    s = pthread_condattr_init(&cattr);
    if (s != 0)
        handle_error_en(s, "pthread_cond_init");

    s = pthread_condattr_setclock(&cattr, CLOCK_MONOTONIC);
    if (s != 0)
        handle_error_en(s, "pthread_condattr_setclock");

    s = pthread_cond_init(&cond, &cattr);
    if (s != 0)
        handle_error_en(s, "pthread_cond_init");


    s = clock_gettime(CLOCK_MONOTONIC, &now);
    if (s < 0)
        handle_error_en(s, "clock_gettime");

    /* set time out to 5 seconds */
    time_out.tv_sec = now.tv_sec + TIMEOUT;
    time_out.tv_nsec = now.tv_nsec;
    printf("Thread started!\n");
    while (gx == 0) {
        s = pthread_cond_timedwait(&cond, &mtx, &time_out);
        if(s == ETIMEDOUT){
            printf("Time Out\n");
            exit(EXIT_SUCCESS);
        }
        else
            printf("Signal received\n");
    }
    exit(EXIT_SUCCESS);         /* Terminate all threads */
}

int
main(int argc, char *argv[])
{
    pthread_t thr;
    pthread_attr_t attr;
    int s;
    char buffer[MAX_SIZE];
    /* Init thread attributes */
    s = pthread_attr_init(&attr);
    if (s != 0)
        handle_error_en(s, "pthread_attr_init");

    printf("1. Start thread by enter \"start\"\n");
    printf("2. Increment global variable enter \"inc\" \n");

    while(1){
        printf("> ");
        fflush(stdout);

        memset(buffer, 0, MAX_SIZE);
        fgets(buffer, MAX_SIZE, stdin);
        if(!strncmp(buffer, START, strlen(START))){
            s = pthread_create(&thr, &attr, &thread_start, NULL);
            if (s != 0)
                handle_error_en(s, "pthread_create");
        }
        if(!strncmp(buffer, INC, strlen(INC))){
            pthread_mutex_lock(&mtx);
            gx += 1;
            pthread_mutex_unlock(&mtx);
            pthread_cond_signal(&cond);
        }
    }

    s = pthread_attr_destroy(&attr);
    if (s != 0)
        handle_error_en(s, "pthread_attr_destroy");

   pause();    /* Terminates when other thread calls exit() */
}
