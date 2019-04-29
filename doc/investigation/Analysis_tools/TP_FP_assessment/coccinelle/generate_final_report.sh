 #!/bin/bash
 
OUTPUT_FOLDER='report_final/'
if [ ! -d $OUTPUT_FOLDER ]; then
    mkdir $OUTPUT_FOLDER
fi

# path to your kernel sources
LINUX_PATH=/home/kradlak/linux-stable

# xpad config
REPORT_NAME=featured_report

python ../src/generate_template.py --errors_filename warnings/featured_warnings_minimal_set_100.txt \
--report_filename $REPORT_NAME  --dir_linux $LINUX_PATH --config_name 'FEATURED config' \
--cocci_categories cocci_categories.csv --comments featured_assessment.csv --tool_name 'Coccinelle' \
--kernel_version v4.19-rc1

mv $REPORT_NAME'.pdf'  $OUTPUT_FOLDER$REPORT_NAME'.pdf'



