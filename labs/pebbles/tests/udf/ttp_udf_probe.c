/*
 * Disposable CI-only MySQL UDF used to prove the genuine UDF loading path.
 * Compiled against the target's MySQL 5.7 headers and delivered by the
 * independent attacker over HTTP. It is never copied into the target by Docker.
 */
#include <mysql.h>
#include <stdlib.h>
#include <string.h>

my_bool ttp_exec_init(UDF_INIT *initid, UDF_ARGS *args, char *message) {
    if (args->arg_count != 1 || args->arg_type[0] != STRING_RESULT) {
        strcpy(message, "ttp_exec requires one string argument");
        return 1;
    }
    initid->maybe_null = 0;
    return 0;
}

long long ttp_exec(UDF_INIT *initid, UDF_ARGS *args, char *is_null, char *error) {
    (void)initid;
    (void)is_null;
    if (args->args[0] == NULL) {
        *error = 1;
        return -1;
    }
    return (long long)system(args->args[0]);
}
