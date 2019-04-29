 #!/bin/bash
 
OUTPUT_FOLDER='report/'
if [ ! -d $OUTPUT_FOLDER ]; then
    mkdir $OUTPUT_FOLDER
fi

# path to your kernel sources
LINUX_PATH=/home/kradlak/linux-stable

# featured config
REPORT_NAME=featured_report
python ../src/generate_template.py --errors_filename warnings/featured_warnings_minimal_set_100.txt \
--report_filename $REPORT_NAME  --dir_linux $LINUX_PATH --config_name 'FEATURED config' \
--cocci_categories cocci_categories.csv --tool_name 'Coccinelle' --kernel_version v4.19-rc1

mv $REPORT_NAME'.tex'  $OUTPUT_FOLDER$REPORT_NAME'.tex'
mv $REPORT_NAME'.pdf'  $OUTPUT_FOLDER$REPORT_NAME'.pdf'



# i7 config
REPORT_NAME=i7_report
python ../src/generate_template.py --errors_filename warnings/i7_warnings_minimal_set_100.txt \
--report_filename $REPORT_NAME  --dir_linux $LINUX_PATH --config_name 'i7 config' \
--cocci_categories cocci_categories.csv --tool_name 'Coccinelle' --kernel_version v4.19-rc1

mv $REPORT_NAME'.tex'  $OUTPUT_FOLDER$REPORT_NAME'.tex'
mv $REPORT_NAME'.pdf'  $OUTPUT_FOLDER$REPORT_NAME'.pdf'


# default config
REPORT_NAME=default_report
python ../src/generate_template.py --errors_filename warnings/default_warnings_minimal_set_100.txt \
--report_filename $REPORT_NAME  --dir_linux $LINUX_PATH --config_name 'DEFAULT config' \
--cocci_categories cocci_categories.csv --tool_name 'Coccinelle' --kernel_version v4.19-rc1

mv $REPORT_NAME'.tex'  $OUTPUT_FOLDER$REPORT_NAME'.tex' 
mv $REPORT_NAME'.pdf'  $OUTPUT_FOLDER$REPORT_NAME'.pdf'


# allno config
REPORT_NAME=allno_report
python ../src/generate_template.py --errors_filename warnings/allno_warnings_minimal_set_100.txt \
--report_filename $REPORT_NAME  --dir_linux $LINUX_PATH --config_name 'ALLNO config' \
--cocci_categories cocci_categories.csv --tool_name 'Coccinelle' --kernel_version v4.19-rc1

mv $REPORT_NAME'.tex'  $OUTPUT_FOLDER$REPORT_NAME'.tex'
mv $REPORT_NAME'.pdf'  $OUTPUT_FOLDER$REPORT_NAME'.pdf'
