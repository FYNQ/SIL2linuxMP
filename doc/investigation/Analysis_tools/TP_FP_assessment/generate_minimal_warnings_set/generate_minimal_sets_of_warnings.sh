 #!/bin/bash
 
python  minimal_set.py  --w v4.19-rc1_bugs.txt --min_conf xpad_defconfig/data_pre.json  --lts
python  minimal_set.py  --w v4.19-rc1_bugs.txt --min_conf i7_x86_64_minimal_defconfig/data_pre.json  --lts
python  minimal_set.py  --w v4.19-rc1_bugs.txt --min_conf default_x86_64_defconfig/data_pre.json  --lts
python  minimal_set.py  --w v4.19-rc1_bugs.txt --min_conf allno_x86_64_defconfig/data_pre.json  --lts

python  minimal_set.py  --w v4.19-rc1_bugs.txt --all
