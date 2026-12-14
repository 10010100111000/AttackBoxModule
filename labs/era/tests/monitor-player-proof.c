/*
 * CI-only proof ELF for the disposable Era target.
 * It runs only after the player replaces the group-writable monitor and the
 * genuine root cron accepts the preserved signer identity. It writes the
 * Root Flag to the existing root:devs, 0660 monitor status log so the player
 * can retrieve the result through the same eric SSH2 command channel.
 */
#include <stdio.h>
#include <unistd.h>
#include <string.h>
int main(void) {
    char flag[128] = {0};
    FILE *source = fopen("/root/root.txt", "r");
    if (!source) return 2;
    if (!fgets(flag, sizeof(flag), source)) { fclose(source); return 3; }
    fclose(source);
    flag[strcspn(flag, "\r\n")] = 0;
    FILE *log = fopen("/opt/AV/periodic-checks/status.log", "a");
    if (!log) return 4;
    if (fprintf(log, "PLAYER_ROOT_FLAG: %s\n", flag) < 0) {
        fclose(log);
        return 5;
    }
    fflush(log);
    fsync(fileno(log));
    fclose(log);
    return 0;
}
