#ifndef COMMON_H_
#define COMMON_H_

#define QUEUE_NAME  "/test_queue3"
#define MAX_SIZE    5
#define MSG_STOP    "exit"

#define CHECK(x) \
    do { \
        if (!(x)) { \
            fprintf(stderr, "%s:%d: ", __func__, __LINE__); \
            perror(#x); \
            exit(-1); \
        } \
    } while (0) \


#endif /* #ifndef COMMON_H_ */

