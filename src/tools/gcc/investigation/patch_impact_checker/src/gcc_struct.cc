/* structsizes.cc plugin: public domain example code written by
 * Richard W.M. Jones
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <gcc-plugin.h>
#include <tree.h>
#include <print-tree.h>


#include <coretypes.h>
#include <diagnostic.h>
#include <tree-pass.h>
#include <cgraph.h>
#include <gimple-expr.h>
#include <tree-ssa-alias.h>
#include <internal-fn.h>
#include <gimple.h>
#include <gimple-iterator.h>


// #include <json-c/json.h>

int plugin_is_GPL_compatible;

static FILE *log_fp;

static tree
get_field_type(tree field){
    return strip_array_types(TREE_TYPE(field));
}

static void
dump_enum_type (tree enum_type){
    const char *name;
    tree name_tree = TYPE_NAME (enum_type);
    if (!name_tree) {
        name = "unknown struct name";
        return;
    }
    else {
        if (TREE_CODE (name_tree) == IDENTIFIER_NODE)
            name = IDENTIFIER_POINTER (name_tree);
        else if (TREE_CODE (name_tree) == TYPE_DECL && DECL_NAME (name_tree))
            name = IDENTIFIER_POINTER (DECL_NAME (name_tree));
        else
            name = "unknown enum name"; // should never happen? 
        
    }
 
    fprintf (log_fp, "Found enum %s:\n", name);

    /* Process all enumerators.  These are encoded as a linked list of
       TREE_LIST nodes starting from TYPE_VALUES and following
       TREE_CHAIN links.  */
    for (tree v = TYPE_VALUES (enum_type);
        v != NULL;
        v = TREE_CHAIN (v)){
        /* Get this enumerator's value (TREE_VALUE).  Give up if it's not
           a small integer.  */
        char buffer[128] = "\"<big integer>\"";
        if (tree_fits_shwi_p (TREE_VALUE (v))){
            long l = tree_to_shwi (TREE_VALUE (v));
            snprintf (buffer, 128, "%li", l);
        }
/*        fprintf(log_fp, "%s:%s %s:%d\n", name,
                    IDENTIFIER_POINTER (TREE_PURPOSE (v)),
                    DECL_SOURCE_FILE(TREE_PURPOSE(v)),
                    DECL_SOURCE_LINE(TREE_PURPOSE(v)));
*/
        if (EXPR_HAS_LOCATION(v))
            fprintf (log_fp, "has loc\n");
        fprintf (log_fp, "  %s = %s\n",
            IDENTIFIER_POINTER (TREE_PURPOSE (v)),
            buffer);
    }
}

static void
plugin_finish_type (void *event_data, void *user_data){
    (void) user_data;
    tree type = (tree) event_data;
    const char *name;
    tree field;
    /* We only care about structs, not any other type definition. */
    if (TREE_CODE (type) == ENUMERAL_TYPE) {
        return;
//        dump_enum_type (type, DECL_NAME (type));
        dump_enum_type (type);
    }
    if (TREE_CODE (type) == RECORD_TYPE) {
        /* This is useful for working out how to navigate the tree below. */
        //debug_tree (type);

        /* Struct name?  */
        tree name_tree = TYPE_NAME (type);

        /* Ignore unnamed structs.  */
        if (!name_tree) {
//            fprintf (log_fp, "ignoring unnamed struct\n");
            name = "unknown struct name";
            return;
        }
        else {
            if (TREE_CODE (name_tree) == IDENTIFIER_NODE)
                name = IDENTIFIER_POINTER (name_tree);
            else if (TREE_CODE (name_tree) == TYPE_DECL && DECL_NAME (name_tree))
                name = IDENTIFIER_POINTER (DECL_NAME (name_tree));
            else
                name = "unknown struct name"; // should never happen? 

            /* If the type is not complete, we can't do anything. */
            if (!COMPLETE_TYPE_P (type)) {
                return;
            }
        }
        int first_line = -1;
        int last_line = 0;
        tree _field;
        for (field = TYPE_FIELDS(type); field; field = TREE_CHAIN(field)) {
            tree fieldtype = get_field_type(field);
            enum tree_code code = TREE_CODE(field);
            tree name_tree = TYPE_NAME (type);
            /* Ignore unnamed structs. */
            if (!name_tree)
                return;
            else{
                if (TREE_CODE (name_tree) == IDENTIFIER_NODE){
                    name = IDENTIFIER_POINTER (name_tree);
                    if (DECL_NAME(field) != NULL) {
                        if (first_line == -1){
                            first_line = DECL_SOURCE_LINE(field);
                            _field = field;
                        }
                        last_line = DECL_SOURCE_LINE(field);
                    }
                }
                else if (TREE_CODE (name_tree) == TYPE_DECL && DECL_NAME (name_tree)){
                    name = IDENTIFIER_POINTER (DECL_NAME (name_tree));
                    fprintf(log_fp, "4 else if\n");
                    if (first_line == -1){
                        first_line = DECL_SOURCE_LINE(field);
                        _field = field;
                    }
                    last_line = DECL_SOURCE_LINE(field);
                }
                else{
                    fprintf(log_fp, "5 else\n");
                    name = "unknown struct name"; // should never happen?
        //            continue;
                }
            }
        }
        if (first_line != -1)
            fprintf(log_fp,"%s %s:%d-%d\n",name, DECL_SOURCE_FILE(_field),\
                    first_line, last_line);
 
    }
  fflush (log_fp);
}

int
plugin_init (struct plugin_name_args *plugin_info,
             struct plugin_gcc_version *version)
{
  const char *logfile = NULL;
  size_t i;

  /* Open the log file. */
  for (i = 0; i < plugin_info->argc; ++i) {
    if (strcmp (plugin_info->argv[i].key, "log") == 0) {
      logfile = plugin_info->argv[i].value;
    }
  }

  if (!logfile) {
    fprintf (stderr, "structsizes plugin: missing parameter: -fplugin-arg-structsizes-log=<logfile>\n");
    exit (EXIT_FAILURE);
  }

  log_fp = fopen (logfile, "a");
  if (log_fp == NULL) {
    perror (logfile);
    exit (EXIT_FAILURE);
  }
/*
  fprintf (log_fp, "Loaded structsizes plugin (GCC %s.%s.%s)\n",
           version->basever, version->devphase, version->revision);
*/
  register_callback (plugin_info->base_name, PLUGIN_FINISH_TYPE,
                     plugin_finish_type, NULL);

  return 0;
}

