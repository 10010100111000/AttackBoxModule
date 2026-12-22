#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main(void) {
    gid_t group = getegid();
    uid_t user = geteuid();

    if (setresgid(group, group, group) != 0) {
        perror("setresgid");
        return 1;
    }
    if (setresuid(user, user, user) != 0) {
        perror("setresuid");
        return 1;
    }

    if (system("/usr/bin/python /home/developer/dev/siteisup_test.py") == -1) {
        perror("system");
        return 1;
    }
    return 0;
}
