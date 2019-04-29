#include <iostream>

// This is the first gcc header to be included
#include "gcc-plugin.h"
#include "plugin-version.h"

#include "tree-pass.h"
#include "context.h"
#include "function.h"
#include "tree.h"
#include "tree-ssa-alias.h"
#include "internal-fn.h"
#include "is-a.h"
#include "predict.h"
#include "basic-block.h"
#include "gimple-expr.h"
#include "gimple.h"
#include "gimple-pretty-print.h"
#include "gimple-iterator.h"
#include "gimple-walk.h"
#include "cgraph.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <print-tree.h>

#include <json-c/json.h>


#define VAR_FUNCTION_OR_PARM_DECL_CHECK(NODE) \
      TREE_CHECK3(NODE,VAR_DECL,FUNCTION_DECL,PARM_DECL)

#define DECL_THIS_STATIC(NODE) \                     
  DECL_LANG_FLAG_6 (VAR_FUNCTION_OR_PARM_DECL_CHECK (NODE)) 

#define NODE_DECL(node) (node)->decl

// We must assert that this plugin is GPL compatible
int plugin_is_GPL_compatible;

static struct plugin_info pic_gcc_plugin_info = { "1.0", "PIC plugin" };

    struct gcc_variable {
              struct varpool_node * inner;
    };

    typedef struct gcc_variable gcc_variable;


namespace
{
    const pass_data get_stmt_pass_data = 
    {
        GIMPLE_PASS,
        "get_smtm_pass",        /* name */
        OPTGROUP_NONE,          /* optinfo_flags */
        TV_NONE,                /* tv_id */
        PROP_gimple_any,        /* properties_required */
        0,                      /* properties_provided */
        0,                      /* properties_destroyed */
        0,                      /* todo_flags_start */
        0                       /* todo_flags_finish */
    };
    const pass_data get_glob_pass_data = 
    {
        GIMPLE_PASS,
        "get_smtm_pass",        /* name */
        OPTGROUP_NONE,          /* optinfo_flags */
        TV_NONE,                /* tv_id */
        PROP_gimple_any,        /* properties_required */
        0,                      /* properties_provided */
        0,                      /* properties_destroyed */
        0,                      /* todo_flags_start */
        0                       /* todo_flags_finish */
    };

    /*
     * Get global variables for compile unit
     */

    struct get_glob_pass : gimple_opt_pass
    {
        get_glob_pass(gcc::context *ctx)
            : gimple_opt_pass(get_glob_pass_data, ctx)
        {
        }

        virtual unsigned int execute(function *fun) override
        {
            // fun is the current function being called
            gimple_seq gimple_body = fun->gimple_body;
            fprintf(stderr, "XX: %s\n", get_name(fun->decl));
            check2_globals();
            // Nothing special todo
            return 0;
        }

        virtual get_glob_pass* clone() override
        {
            // We do not clone ourselves
            return this;
        }

        private:

       
        static tree callback_glob(gimple_stmt_iterator *gsi, bool *handled_all_ops, \
                                    struct walk_stmt_info *wi)
        {
            gimple *g = gsi_stmt(*gsi);
            const_tree str, op;
            location_t l = gimple_location(g);
            const char * fun;
            int line;
            
            return NULL;
        }

        static tree callback_op(tree *t, int *, void *data)
        {
            enum tree_code code = TREE_CODE(*t);
             basic_block bb;


            FOR_EACH_BB_FN(bb, cfun) {
                gimple_stmt_iterator gsi;

                for (gsi = gsi_start_bb(bb); !gsi_end_p(gsi); gsi_next(&gsi)) {
                    gimple *stmt;
                    const_tree lhs;
                    const_tree lhs_type;
                    const_tree rhs1;
                    const_tree rhs_type;
                    const_tree ptr_lhs_type;
                    const_tree ptr_rhs_type;
                    const_tree op0;
                    const_tree op0_type;
                    enum tree_code rhs_code;

                    stmt = gsi_stmt(gsi);

                    debug_gimple_stmt(stmt);
                }
            }


            return NULL;
        }
        static void check2_globals()
        {
            struct varpool_node *node;
            tree init;

                fprintf(stderr, "blub\n");
            FOR_EACH_VARIABLE(node) {
        //        tree var = NODE_DECL(node);
        //        init = DECL_INITIAL(var);
                fprintf(stderr, "blub\n");
            }
        }
    };
    
/* 
 * Get executed statements fun, file, and line informaton
 */
    struct get_stmt_pass : gimple_opt_pass
    {
        get_stmt_pass(gcc::context *ctx)
            : gimple_opt_pass(get_stmt_pass_data, ctx)
        {
        }

        virtual unsigned int execute(function *fun) override
        {
            // fun is the current function being called
            gimple_seq gimple_body = fun->gimple_body;
            fprintf(stderr, "FUNC: %s\n", get_name(fun->decl));

            struct walk_stmt_info walk_stmt_info;
            memset(&walk_stmt_info, 0, sizeof(walk_stmt_info));
            walk_gimple_seq(gimple_body, callback_stmt, callback_op, &walk_stmt_info);
            // Nothing special todo
            return 0;
        }

        virtual get_stmt_pass* clone() override
        {
            // We do not clone ourselves
            return this;
        }

        private:
        gcc_variable gcc_private_make_variable (struct varpool_node *inner)
        {
            struct gcc_variable result;
            result.inner = inner;
            return result;
        }

        static tree get_field_type(tree field){
            return strip_array_types(TREE_TYPE(field));
        }
        
        static tree callback_stmt(gimple_stmt_iterator *gsi, bool *handled_all_ops, \
                                    struct walk_stmt_info *wi)
        {
            gimple *g = gsi_stmt(*gsi);
            const_tree str, op;
            location_t l = gimple_location(g);
            const char * fun;
            int line;
           
            enum gimple_code code = gimple_code(g);
            fprintf(stderr, "Code %s:%d\n",
                    LOCATION_FILE(l),
                    LOCATION_LINE(l));

            return NULL;
        }

        static tree callback_op(tree *t, int *, void *data)
        {
            enum tree_code code = TREE_CODE(*t);
                if (DECL_THIS_STATIC (*t)){
                    fprintf (stderr, "XXXXXXXXXXXXXXXXXXXX\n");
                    return NULL;
                }
            return NULL;
        }
    };
}

/* This part is not functional   */
static void get_glob_usage(void *event_data, void *data)
{
    tree decl = (tree)event_data;
    tree type;

    if (DECL_THIS_STATIC (decl)){
        fprintf (stderr, "Global Var\n");
        return;
    }
    return;

}


static void check_globals (void *event_data, void *user_data){
    struct varpool_node *node;
    tree init;
    tree field;
    tree type = (tree) event_data;
    const char * name;
    const char * fname;
    int line;

    FOR_EACH_VARIABLE(node) {
        tree var = NODE_DECL(node);
        init = DECL_INITIAL(var);
        name = IDENTIFIER_POINTER (DECL_NAME (var));
        fprintf (stderr, "--> Name: %s \n", name);
        line =  DECL_SOURCE_LINE(var);
        fname = DECL_SOURCE_FILE(var);
    }
}


int plugin_init (struct plugin_name_args *plugin_info,
		struct plugin_gcc_version *version)
{
	// We check the current gcc loading this plugin against the gcc we used to
	// created this plugin
	if (!plugin_default_version_check (version, &gcc_version))
    {
        std::cerr << "This GCC plugin is for version " \
                << GCCPLUGIN_VERSION_MAJOR << "." \
                << GCCPLUGIN_VERSION_MINOR << "\n";

		return 1;
    }

    // Register the phase right after omplower
    struct register_pass_info pass_info;
    struct register_pass_info pass_glob_info;

    // Note that after the cfg is built, fun->gimple_body is not accessible
    // anymore so we run this pass just before the cfg one
    pass_info.pass = new get_stmt_pass(g);
    pass_info.reference_pass_name = "cfg";
    pass_info.ref_pass_instance_number = 1;
    pass_info.pos_op = PASS_POS_INSERT_BEFORE;


    pass_glob_info.pass = new get_glob_pass(g);
    pass_glob_info.reference_pass_name = " PLUGIN_FINISH_UNIT";
    pass_glob_info.ref_pass_instance_number = 1;
    pass_glob_info.pos_op = PASS_POS_INSERT_AFTER;



    register_callback (plugin_info->base_name, PLUGIN_ALL_IPA_PASSES_START, check_globals, &pass_glob_info.pass);
    register_callback (plugin_info->base_name, PLUGIN_FINISH_DECL, get_glob_usage, NULL);
    register_callback (plugin_info->base_name, PLUGIN_PASS_MANAGER_SETUP, NULL, &pass_info);
//    register_callback (plugin_info->base_name, PLUGIN_ALL_IPA_PASSES_START, NULL, &pass_glob_info);

//    register_callback (plugin_info->base_name, PLUGIN_ALL_IPA_PASSES_START,
//                                     NULL, &glob_pass_info);
    return 0;
}
