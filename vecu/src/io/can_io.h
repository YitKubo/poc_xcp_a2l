/* SIL Kit の仮想 CAN との入出力。制御ロジックはこの層だけを通して通信する。 */
#ifndef CAN_IO_H
#define CAN_IO_H
#include <stdbool.h>

bool can_io_init(const char *registry_uri, const char *participant_name, const char *config_path);
/* 最新の受信値を取得（受信したことがあれば true） */
bool can_io_get_inputs(float *speed_meas_rpm, float *target_speed_rpm);
bool can_io_send_duty(float duty_percent);
void can_io_shutdown(void);

#endif
