/*
 * CI-only proof ELF for the disposable Era target.
 * It runs only after the player replaces the group-writable monitor and the
 * genuine root cron accepts the preserved signer identity. It writes a
 * one-line proof and the Root Flag to the existing root:devs, 0660 monitor
 * status log. The player retrieves that line through the eric SSH2 channel.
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
    int readable = access("/root/root.txt", R_OK) == 0 ? 1 : 0;
    if (fprintf(log, "PLAYER_ROOT_PROOF: uid=%ld readable=%d flag=%s\n",
                (long)geteuid(), readable, flag) < 0) {
        fclose(log);
        return 5;
    }
    fflush(log);
    fsync(fileno(log));
    fclose(log);
    return 0;
}
