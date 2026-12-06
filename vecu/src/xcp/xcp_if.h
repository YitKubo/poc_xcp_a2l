/* XCP スレーブ（XCPlite）との接続層。制御ロジックには XCP を持ち込まない。 */
#ifndef XCP_IF_H
#define XCP_IF_H
#include <stdbool.h>
#include <stdint.h>

bool xcp_if_init(bool use_tcp, uint16_t port);
void xcp_if_event_10ms(void); /* 周期タスクの末尾で呼ぶ。DAQ のサンプリング点になる */
void xcp_if_shutdown(void);

#endif
