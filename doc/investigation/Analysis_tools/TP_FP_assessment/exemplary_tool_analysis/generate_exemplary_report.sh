 #!/bin/bash
 
OUTPUT_FOLDER='exemplary_report/'
if [ ! -d $OUTPUT_FOLDER ]; then
    mkdir $OUTPUT_FOLDER
fi

# path to your kernel sources
LINUX_PATH=/home/kradlak/linux-stable


# xpad config
REPORT_NAME="exemplary_report"

python ../src/generate_template.py --errors_filename warnings/exemplary_warnings.txt \
--report_filename $REPORT_NAME  --dir_linux $LINUX_PATH --config_name 'XPAD config' \
--tool_name 'My tool' --kernel_version v4.19-rc1

mv $REPORT_NAME'.pdf'  $OUTPUT_FOLDER$REPORT_NAME'.pdf'


