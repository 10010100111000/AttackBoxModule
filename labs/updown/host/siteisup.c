#define _GNU_SOURCE
#include <stdio.h>
#include <unistd.h>

int main(void) {
    uid_t target = geteuid();
    if (setresuid(target, target, target) != 0) {
        perror("setresuid");
        return 1;
    }

    execl("/usr/bin/python2.7",
          "python2.7",
          "/home/developer/dev/siteisup_test.py",
          (char *)NULL);
    perror("execl");
    return 1;
}
