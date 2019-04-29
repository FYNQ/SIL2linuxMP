#from unidiff import PatchSet

import patch
import logging
import convert as convert
import helper as hlp


to_filt = ['struct', 'enum', '( ... )', 'void', '*', 'const', 'char',
           'unsigned int', 'int','long', 'union', 'unsigned' , 'signed ',
           'unsigned long', '', 'void *', 'void ( ... )', 'int ( ... )',
           'unsigned long ( ... )', 'long ( ... )', 'void ( * )( ... )',
           'signed long long', 'long long']


class do:
    def __init__(self, gcc_out, diss_data, glob_data, path):
        self.logger = logging.getLogger('PIC_logger')
        self.path = path
        self._diss_data = diss_data.data
        self.str_def = convert.get_structs(path)
        self.struct_info = glob_data.data_items
        self.decl_info = glob_data.data_decl
        self.glob_data = glob_data
        self.gcc_out = gcc_out
        self.logger.info("Get function length")
        self.fun_len_info = hlp.get_fun_len(self.gcc_out)
        self.file_lst = []
        self.type_lst = {}
        self.user_type = []
        self._needs = {}
        self.logger.info("Collect types")
        self._types = self._collect(gcc_out, diss_data.data)
        self.res = {}
        self.type_decl = []
        self.removed = 0
        self.added = 0

    def find_ident(self, ident):
        n = self.glob_data.find_by_ident(ident)
        item = None
        if len(n) > 0:
            for e in n.keys():
                if '@end-line' in n[e].keys() and  '@start-line' in n[e].keys():
                    if n[e]['@start-line'] != n[e]['@end-line']:
                        item = e
        return item

    def add_to_needed(self, item, info):
        if item not in self._needs:
            self._needs.update ({ item : [] })
        else:
            if info not in self._needs[item]:
                self._needs[item].append(info)

    """ Deal with globals

    """
    def process_globals(self, data):
        res = {}
        for cu in  data.keys():
            res.update({ cu : [] })
            fbase = self.path + '/gcc-plugin/'
            fname = cu + '.glob.json'
            glob_data = hlp.load_json(fbase, fname)
            if glob_data == None:
                self.logger.info("No globals in file: %s" % cu)
                continue

            for func_name in glob_data.keys():
                for data in glob_data[func_name]:
                    res[cu].append({ 'file' : data['decl_file'],
                                     'line' : data['decl_line'],
                                     'name' : data['node'],
                                     'used' : data['loc']
                                   })

        return res

    def check_globals(self, data, dissect):
        res = {}
        self.logger.info("\n\n*** A) Extern Variable can not be resolved\n")
        self.logger.info('{:<25} {:>20} {:>25}'.format('Var ident', 'Declared', 'Used in'))
        if data == None:
            return None
        for glob in data.keys():
            if len(glob) == 0:
                continue
            for cu in data[glob]:
                if cu['file'] in dissect.data.keys():
                    if cu['file'] not in res:
                        res.update({ cu['file'] : [] })
                    for entry in dissect.data[cu['file']]:
                        if not hasattr(entry, 'keys'):
                            print(entry)
                            continue
                        if '@ident' in entry.keys():
                            if entry['@start-line'] == cu['line'] and \
                                entry['@ident'] == cu['name']:

                                if '@extern' in entry.keys():
                                    a = ("{:<25} {:>20}:{:<1} {:>25}".format(\
                                            entry['@ident'], cu['file'], \
                                            cu['line'], cu['used']))

                                    self.logger.info(a)
                                item = { 'name' : entry['@ident'],
                                         'line' : cu['line'],
                                         'used' : cu['used']
                                       }
                                res[cu['file']].append(item)
        return res

    """ Get data types from dissect output
        complex are: a.b->c
    """
    def work_complex(self, it, cu, item, res):
        sub_item = it.split(":")
        sub_item = list(filter(None,sub_item))
        si = sub_item[0]
        if not cu[:-5] in self.struct_info.keys():
            self.logger.info("----> No struct info for CU: %s" % cu[:-5])
            return

        if si in self.struct_info[cu[:-5]].keys():
            n = self.struct_info[cu[:-5]][si]

            self.type_lst.update({si : n })
            res.append((si, si, n))
            for it in sub_item[1:]:
                if 'symbol' in n:
                    for d in n['symbol']:
                        if '@ident' in d.keys():
                            if d['@ident'] == it:
                                bt = d['@base-type']
                                bn = self.find_ident(bt)
                                if bn != None:
                                    self.type_lst.update({it : p })
                                    res.append((it, it, d))
                                else:
                                    self.logger.debug("UUPS: -%s-" % it)
                else:
                    self.logger.debug("-->Complex NEED DO: -%s-" % (it))
                    self.add_to_needed(it, item)

    """ Get data types from dissect output
        simple aer: (struct name) variable
    """
    def work_simple(self, it, cu, item, res):
        if it not in self.type_lst.keys():
            # add items we have not found so far to _needs list
            if it in self._needs.keys():
                self.add_to_needed(it, item)
                return
            if cu[:-5] in self.struct_info:
                if it in self.struct_info[cu[:-5]].keys():
                    # we have look our key is in struct_info
                    n = self.struct_info[cu[:-5]][it]
                    self.type_lst.update({it : n })
                    res.append((it, it, n))
                else:
                    bn = self.find_ident(it)
                    if (bn != None):
                        self.type_lst.update({it : bn })
                    else:
                        if it in self.str_def.keys():
                            self.type_lst.update({ it :  self.str_def[it] })
                            res.append((it, it, self.str_def[it]))
                        else:
                            self.add_to_needed(it, item)
                            self.logger.debug("-->B NEED DO: -%s-" % (it))

        else:
            ret = self.type_lst[it]
            res.append((item, it, ret))

    """ Filter types in dissect
        We are not interessted in lines where we use simple data
        types like: void, int, char ...
    """
    def _filter_types(self, cu, func, insn, diss_data):
        res = []
        for e in diss_data[cu[:-5]]:
           # in case list is empty we have inserted a dummy data-set
            if not isinstance(e, str):
                if str(e['line']) == insn['loc']:
                    if 'base_type' in e.keys():
                        if e['base_type'] == '':
                            continue

                        if e['base_type'] == 'union :__u':
                            continue

                        item = ('bt', e['base_type'], \
                                      e['name'], e['file'], \
                                      insn)

                        red_item = hlp.red(item[1]).strip(" ")

                        if red_item in to_filt:
                            continue

                        if item[1].find("usertype") != -1:
                            self.user_type.append(item)
                            continue

                        if red_item == '' or red_item.find('...') != -1:
                            continue

                        if red_item == 'bad type' or red_item == 'volatile':
                            continue
                        if red_item.find(':') != -1:
                            # we have something like a->b.c
                            self.work_complex(red_item, cu, item, res)
                        else:
                            self.work_simple(red_item, cu, item, res)
        return res

    """ Basicaly iterate over all lines in the dissect output
        and call filter to remove 'not liked' lines
    """
    def _collect(self, gcc_data, diss_data):
        res = {}
        for cu in gcc_data:
            res.update({ cu[:-5] : {} })
            if cu[:-5] in diss_data.keys():
                res.update({ cu[:-5] : {} })
                for func in gcc_data[cu]:
                    res[cu[:-5]].update({ func : {}  })
                    for insn in gcc_data[cu][func]:
                        res[cu[:-5]][func].update({ insn['loc'] : None })
                        res_filt = self._filter_types(cu, func, insn, diss_data)
                        if len(res_filt) > 0:
                            res[cu[:-5]][func][insn['loc']] = res_filt
            else:
                self.logger.info("No dissect data for: cu %s" % (cu[:-5]))

        return res

    """ Check dissect output
        This section takes care of checking structures against the patches
    """
    def _struct_hunks_ev(self, check_ref, func, d, line):
        res = []
        start = int(d[2]['@start-line'])
        end = int(d[2]['@end-line'])
        hunks = check_ref[d[2]['@file']]
        for hunk in hunks:
            for pos in hunk['added']:
                self.logger.debug("Start: %i End: %i Pos: %i" % (start, end, pos))
                if pos >= start and pos <= end:
                    it = {'op'    : '+',
                          'line'  : "%d" % line,
                          'index' : hunk['index'],
                          'func'  : func,
                          'file'  : d[2]['@file'],
                          'start' : d[2]['@start-line'],
                          'end'   : d[2]['@end-line'],
                         }
                    self.logger.debug("Func: %s Line: %s" % (func, str(line)))
                    if not any(d['line'] == str(line) for d in res):
                        res.append(it)



            for pos in hunk['removed']:
                if pos >= start and pos <= end:
                    it = {'op':'-',
                          'line'  : "%d" % line,
                          'func'  : func,
                          'index' : hunk['index'],
                          'file'  : d[2]['@file'],
                          'start' : d[2]['@start-line'],
                          'end'   : d[2]['@end-line'],
                         }
                    self.logger.debug("Func: %s Line: %s" % (func, str(line)))
                    if not any(d['line'] == str(line) for d in res):
                        res.append(it)
        return res

    def _struct_patch_ev(self, check_ref, cu, func, line, data):
        res = None
        if data == None:
            return None
        for d in data:
            if d[2] != None:
                if '@end-line' in d[2]:
                    if d[2]['@file'] in check_ref.keys():
                        res = self._struct_hunks_ev(check_ref, func, d, line)
        return res


    def struct_check_patch(self, patch_info, patch_data):
        check_ref = {}
        res = {}

        for pitem in patch_data.keys():
            if isinstance(patch_data[pitem], bool):
                self.logger.info("No data in patch: %s" % pitem)
                continue
            for p in patch_data[pitem].items:
                if not p.target.decode("utf-8").endswith(('.h','.c')):
                    continue
                _src_name = p.target.decode('utf-8').split('/')[1:]
                src_name = './' + '/'.join(_src_name)
                check_ref.update({ src_name : [] })
                #index for offset calc
                _index = p.header[len(p.header)-1].decode("utf-8").split(" ")[1]
                index = _index.split("..")[0]
                offset = hlp.get_offset(patch_info, src_name, index)

                for hunk in p.hunks:
                    added, removed = hlp.get_mod_lines(hunk, 0)
                    check_ref[src_name].append({ 'removed' : removed,
                                                 'added'   : added,
                                                 'index'   : index })
            for cu in self._types.keys():
                for func in self._types[cu].keys():
                    for line in self._types[cu][func]:
                        if line in self._types[cu][func]:
                            data = self._types[cu][func][line]
                            l = int(line)
                            ret = self._struct_patch_ev(check_ref, cu, func, l, data)
                            if ret != None and len(ret) > 0:
                                if cu not in res.keys():
                                    res.update({ cu : [] })
                                res[cu].extend(ret)
#                            if not any(d['line'] == line for d in res):
#                                res.append(it)
                        else:
                            continue

            for src in res.keys():
                self.logger.debug("\nCompile unit: %s" % src)
                for item in res[src]:
                    self.logger.debug("func:%s line:%s file:%s %s %s" % (item['func'],\
                                        item['line'], item['file'], item['start'], item['end']))


        return res




    """ Check globals python GCC plugin script output
        This section checks the global output information against a patch
    """
    def glob_patch_check(self, patch_info, patch_data, data):
        self.logger.info("\n\n*** B) Globals affected by patch:")
        result = []

        for pitem in patch_data.keys():
            if isinstance(patch_data[pitem], bool):
                self.logger.info("No data in patch: %s" % pitem)
                continue
            if isinstance(patch_data[pitem], bool):
                continue

            for p in patch_data[pitem].items:
                #index for offset calc
                _index = p.header[len(p.header)-1].decode("utf-8").split(" ")[1]
                index = _index.split("..")[0]

                source_name =  '/'.join(p.target.decode("utf-8").split('/')[1:])
                if source_name in data.keys():
                    offset = hlp.get_offset(patch_info, source_name,index)
                    for hunk in p:
                        added, removed = hlp.get_mod_lines(hunk, offset)
                        for item in data[source_name]:
                            used_line = int(item['used'].split(':')[1])
                            line = item['line']
                            if used_line in added:
                                self.logger.info("cu:\t %s:%s" % (source_name, line))
                                self.logger.info("A:Name:\t%s used: %s" % \
                                        (item['name'],item['used']))

                                result.append((item, index))
                            if used_line in removed:
                                self.logger.info("cu: \t%s:%s" % (source_name, line))
                                self.logger.info("D:Name:\t%s used %s" % \
                                        (item['name'], item['used']))
                                result.append((item, index))

        return result

    """ Check instruction python GCC plugin script output
        This section checks the exectued instructions information output
        against a patch
    """
    def check_hunk(self, inst_list, hunk, offset):
        res = []
        found = False
        added, removed = hlp.get_mod_lines(hunk, offset)
        for inst in inst_list:
            if inst['loc'] in removed:
                self.logger.info("Patch affects in %s" % inst['loc'])
                res.append(inst)


        return removed, added

    def insn_patch_check(self, patch_info, patch_data):
        tot_added = 0
        tot_removed = 0
        self.logger.info("\n\n*** C) Executed instructions affected by patch")
        result = {}

        for pitem in patch_data.keys():
            if isinstance(patch_data[pitem], bool):
                self.logger.info("No data in patch: %s" % pitem)
                continue
            for p in patch_data[pitem].items:
                if not p.target.decode("utf-8").endswith('.c'):
                    continue
                rt_info_path = self.path + '/gcc-plugin/'
                src_name =  '/'.join(p.target.decode("utf-8").split('/')[1:])
                gcc_rt_info = hlp.load_json(rt_info_path, src_name + ".json")
                if gcc_rt_info == None:
                    continue

                #index for offset calc
                _index = p.header[len(p.header)-1].decode("utf-8").split(" ")[1]
                index = _index.split("..")[0]
                offset = hlp.get_offset(patch_info, src_name, index)
                self.logger.info("CU: %s index: %s OFFSET :%d" % (src_name, index, offset))
                hunk_cnt = 0
                for hunk in p:
                    add_cnt = 0
                    rm_cnt = 0
                    start = hunk.startsrc  + 3 #
                    data = self.fun_len_info[src_name]
                    func_name, info = hlp.find_func_by_loc(data, start)

                    if func_name == None and info == None:
                        continue
                    # check if func has been executed!
                    if func_name in gcc_rt_info:
                        info = gcc_rt_info[func_name]
                        _removed, _added = self.check_hunk(info, hunk, offset)
                        self.logger.debug("INDEX: %s" % index)
                        self.logger.debug("DEBUG: add: %s rm: %s" % (_added, _removed))
                        _r_added = hlp.get_ranges(list(set(_added)))
                        _r_removed = hlp.get_ranges(list(set(_removed)))
                        r_added = _r_added.split(",")
                        r_removed = _r_removed.split(",")
                        self.logger.debug("DEBUG RANGE: add: %s rm: %s" % (r_added, r_removed))
                        # calculate stats
                        for i in r_removed:
                            if "=" in i:
                                start = int(i.split("=")[1])
                                end = int(i.split("=")[0])
                                rm_cnt += start - end + 1
                                tot_removed += rm_cnt
                            elif i != '':
                                rm_cnt = 1
                                tot_removed += 1
                        for i in r_added:
                            if "=" in i:
                                start = int(i.split("=")[1])
                                end = int(i.split("=")[0])
                                add_cnt += start - end + 1
                                tot_added += add_cnt
                            elif r_added != '':
                                add_cnt = 1
                                tot_added += 1

                        if src_name not in result.keys():
                            result.update({ src_name : [] })

                        result[src_name].append(
                                        { 'file'     : p.target.decode("utf-8"),
                                          'func'     : func_name,
                                          'index'    : index,
                                          'removed'  : rm_cnt,
                                          'added'    : add_cnt,
                                          'r_added'  : r_added,
                                          'r_removed': r_removed,
                                          'hunk_nr'  : hunk_cnt,
                                          'offset'   : offset
                                        })
                        hunk_cnt += 1


        for src in result.keys():
            self.logger.info("\nCompile unit: %s" % src)
            for item in result[src]:
                self.logger.info("index: %s offset: %d" % (item['index'], item['offset']))
                self.logger.info("REMOVED: func: %s line: %s:%s" % (item['func'],\
                    item['r_removed'], item['removed']))
                self.logger.info("ADDED:   func: %s line: %s:%s" % (item['func'],\
                    item['r_added'], item['added']))


        return  tot_added, tot_removed, result

