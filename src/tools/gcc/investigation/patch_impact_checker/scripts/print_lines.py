# Show the GIMPLE form of each function, using GraphViz
import sys
import gcc
import json
import os
import errno




import gccutils
from gccutils import get_src_for_loc


def wr_dbg(content):
    f = open('/tmp/dbg_gcc_plugin.txt', 'a')
    f.write('%s\n' % content)  # python will convert \n to os.linesep
    f.close()


DEBUG=0
f = open('./out_path.txt')
base_path = f.read() + '/gcc-plugin/'
f.close()

#if os.path.isfile('/tmp/pch/global_data.json'):
#    with open('/tmp/pch/global_data.json') as json_data:
#        data = json.load(json_data)
#else:
#    data = {}

def is_const(type_):
    if DEBUG:
        type_.debug()

    if hasattr(type_, 'const'):
        if type_.const:
            return True

    # Don't bother warning about an array of const e.g.
    # const char []
    if isinstance(type_, gcc.ArrayType):
        item_type = type_.dereference
        if is_const(item_type):
            return True


class StateFinder:
    def __init__(self):
        # Locate all declarations of variables holding "global" state:
        # self.global_decls = set()
        self.global_decls = []

        for var in gcc.get_variables():
            type_ = var.decl.type

            if DEBUG:
                wr_dbg('var decl: %r' % var.decl)
                wr_dbg('var loc : %s' % var.decl.location)

            # Don't bother warning about const data:
            if is_const(type_):
                continue

            self.global_decls.append(var.decl)

        #self.state_users = set()
        self.state_users = []

    def find_state_users(self, node, loc, fun):
        if isinstance(node, gcc.VarDecl):
            if node in self.global_decls:
                decl_line = -1
                decl_file = ''
                if node.location != None:
                    decl_file = node.location.file
                    decl_line  = node.location.line
                # store the state users for later replay, so that
                # we can eliminate duplicates
                #   e.g. two references to "q" in "q += p"
                # and replay in source-location order:
                self.state_users.append( (loc, node, fun, decl_file, decl_line) )


    def flush(self):

        # Emit warnings, sorted by source location:
#        for loc, node, fun, decl_file, decl_line in sorted(self.state_users,
#                                key=lambda pair:pair[0]):

        for loc, node, fun, decl_file, decl_line in self.state_users:

            cu_path = '/'.join(loc.file.split('/')[:-1]) + '/'
            cu_name = '/'.join(loc.file.split('/')[-1:])
            # Read data
            if not os.path.isdir(base_path + cu_path):
                os.makedirs(base_path + cu_path)

            if os.path.isfile(base_path + cu_path + cu_name + '.glob.json'):
                with open(base_path + cu_path + cu_name + '.glob.json') as json_data:
                    data = json.load(json_data)
            else:
                data = {}

            if fun not in data:
                data.update({ fun : [] })

            data[fun].append( { 'node'   : str(node),
                                'loc'    : str(loc),
                                'decl_file' : str(decl_file),
                                'decl_line' : str(decl_line),
                              })

            with open(base_path + cu_path + cu_name + '.glob.json', 'w+') as outfile:
                json.dump(data, outfile)


def on_pass_execution(p, fn):
    if p.name == '*free_lang_data':
        sf = StateFinder()
        # Locate uses of such variables:

        for node in gcc.get_callgraph_nodes():
            fun = node.decl.function
            if fun:
                cfg = fun.cfg
                if cfg:
                    for bb in cfg.basic_blocks:
                        stmts = bb.gimple
                        if stmts:
                            for stmt in stmts:
                                stmt.walk_tree(sf.find_state_users,
                                               stmt.loc, fun.decl.name)

        # Flush the data that was found:

        sf.flush()


def mkdir_p(path):
    try:
        os.makedirs(path)
    except OSError as exc:  # Python >2.5
        if exc.errno == errno.EEXIST and os.path.isdir(path):
            pass
        else:
            raise


# Get lines compiled !
class ShowGimple(gcc.GimplePass):
    def execute(self, fun):
        # (the CFG should be set up by this point, and the GIMPLE is not yet
        # in SSA form)

        curloc = None
        name = fun.decl.name
#        import pdb; pdb.set_trace()
        cu_name = fun.decl.location.file
        cu_path = '/'.join(cu_name.split('/')[:-1])
        # Read data
        if not os.path.isdir(base_path + cu_path):
#            os.makedirs(base_path + cu_path, exist_ok=True)
            mkdir_p(base_path + cu_path)
        if os.path.isfile(base_path + cu_name + '.json'):
            with open(base_path + cu_name + '.json') as json_data:
                data = json.load(json_data)
        else:
            data = {}

        data.update( { name : [] } )
        if fun and fun.cfg:
            for bb in fun.cfg.basic_blocks:
                if isinstance(bb.gimple, list) and bb.gimple != []:
                    for stmtidx, stmt in enumerate(bb.gimple):
                        if curloc != stmt.loc:
                            curloc = stmt.loc
                            if curloc is not None:
                                code = get_src_for_loc(stmt.loc)
                                code = code.rstrip()
                                line = str(stmt.loc.line)
                                sfile = stmt.loc.file
#                                wr_dbg("%s %s " % (sfile, line))

                                data[name].append( {
                                                     'loc'  : line,
                                                     'file' : sfile,
#                                                     'stmt' : code
                                                   })

        with open(base_path + cu_name + '.json', 'w+') as outfile:
            json.dump(data, outfile)



# Callback for executed lines
ps = ShowGimple(name='show-gimple')
ps.register_after('cfg')


# Callback for globals
gcc.register_callback(gcc.PLUGIN_PASS_EXECUTION,
                      on_pass_execution)

