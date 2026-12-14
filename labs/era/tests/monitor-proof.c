/*
 * CI-only ELF with no networking, shell execution or Flag-content access.
 * Reports only its effective UID and whether the protected Root Flag is
 * readable. Installed solely in the disposable test container.
 */
#include <stdio.h>
#include <unistd.h>
int main(void) {
    FILE *uid = fopen("/tmp/era-monitor-exec-uid", "w");
    if (!uid) return 2;
    fprintf(uid, "%ld\n", (long)geteuid());
    fclose(uid);
    FILE *access = fopen("/tmp/era-monitor-root-readable", "w");
    if (!access) return 3;
    fprintf(access, "%d\n", access("/root/root.txt", R_OK) == 0);
    fclose(access);
    return 0;
}
