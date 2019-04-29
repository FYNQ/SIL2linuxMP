#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <mqueue.h>
#include <errno.h>

#include "common.h"


/*
 * Compile: gcc -O2 -lrt client.c -o client
 * Execute: ./client msg_count [block|nonblock]
 *
 */

int main(int argc, char **argv)
{
    mqd_t mq;
    struct mq_attr attr;
    struct mq_attr oattr;
    char buffer[MAX_SIZE];
    char buff_short[] = "1234";
    char buff_long[]  = "123456";
    char buff_exact[] = "12345";
    int ret;
    int msg_cnt;

    /* initialize the queue attributes */
    attr.mq_flags = 0;
    attr.mq_maxmsg = 3;
    attr.mq_msgsize = MAX_SIZE;
    attr.mq_curmsgs = 0;

    if (argc < 3) {
        fprintf(stderr, "Usage: %s 5 [block|nonblock]\n", argv[0]);
        exit(EXIT_FAILURE);
    }

    int bflag = -1;
    if (!strcmp(argv[2], "block")){
        bflag = 0;
        printf("blocking mode\n");
    }
    if (!strcmp(argv[2], "nonblock")){
        bflag = O_NONBLOCK;
        printf("nonblocking mode\n");
    }


    /* open the mail queue */
    mq = mq_open(QUEUE_NAME, O_CREAT | O_WRONLY, 0644, &attr);
    CHECK((mqd_t)-1 != mq);
    /* get current queue attributes*/
    mq_getattr(mq, &oattr);
    printf("Current attr: msgsize %d, maxmsg %d, curmsgs %d, flags %d\n",
            oattr.mq_msgsize, oattr.mq_maxmsg, oattr.mq_curmsgs, oattr.mq_flags);

    /* set current queue attributes*/
    attr.mq_flags = bflag;
    mq_setattr(mq, &attr, &oattr);
    mq_getattr(mq, &oattr);
    printf("Set attr: msgsize %d, maxmsg %d, curmsgs %d, flags %d\n",
            oattr.mq_msgsize, oattr.mq_maxmsg, oattr.mq_curmsgs, oattr.mq_flags);

    msg_cnt = atoi(argv[1]);
    int i;
    for(i=0; i<msg_cnt; i++){
        ret = mq_send(mq, buff_short, strlen(buff_short), 0);
    	printf("mq_send ret: %d\n",ret);
        if (ret == -1){
            int errsv = errno;
            if (errsv == EAGAIN){
                printf("Try later\n");
            }
        }
        /* set opposite blocking configuration */
        attr.mq_flags ^= O_NONBLOCK;

        mq_setattr(mq, &attr, &oattr);
        mq_getattr(mq, &oattr);
        printf("Test pattern: msgsize %d, maxmsg %d, curmsgs %d, flags %d\n",
            oattr.mq_msgsize, oattr.mq_maxmsg, oattr.mq_curmsgs, oattr.mq_flags);

        /* set correct blocking configuration */
        attr.mq_flags = bflag;
        mq_setattr(mq, &attr, &oattr);
        mq_getattr(mq, &oattr);
        printf("Correct pattern msgsize %d, maxmsg %d, curmsgs %d, flags %d\n",
            oattr.mq_msgsize, oattr.mq_maxmsg, oattr.mq_curmsgs, oattr.mq_flags);
    }
    /* cleanup */
    CHECK((mqd_t)-1 != mq_close(mq));

    mq_unlink(QUEUE_NAME);

    return 0;
}

