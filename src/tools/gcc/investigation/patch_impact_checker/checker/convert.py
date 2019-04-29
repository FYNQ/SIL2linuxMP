import os

def _get_structs(path):
    res = {}
    with open(path + '/struct_def.log') as content:
        for i in content:
            if 'ENUM' in i:
                continue
            i = i.strip('\n')
            a = i.split(' ')
            try:
                s_name = a[0].split(':')[0]
                s_elem = a[0].split(':')[1]
                s_file = a[1].split(':')[0]
                s_line = a[1].split(':')[1]

                if s_name not in res:
                    res.update({ s_name : [] })
                res[s_name].append((s_elem, s_file, s_line))
            except:
                print(i)

    result = {}

    for i in res:
        first = res[i][0][2]
        last = res[i][len(res[i])-1][2]
        result.update({ i : { '@start-line' : first,
                              '@end-line' : last,
                              '@file' :  res[i][0][1] }})
    del(res)
    return result

def get_structs(path):
    res = {}
    with open(path + '/struct_def.log') as content:
        for i in content:
            if 'ENUM' in i:
                continue
            i = i.strip('\n')
            a = i.split(' ')
            try:
                s_name = a[0]
                s_file = a[1].split(':')[0]
                s_range = a[1].split(':')[1]
                s_start = s_range.split('-')[0]
                s_end   = s_range.split('-')[1]

                if s_name not in res:
                    res.update({ s_name : {
                                '@start-line' : s_start,
                                '@end-line' : s_end,
                                '@file' :  s_file
                        } })
            except:
                print(i)

    return res

