#define _GNU_SOURCE
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    uid_t effective = geteuid();
    if (setreuid(effective, effective) != 0) {
        perror("setreuid");
        return 1;
    }

    printf("pandora_backup uid=%ld euid=%ld\\n", (long)getuid(), (long)geteuid());
    fflush(stdout);

    int status = system("tar -czf /root/.backup/pandora-backup.tar.gz /var/www/pandora/pandora_console");
    if (status == -1) {
        perror("system");
        return 1;
    }
    if (WIFEXITED(status)) {
        return WEXITSTATUS(status);
    }
    return 1;
}
