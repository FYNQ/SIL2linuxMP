import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from scipy import stats

HOST='127.0.0.1:7777'
VERSION_BASE="v4.4"
MAX_DOT = 45

tag_list = []

tag_list.append(VERSION_BASE)
for dot in range(1, MAX_DOT):
    tag_list.append("{0}.{1}".format(VERSION_BASE, dot))

v_data = pd.DataFrame()

v_data['from'] = tag_list[:-1]
v_data['to'] = tag_list[1:]
v_data['N'] = 0

for i in v_data.index:
    dl_url = "http://{0}/commitdm/linux-stable/{1}/{2}/fixes_data.csv".format(HOST, v_data.ix[i]['from'].replace(".","_"),v_data.ix[i]['to'].replace(".","_"))
    print(dl_url)
    try:
        read = pd.io.parsers.read_csv(dl_url)
        v_data.set_value(i, 'N_Fixes', len(read.index))
        v_data.set_value(i, 'Fixes_mean', read.time_to_fix.mean())
    except:
        print("No fixes tags in those stable fixes")
        v_data.set_value(i, 'N_Fixes', 0)
        v_data.set_value(i, 'Fixes_mean', np.nan)
    dl_url = "http://{0}/commitdm/linux-stable/{1}/{2}/commit_data.csv".format(HOST, v_data.ix[i]['from'].replace(".","_"),v_data.ix[i]['to'].replace(".","_"))
    read = pd.io.parsers.read_csv(dl_url)
    v_data.set_value(i, 'N', len(read.index))

print(v_data)

plt.plot(v_data.index, v_data['N'])
plt.plot(v_data.index, v_data['N_Fixes'])
plt.xticks(v_data.index, v_data['to'], rotation='vertical')
plt.title('comparision: stable bug-fix commits with(out) Fixes: tags in {} kernel'.format(VERSION_BASE))
plt.ylabel("Number of bug-fixes")
plt.xlabel("Kernel Versions")
plt.legend(["Stable Bug-Fixes", "Stable Bug-Fixes with Fixes: tag"])
plt.show()

gradient, intercept, r_value, p_value, std_err = stats.linregress(v_data['N_Fixes'], v_data['N'])

print ("Gradient and intercept", gradient, intercept)
print ("R-squared", r_value**2)
print ("p-value", p_value)

abline_values = [gradient * i + intercept for i in v_data['N_Fixes']]
plt.scatter(v_data['N_Fixes'], v_data['N'])
plt.plot(v_data['N_Fixes'], abline_values, 'b')
plt.title('bug-fix commits coupling with fixes tags {} kernel'.format(VERSION_BASE))
plt.ylabel("Stable Fixes")
plt.xlabel("Stable Fixes with Fixes: tag")

plt.show()

