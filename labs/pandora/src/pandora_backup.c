#define _GNU_SOURCE
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/types.h>
#include <unistd.h>
#include <sys/wait.h>

int main(void) {
    uid_t effective = geteuid();
    if (setreuid(effective, effective) != 0) {
        fprintf(stderr, "setreuid failed: %s\n", strerror(errno));
    }
    printf("Pandora backup utility running as uid=%ld euid=%ld\n",
           (long)getuid(), (long)geteuid());
    fflush(stdout);
    int result = system("tar -czf /root/.backup/pandora-backup.tar.gz -C /var/www/pandora pandora_console");
    if (result == -1) {
        perror("system");
        return 1;
    }
    if (WIFEXITED(result)) return WEXITSTATUS(result);
    return 1;
}
