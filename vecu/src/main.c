/* VECU: 10ms 周期の PI 制御。CAN は SIL Kit、計測は XCP。 */
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#include "app/ctrl.h"
#include "io/can_io.h"
#include "xcp/xcp_if.h"

static volatile sig_atomic_t g_run = 1;
static void on_signal(int s) { (void)s; g_run = 0; }

int main(int argc, char **argv) {
    const char *registry = "silkit://localhost:8501";
    const char *config = NULL;
    bool use_tcp = true; /* 既定は TCP（取りこぼしがなく、SILS では扱いやすい）。UDP は --xcp-transport udp */
    int port = 5555;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--registry") && i + 1 < argc) registry = argv[++i];
        else if (!strcmp(argv[i], "--silkit-config") && i + 1 < argc) config = argv[++i];
        else if (!strcmp(argv[i], "--xcp-transport") && i + 1 < argc) {
            const char *t = argv[++i];
            if (!strcmp(t, "tcp")) use_tcp = true;
            else if (!strcmp(t, "udp")) use_tcp = false;
            else { fprintf(stderr, "unknown transport '%s' (tcp|udp)\n", t); return 2; }
        }
        else if (!strcmp(argv[i], "--xcp-port") && i + 1 < argc) port = atoi(argv[++i]);
        else { fprintf(stderr, "usage: vecu [--registry URI] [--silkit-config FILE] [--xcp-transport tcp|udp] [--xcp-port N]\n"); return 2; }
    }
    signal(SIGINT, on_signal);
    signal(SIGTERM, on_signal);

    ctrl_init();
    if (!xcp_if_init(use_tcp, (uint16_t)port)) { fprintf(stderr, "XCP init failed\n"); return 1; }
    if (!can_io_init(registry, "Vecu", config)) { fprintf(stderr, "SIL Kit init failed\n"); return 1; }
    printf("VECU started (XCP on %s:%d)\n", use_tcp ? "TCP" : "UDP", port);
    fflush(stdout);

    struct timespec next;
    clock_gettime(CLOCK_MONOTONIC, &next);
    while (g_run) {
        can_io_get_inputs(&g_speed_meas, &g_speed_target);
        ctrl_step();
        can_io_send_duty(g_duty);
        xcp_if_event_10ms();

        next.tv_nsec += 10 * 1000 * 1000;
        if (next.tv_nsec >= 1000000000L) { next.tv_nsec -= 1000000000L; next.tv_sec++; }
        clock_nanosleep(CLOCK_MONOTONIC, TIMER_ABSTIME, &next, NULL);
    }
    xcp_if_shutdown();
    can_io_shutdown();
    return 0;
}
