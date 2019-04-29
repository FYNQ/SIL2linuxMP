#include <stdio.h>

int foo(int var){
	var = var + 3;
	printf("var %d\n",var);
	return var;
}

int main(int argc, char **argv){
	int a=42;
	int b=0;
	b=foo(a);
	printf("%d %d\n",a,b);
	return 0;
}
