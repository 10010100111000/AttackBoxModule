/*
 * CI-only ELF with no networking or shell execution.
 * Records the effective UID and the root-stage target available to the
 * signed-monitor job. Installed only in the disposable test container.
 */
#include <stdio.h>
#include <unistd.h>
int main(void) {
    FILE *target = fopen("/root/root.txt", "r");
    if (!target) return 2;
    char value[128];
    if (!fgets(value, sizeof(value), target)) {
        fclose(target);
        return 3;
    }
    fclose(target);
    FILE *proof = fopen("/tmp/era-monitor-root-flag-proof", "w");
    if (!proof) return 4;
    fputs(value, proof);
    fclose(proof);
    FILE *uid = fopen("/tmp/era-monitor-exec-uid", "w");
    if (!uid) return 5;
    fprintf(uid, "%ld\n", (long)geteuid());
    fclose(uid);
    return 0;
}
