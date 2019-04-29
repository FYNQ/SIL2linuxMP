Sources and good documentation about plugins are not easy to find. This summary tries
to collect the relevant information/sources.


Sources:

- linux kernel  scripts/gcc-plugins/randomize_layout_plugin.c -> how to find globals

- doxygen plugin doc [2] from dmalcom -> the same person makes gcc python plugin
  infrastructure.

- gcc compiler passes [3] to when the necessary information is available.

- debug plugins: plugins are hard to debug, there is a section provided here [1]

- 11.12 Statement and operand traversals

- blog from Roger Ferrer Ibanez working with GCC plugins

- blog Playing with GCC plugins

- josn for C++ [7]

[1] http://blog.adacore.com/bindings-gcc-plugins -> section: Help! My plugin went mad!
[2] https://dmalcolm.fedorapeople.org/gcc/2013-08-28/doxygen/html/index.html
[3] https://gcc.gnu.org/onlinedocs/gcc-4.9.4/gccint/Plugin-API.html
[4] https://gcc.gnu.org/onlinedocs/gccint/Statement-and-operand-traversals.html
[5] https://github.com/rofirrim/gcc-plugins
[6] https://rwmj.wordpress.com/2016/02/24/playing-with-gcc-plugins/
[7] https://github.com/nlohmann/json
