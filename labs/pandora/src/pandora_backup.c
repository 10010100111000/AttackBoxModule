#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <sys/types.h>
#include <unistd.h>

int main(void) {
    uid_t real_uid = getuid();
    uid_t effective_uid = geteuid();

    /* Matches the public Ghidra decompilation: setreuid(euid, ruid). */
    setreuid(effective_uid, real_uid);

    puts("PandoraFMS Backup Utility");
    puts("Now attempting to backup PandoraFMS client");
    fflush(stdout);

    if (system("tar -cvf /root/.backup/pandora-backup.tar.gz /var/www/pandora/pandora_console/*") != 0) {
        puts("Backup failed!\nCheck your permissions!");
        return 1;
    }

    puts("Backup successful!");
    puts("Terminating program!");
    return 0;
}
