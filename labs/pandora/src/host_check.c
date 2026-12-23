#define _POSIX_C_SOURCE 200809L
#include <arpa/inet.h>
#include <netinet/in.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

static int check_console(void) {
    int fd = socket(AF_INET, SOCK_STREAM, 0);
    if (fd < 0) return -1;
    struct sockaddr_in address;
    memset(&address, 0, sizeof(address));
    address.sin_family = AF_INET;
    address.sin_port = htons(80);
    if (inet_pton(AF_INET, "127.0.0.1", &address.sin_addr) != 1) {
        close(fd);
        return -1;
    }
    if (connect(fd, (struct sockaddr *)&address, sizeof(address)) != 0) {
        close(fd);
        return -1;
    }
    const char request[] =
        "GET /pandora_console/ HTTP/1.0\r\n"
        "Host: pandora.panda.htb\r\n"
        "Connection: close\r\n\r\n";
    (void)send(fd, request, sizeof(request) - 1, 0);
    char response[128];
    (void)recv(fd, response, sizeof(response), 0);
    close(fd);
    return 0;
}

int main(int argc, char **argv) {
    const char *username = NULL;
    const char *password = NULL;
    for (int i = 1; i + 1 < argc; i++) {
        if (strcmp(argv[i], "-u") == 0) username = argv[++i];
        else if (strcmp(argv[i], "-p") == 0) password = argv[++i];
    }
    if (username == NULL || password == NULL || username[0] == '\0' || password[0] == '\0') {
        fprintf(stderr, "usage: host_check -u username -p password\n");
        return 2;
    }
    (void)password;
    for (;;) {
        (void)check_console();
        sleep(60);
    }
}
