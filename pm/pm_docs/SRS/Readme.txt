This is a project template.

Just copy it over and start requirements management.

Generate the SRS document
-------------------------

To generate the SRS document, you will need a special
version of rmtoo, and the ogsn tool.

If you are working in a Debian/Ubuntu environment, SIL2LinuxMP
provides Debian packages to install in your system.

However, using the rmtoo and osgn source distribution without
packaging it and installing it with Debian, is also straight-forward.

Steps:

  - Watch out for the prerequisites of rmtoo and osgn.
    In most cases, you probably need to install the graphviz
    and configparser python packages, e.g., through pip.

    `pip install graphviz configparser`

  - Clone Andreas Platschek's rmtoo repository from github
    and checkout the branch v23_SIL2_features.

    `git clone https://github.com/andipla/rmtoo.git --branch v23_SIL2_features`

    We will refer to the path of this repository as <rmtoo-repository-path>.


  - Change your working directory to the SIL2LinuxMP's SRS directory.

    `cd <SIL2LinuxMP-repository-path>/pm/pm_docs/SRS`


  - Adjust the Makefile to not use the Debian-default pathes.

    For the rmtoo tool, comment out the lines setting RMTOO_CALL,
    RMTOO_CONTRIB_DIR and exporting PYTHONPATH.

    This would result in something close to the following diff:

        ```
        -RMTOO_CALL="rmtoo"
        -RMTOO_CONTRIB_DIR=/usr/share/doc/rmtoo
        -export PYTHONPATH=/usr/share/pyshared/
        +# RMTOO_CALL="rmtoo"
        +# RMTOO_CONTRIB_DIR=/usr/share/doc/rmtoo
        +# export PYTHONPATH=/usr/share/pyshared/
        ```

    For the osgn tool, set the OSGN_CALL variable to the
    source location.

    This would result in something close to the following diff:

        ```
        -OSGN_CALL=osgn
        +OSGN_CALL=python ../../../src/investigation/ogsn/ogsn3.py
        ```

  - Set adjusted paths in bash environment with the `setenv.sh` script,
    which is located in the SRS directory.

    `source ./setenv.sh <rmtoo-repository-path>`


  - Now you can generate the SRS with `make`.
