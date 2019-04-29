
Compile plugin
--------------

To compile the gcc plugin you need the gcc sources (debian jessie version 6.3.0). 
Copy plugin source to gcc-6.3.0/gcc directory and compile plugin by:

```
$ gcc -g -I`gcc -print-file-name=plugin`/include -fpic -shared -o structsizes.so gcc_struct.cc
```

Compile kernel
--------------

make CC='gcc -fplugin=./structsizes.so -fplugin-arg-structsizes-log=OUT_DIR' 

OUT_DIR should be /tmp/pch/gcc-c-plugin

