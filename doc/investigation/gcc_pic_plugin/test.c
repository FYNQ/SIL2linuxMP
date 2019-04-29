#include <stdio.h>
#include "test.h"

static int res;
int resi;
int res2;


struct info{
    int a;
    int b;
    char *c;
};


struct info g_info;

static int add(int a, int b){
    return a + b;
}

int maxl(int a, int b) {
      return a > b ? a : b;
}

int main(int argc, char **argv) {

    struct info l_info;

    struct minfo{
        int a;
        int b;
        char *c;
    };


    struct minfo ldef;
    ldef = (struct minfo) { .a = 1, .b = 0 }; 
    int x;
    int *z;
    int i = 20;
    x = 20;
    l_info.a = 20;
    l_info.b = 20;
    ldef.b = 20;
    x = max(20,30);

    printf("%d\n", x);
    for (i = 0; i < 20; i++){
        res = add(l_info.a, l_info.b);
        printf("a + b = %d\n", res);
    }
    return 0;
}

