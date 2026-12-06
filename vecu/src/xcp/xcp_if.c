#include "xcp_if.h"

#include <stdio.h>
#include <xcplib.h>

static tXcpEventId g_evt_10ms;

bool xcp_if_init(bool use_tcp, uint16_t port) {
    XcpSetLogLevel(3);
    if (!XcpInit("vecu", "EPK_0001", XCP_MODE_LOCAL)) return false;
    const uint8_t addr[4] = {0, 0, 0, 0}; /* 0.0.0.0 = 全インタフェース */
    if (!XcpEthServerInit(addr, port, use_tcp, 1024 * 32)) return false;
    g_evt_10ms = XcpCreateEvent("task_10ms", 10 * 1000 * 1000, 0); /* 10ms = 10,000,000 ns */
    return true;
}

void xcp_if_event_10ms(void) { XcpEvent(g_evt_10ms); }

void xcp_if_shutdown(void) { XcpEthServerShutdown(); }
