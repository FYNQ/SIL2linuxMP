import os
import xmltodict


class cXML():
    def __init__(self, path):
        self.data_items = {}
        self.data_decl = {}
        self.data = self._collect(path)

    def _prep_xml(self, base, file_name):
        f = open(base + '/' + file_name)
        raw = f.read()
        f.close()
        c = xmltodict.parse(raw)
        if c['parse'] == None:
            return None
        else:
            data = c['parse']['symbol']

        return data

    def find_by_base_type(self, ident):
        res = []
        for key in self.data:
            for n in self.data[key]:
                if not isinstance(n,str):
                    for i in n.items():
                        if i[0] == '@base_type':
                            if ident == i[1]:
                                res.append(n)

        return res


    def find_by_field_wf(self, fname, field, ident):
        if fname in self.data.keys():
            for n in self.data[fname]:
                if not isinstance(n,str):
                    for i in n.items():
                        if i[0] == field:
                            if ident == i[1]:
                                return n


        return None



    def find_by_ident_wf(self, fname, ident):
        if fname in self.data.keys():
            for n in self.data[fname]:
                if not isinstance(n,str):
                    for i in n.items():
                        if i[0] == '@ident':
                            if ident == i[1]:
                                return n

        return None



    def find_by_id_wf(self, fname, ident):
        res = []
        if fname in self.data.keys():
            for n in self.data[fname]:
                if not isinstance(n,str):
                    for i in n.items():
                        if i[0] == '@id':
                            if ident == i[1]:
                                return (n)

        return None



    def find_by_id(self, ident):
        tmp = []
        res = {}
        found = False
        for key in self.data:
            for n in self.data[key]:
                if not isinstance(n,str):
                    for i in n.items():
                        if i[0] == '@id':
                            if ident == i[1]:
                                tmp.append(n)


        for i in tmp:
            if i['@file'] not in res.keys():
                res.update({ i['@file'] : i })
        return res




    def find_by_ident(self, ident):
        tmp = []
        res = {}
        found = False
        for key in self.data:
            for n in self.data[key]:
                if not isinstance(n,str):
                    for i in n.items():
                        if i[0] == '@ident':
                            if ident == i[1]:
                                tmp.append(n)


        for i in tmp:
            if i['@file'] not in res.keys():
                res.update({ i['@file'] : i })
        return res


    def _get_data_items(self, key, data):
        for n in data:
            if not hasattr(n, 'keys'):
                continue
            if '@ident' in n.keys():    
                if not isinstance(n,str):
                    if '@end-line' in n.keys():
                        if key in self.data_items.keys():
                            if '@ident' not in self.data_items[key].keys():
                                self.data_items[key].update({ n['@ident'] : n })
                        else:
                            self.data_items.update( { key : {} })
                            self.data_items[key].update({ n['@ident'] : n })
                    else:
                        if key in self.data_decl.keys():
                            if '@ident' not in self.data_decl[key].keys():
                                self.data_decl[key].update({ n['@ident'] : n })
                        else:
                            self.data_decl.update( { key : {} })
                            self.data_decl[key].update({ n['@ident'] : n })
 
    def _collect(self, path):
        res = {}
        l = len(path.split('/'))-1
        for dirName, subdirList, fileList in os.walk(path):
            for fname in fileList:
                if fname.endswith('.c'):
                    key =  '/'.join(dirName.split('/')[l:]) + '/' + fname
                    data  = self._prep_xml(dirName, fname)
                    if data != None:
                        res.update({ key : data })
                        self._get_data_items(key, data)
        return res

