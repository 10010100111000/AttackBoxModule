#define _POSIX_C_SOURCE 200809L
#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

/*
 * Reconstructed from the public Ghidra decompilation of the HTB Pandora
 * host_check binary. The original embeds the API credentials; this lab
 * passes its per-instance credentials as argv to avoid a static password.
 */
static int safe_query_value(const char *value) {
    if (value == NULL || value[0] == '\0') return 0;
    for (const unsigned char *p = (const unsigned char *)value; *p; ++p) {
        if (!(isalnum(*p) || *p == '_' || *p == '-' || *p == '.')) return 0;
    }
    return 1;
}

int main(int argc, char **argv) {
    if (argc != 5) {
        if (argc > 4) {
            puts("Two arguments expected.");
        } else {
            puts("Ussage: ./host_check -u username -p password.");
        }
        return 0;
    }

    const char *username = argv[2];
    const char *password = argv[4];
    if (strcmp(argv[1], "-u") != 0 || strcmp(argv[3], "-p") != 0 ||
        !safe_query_value(username) || !safe_query_value(password)) {
        puts("Ussage: ./host_check -u username -p password.");
        return 0;
    }

    char command[2048];
    int length = snprintf(
        command,
        sizeof(command),
        "/usr/bin/curl 'http://127.0.0.1/pandora_console/include/api.php?op=get&op2=all_agents&return_type=csv&other_mode=url_encode_separator_%%7C&user=%s&pass=%s' > ~/.host_check 2>/dev/null",
        username,
        password
    );
    if (length < 0 || (size_t)length >= sizeof(command)) return 1;

    puts("PandoraFMS host check utility");
    puts("Now attempting to check PandoraFMS registered hosts.");
    puts("Files will be saved to ~/.host_check");
    fflush(stdout);

    if (system(command) != 0) {
        printf("Host check unsuccessful!\nPlease check your credentials.\nTerminating program!");
        return 1;
    }

    sleep(0x1B186EU);
    puts("Host check successful!\nTerminating program!");
    return 0;
}
