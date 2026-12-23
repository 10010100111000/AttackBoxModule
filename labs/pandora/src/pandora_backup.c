#define _GNU_SOURCE
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/types.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    puts("PandoraFMS Backup Utility");
    puts("Now attempting to backup PandoraFMS client");
    fflush(stdout);

    if (setreuid(geteuid(), geteuid()) != 0) {
        perror("setreuid");
        puts("Backup failed!");
        return 1;
    }

    int status = system("tar -cvf /root/.backup/pandora-backup.tar.gz /var/www/pandora/pandora_console/*");
    if (status == -1) {
        perror("system");
        puts("Backup failed!");
        return 1;
    }
    if (WIFEXITED(status) && WEXITSTATUS(status) == 0) {
        puts("Backup successful!");
        puts("Terminating program!");
        return 0;
    }
    puts("Backup failed!");
    return 1;
}
