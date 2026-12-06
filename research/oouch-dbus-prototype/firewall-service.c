#define _GNU_SOURCE
#include <systemd/sd-bus.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#define RULE_LOG "/var/lib/oouch-dbus-prototype/rules.log"

static int execute_rule(sd_bus_message *m, void *userdata, sd_bus_error *ret_error) {
    const char *rule = NULL;
    (void)userdata;
    (void)ret_error;

    int r = sd_bus_message_read(m, "s", &rule);
    if (r < 0) return r;
    if (!rule || strlen(rule) > 256) return -EINVAL;

    /* Intentionally vulnerable prototype: shell metacharacters are not escaped. */
    char command[512];
    int n = snprintf(command, sizeof(command),
                     "printf '%%s\\n' '%s' >> " RULE_LOG, rule);
    if (n < 0 || (size_t)n >= sizeof(command)) return -EINVAL;

    int status = system(command);
    if (status != 0) return sd_bus_reply_method_return(m, "s", "command-failed");
    return sd_bus_reply_method_return(m, "s", "accepted");
}

static const sd_bus_vtable firewall_vtable[] = {
    SD_BUS_VTABLE_START(0),
    SD_BUS_METHOD("ApplyRule", "s", "s", execute_rule, SD_BUS_VTABLE_UNPRIVILEGED),
    SD_BUS_VTABLE_END
};

int main(void) {
    sd_bus *bus = NULL;
    int r = sd_bus_open_system(&bus);
    if (r < 0) {
        fprintf(stderr, "cannot connect to system bus: %s\\n", strerror(-r));
        return 1;
    }
    r = sd_bus_add_object_vtable(bus, NULL, "/com/ttp/Firewall",
                                 "com.ttp.Firewall", firewall_vtable, NULL);
    if (r < 0) return 2;
    r = sd_bus_request_name(bus, "com.ttp.Firewall", 0);
    if (r < 0) return 3;

    for (;;) {
        r = sd_bus_process(bus, NULL);
        if (r < 0) return 4;
        if (r > 0) continue;
        r = sd_bus_wait(bus, (uint64_t)-1);
        if (r < 0) return 5;
    }
}
