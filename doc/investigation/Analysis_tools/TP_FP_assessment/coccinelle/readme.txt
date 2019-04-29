To generate this report in the first step follow the instructions presented in ../readme.txt

This report was generate for kernel version v4.19-rc1. To use the same commit 
$ cd your_path/linux-stable
$ git checkout 5b394b2 -b v4.19-rc1

To generate preliminary report run shell script
$ bash $ bash generate_exempalary_report.sh

To generate final report use shell script
$ bash generate_final_report.sh

For Coccinelle tool there is a special arg --cocci_categories which allow to include a predifined 
warnings categories for each Coccinele rules. The categories will be include using following parametrs

--cocci_categories cocci_categories.csv

Currently, the assessment is finished for Full-featured example config.
The assessment for other kernel configurations will be continued.

