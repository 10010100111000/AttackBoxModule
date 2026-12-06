#define _GNU_SOURCE
#include <systemd/sd-bus.h>
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int block_client(sd_bus_message *message, void *userdata, sd_bus_error *ret_error) {
    const char *client_ip = NULL;
    (void)userdata;
    (void)ret_error;

    int r = sd_bus_message_read(message, "s", &client_ip);
    if (r < 0)
        return r;
    if (!client_ip || strlen(client_ip) > 512)
        return -EINVAL;

    char command[1024];
    int n = snprintf(command, sizeof(command),
                     "iptables -A PREROUTING -s %s -t mangle -j DROP", client_ip);
    if (n < 0 || (size_t)n >= sizeof(command))
        return -EINVAL;

    fprintf(stderr, "Block called with input length %zu\n", strlen(client_ip));
    int status = system(command);
    fprintf(stderr, "iptables shell command returned %d\n", status);
    r = sd_bus_reply_method_return(message, "s", "Carried out :D");
    fprintf(stderr, "D-Bus method reply status %d\n", r);
    return r;
}

static const sd_bus_vtable block_vtable[] = {
    SD_BUS_VTABLE_START(0),
    SD_BUS_METHOD("Block", "s", "s", block_client, SD_BUS_VTABLE_UNPRIVILEGED),
    SD_BUS_VTABLE_END
};

int main(void) {
    sd_bus *bus = NULL;
    int r = sd_bus_open_system(&bus);
    if (r < 0) {
        fprintf(stderr, "cannot connect to system bus: %s\n", strerror(-r));
        return 1;
    }

    r = sd_bus_add_object_vtable(bus, NULL, "/htb/oouch/Block",
                                 "htb.oouch.Block", block_vtable, NULL);
    if (r < 0) {
        fprintf(stderr, "cannot register object vtable: %s\n", strerror(-r));
        return 2;
    }

    r = sd_bus_request_name(bus, "htb.oouch.Block", 0);
    if (r < 0) {
        fprintf(stderr, "cannot own service name: %s\n", strerror(-r));
        return 3;
    }

    fprintf(stderr, "registered htb.oouch.Block on the private system bus\n");
    for (;;) {
        r = sd_bus_process(bus, NULL);
        if (r < 0)
            return 4;
        if (r > 0)
            continue;
        r = sd_bus_wait(bus, (uint64_t)-1);
        if (r < 0)
            return 5;
    }
}
