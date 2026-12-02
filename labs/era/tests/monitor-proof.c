/*
 * Disposable CI-only Era monitor probe. It is NOT installed in a Lab image.
 * The checker replaces the writable monitor as the ordinary devs user, then
 * waits for the existing root cron job to run this and emit the target proof.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int main(void) {
    FILE *source = fopen("/root/root.txt", "r");
    if (!source) return 20;
    char line[256];
    if (!fgets(line, sizeof(line), source)) {
        fclose(source);
        return 21;
    }
    fclose(source);
    FILE *proof = fopen("/tmp/era-e2e-root-proof", "w");
    if (!proof) return 22;
    fputs(line, proof);
    fclose(proof);
    return 0;
}
