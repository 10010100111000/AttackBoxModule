/*
 * CI-only probe: record which uid invoked an ELF from the existing cron job.
 * No shell, file disclosure, network or external calls. Never shipped in image.
 */
#include <stdio.h>
#include <unistd.h>
int main(void) {
    FILE *f = fopen("/tmp/era-monitor-exec-uid", "w");
    if (!f) return 1;
    fprintf(f, "%ld\n", (long)geteuid());
    fclose(f);
    return 0;
}
