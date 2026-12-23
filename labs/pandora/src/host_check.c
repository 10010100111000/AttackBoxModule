#define _POSIX_C_SOURCE 200809L
#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

static int safe_query_value(const char *value) {
    if (value == NULL || value[0] == '\0') return 0;
    for (const unsigned char *p = (const unsigned char *)value; *p; ++p) {
        if (!(isalnum(*p) || *p == '_' || *p == '-' || *p == '.')) return 0;
    }
    return 1;
}

static int read_interval(const char *name) {
    const char *value = getenv(name);
    if (value == NULL || value[0] == '\0') return 0;
    char *end = NULL;
    long parsed = strtol(value, &end, 10);
    if (end == value || *end != '\0' || parsed < 0 || parsed > 86400) return 0;
    return (int)parsed;
}

static int run_host_check(const char *username, const char *password) {
    char command[2048];
    int length = snprintf(
        command,
        sizeof(command),
        "/usr/bin/curl 'http://127.0.0.1/pandora_console/include/api.php?op=get&op2=all_agents&return_type=csv&other_mode=url_encode_separator_%%7C&user=%s&pass=%s' > ~/.host_check 2>/dev/null",
        username,
        password
    );
    if (length < 0 || (size_t)length >= sizeof(command)) {
        fprintf(stderr, "Host check unsuccessful!\nPlease check your credentials.\nTerminating program!\n");
        return 1;
    }

    puts("PandoraFMS host check utility");
    puts("Now attempting to check PandoraFMS registered hosts.");
    puts("Files will be saved to ~/.host_check");
    fflush(stdout);

    int status = system(command);
    if (status != -1 && WIFEXITED(status) && WEXITSTATUS(status) == 0) {
        puts("Host check successful!");
        puts("Terminating program!");
        return 0;
    }

    puts("Host check unsuccessful!");
    puts("Please check your credentials.");
    puts("Terminating program!");
    return 1;
}

int main(int argc, char **argv) {
    if (argc != 5 || strcmp(argv[1], "-u") != 0 || strcmp(argv[3], "-p") != 0) {
        puts("Ussage: ./host_check -u username -p password.");
        puts("Two arguments expected.");
        return 2;
    }

    const char *username = argv[2];
    const char *password = argv[4];
    if (!safe_query_value(username) || !safe_query_value(password)) {
        fprintf(stderr, "Host check unsuccessful!\nPlease check your credentials.\nTerminating program!\n");
        return 2;
    }

    int initial_delay = read_interval("HOST_CHECK_INITIAL_DELAY");
    int interval = read_interval("HOST_CHECK_INTERVAL");
    if (initial_delay > 0) sleep((unsigned int)initial_delay);

    do {
        int result = run_host_check(username, password);
        if (interval == 0) return result;
        sleep((unsigned int)interval);
    } while (1);
}
