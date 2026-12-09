#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <limits.h>
#define CONF_DIR "/home/mark/confs/"
static int starts_with(const char *value, const char *prefix) {
    return strncmp(value, prefix, strlen(prefix)) == 0;
}
/* Behavior-level reconstruction; the original target-specific binary/source is unavailable. */
static int is_unsafe_line(const char *line) {
    char directive[32] = {0};
    char first_arg[256] = {0};
    char second_arg[1024] = {0};
    const char *path = NULL;
    int fields = sscanf(line, "%31s %255s %1023s", directive, first_arg, second_arg);

    if (fields < 2) return 0;
    if (strcmp(directive, "Include") == 0 ||
        strcmp(directive, "IncludeOptional") == 0) {
        path = first_arg;
    } else if (strcmp(directive, "LoadModule") == 0) {
        if (fields < 3) return 0;
        path = second_arg;
    }

    if (path != NULL && path[0] == '/' && !starts_with(path, CONF_DIR)) {
        fprintf(stderr, "[!] Blocked: %s is outside of %s\n", path, CONF_DIR);
        return 1;
    }
    return 0;
}
int main(int argc, char **argv) {
    char resolved_path[PATH_MAX];
    char line_buf[1024];
    FILE *config_file;
    char *resolved;
    if (argc != 3 || strcmp(argv[1], "-f") != 0) {
        fprintf(stderr, "Usage: %s -f /home/mark/confs/file.conf\n", argv[0]);
        return 1;
    }
    resolved = realpath(argv[2], resolved_path);
    if (resolved == NULL) { perror("realpath"); return 1; }
    if (!starts_with(resolved_path, CONF_DIR)) {
        fprintf(stderr, "Access denied: config must be inside %s\n", CONF_DIR);
        return 1;
    }
    config_file = fopen(resolved_path, "r");
    if (config_file == NULL) { perror("fopen"); return 1; }
    while (fgets(line_buf, sizeof(line_buf), config_file) != NULL) {
        if (is_unsafe_line(line_buf)) {
            fprintf(stderr, "Blocked: Config includes unsafe directive.\n");
            fclose(config_file);
            return 1;
        }
    }
    fclose(config_file);
    execl("/usr/sbin/apache2ctl", "apache2ctl", "-f", resolved_path, (char *) NULL);
    perror("execl failed");
    return 1;
}
