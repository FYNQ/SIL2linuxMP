#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <mqueue.h>
#include <errno.h>

#include "common.h"

/*
 * Compile: gcc -O2 -lrt client_msg_size.c -o client_msg_size 
 * Execute: ./client_msg_size 
 */


int main(int argc, char **argv)
{
    mqd_t mq;
    struct mq_attr attr;
    char buffer[MAX_SIZE];
    char buff_long[]  = "123456";
    char buff_short[]  = "1234";
    char buff_exact[]  = "12345";
    int ret;
    /* initialize the queue attributes */
    attr.mq_flags = 0;
    attr.mq_maxmsg = 1;
    attr.mq_msgsize = MAX_SIZE;
    attr.mq_curmsgs = 0;

    /* open the mail queue */
    mq = mq_open(QUEUE_NAME, O_CREAT | O_WRONLY | O_NONBLOCK, 0644, &attr);
    CHECK((mqd_t)-1 != mq);

    printf("send shorter message\n");
    ret = mq_send(mq, buff_short, strlen(buff_short), 0);
    if (ret == -1){
        printf("Return value: %d\n", ret);
        int errsv = errno;
        if (errsv == EMSGSIZE){
            printf("Error msg size\n");
        }
    }

    printf("send shorter message\n");
    ret = mq_send(mq, buff_exact, strlen(buff_exact), 0);
    if (ret == -1){
        printf("Return value: %d\n", ret);
        int errsv = errno;
        if (errsv == EMSGSIZE){
            printf("Error msg size\n");
        }
    }

    printf("send too long message\n");
    ret = mq_send(mq, buff_long, strlen(buff_long), 0);
    if (ret == -1){
        printf("Return value: %d\n", ret);
        int errsv = errno;
        if (errsv == EMSGSIZE){
            printf("Error msg size\n");
        }
    }

    /* cleanup */
    CHECK((mqd_t)-1 != mq_close(mq));
    mq_unlink(QUEUE_NAME);
    return 0;
}

