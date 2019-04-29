# Readme

## bash 

change ulimit for opened files to 10000

```
$ ulimit -n 9999
```


## Linux kernel

### Modification

Depending on the compiler and the Kernel version the Makefile needs to be adapted:


Makefile
--------

```
KBUILD_CFLAGS  += $(call cc-option,-ffunction-sections,)
```
to:
```
KBUILD_CFLAGS  += $(call cc-option,-ffunction-sections,-no-pie)
```

The following files

./init/do_mounts_md.c
./init/initramfs.c
./init/do_mounts_initrd.c
./init/do_mounts.c

disable the CHECKER function by:

#ifdef __CHECKER__
#undef __CHECKER__
#warning "Sparse checking disabled for this file"
#endif

Those section are commented by the run_checker.py tool automaticaly!

## Run checker

### Paramters

-k ... kernel config
-p ... patch which impact shall be checked
-c ... kernel commit to check against
-t ... kernel tag to check against
-s ... kernel tag range end

- Only one option -c or -t can be used at the same time.

If the t or c option is missing the checked out version will be used. So you
have to know what version is checked out!

- Only one option -s or -p can be used at the same time.

The -s option generates a patch series like git format-patch v4.4..v4.5

### Examples

e.g. Create series patch -t v4.4 -s v4.5 (git format-patch style)

a) Example I: Check against range of based git tags

Check how many patches affect a certain range . E.g. v4.3 .. v4.4

```
patch_impact_checker $ python3 run_checker.py -t v4.3 -s v4.4 -k tinyconfig > v4.4_v4.5_check.log

patch_impact_checker $ python3 cross.py -k tinyconfig -p patch_series_output_directory -s v4.4 -k tinyconfig -p patch_file_name
```

b) Example II: Check against a certain patch

```
patch_impact_checker $ python3 run_checker.py -t v4.3 -p patch_file_name -k tinyconfig > v4.4_v4.5_check.log
```


# Debug

1) run checker with:

python3 run_checker.py -k tinyconfig -p tests/insn_struct.diff


2) Edit conf.py

```
DEBUG = False
```
to
```
DEBUG = True
```

In run_checker.py at the bottom change the:

- path to path you want to debug. Available versions are located in the local
  build directory.

- patch to the patch you want to analyse. Test diffs are located in the tests
  directory.

# Limitations

-  In case a function declaration has been changed the tool would not detect
   this case directly. Though if a declaration or a type of the declararation
   has been changed the following source has modifications too, which the
   tool would detect.

-  As only executed instructions are taken and at the moment the length of a
   function can not be determined properly - cocci takes too much time and the
   python plugin only detects the first and the last statement - a change after
   the last statement would not be catched.

