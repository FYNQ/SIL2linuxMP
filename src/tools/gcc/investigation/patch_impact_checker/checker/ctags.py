
       
        
class TagFile(object):
    def __init__(self):
        self.tags = []
        self.files = {}

    def parse(self, fname):
        with open(fname) as f:
            content = f.readlines()

        content = [x.split('\t') for x in content]
        for data in content:
            tag = Tag(data)
            self.tags.append(tag)

    def find_by_name(self, name):
        res = []
        for tag in self.tags:
            if tag.name == name:
                res.append(tag)
        return res

    def find_used_ref(self, name):
        res = []
        for tag in self.tags:
            if hasattr(tag, 'typeref'):
                if tag.typeref == name:
                    return tag

class Tag(object):
    def __init__(self, data):
        
        self.name = data[0]
        self.file = data[1]
        self.restr = data[2]
        for i in data[2:]:
            i = i.strip('\n')
            if 'kind:' in i:
                self.kind = i.split(':')[1]
            if 'line:' in i:
                self.line = i.split(':')[1]
            if 'language:' in i:
                self.lang = i.split(':')[1]
            if 'typeref:' in i:
                self.typeref = i.split(':')[2]

        

