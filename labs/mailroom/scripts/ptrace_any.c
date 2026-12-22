#define _GNU_SOURCE
#include <sys/prctl.h>
#include <linux/prctl.h>

/*
 * The target runs in its own PID namespace. Permit same-container tracing of
 * this specific kpcli process so Matthew can use strace without granting
 * access to the Worker host or another container.
 */
__attribute__((constructor))
static void permit_same_container_trace(void)
{
    (void)prctl(PR_SET_DUMPABLE, 1);
    (void)prctl(PR_SET_PTRACER, PR_SET_PTRACER_ANY);
}
