/* 制御ロジック。XCP にも SIL Kit にも依存しない純粋な C。 */
#ifndef CTRL_H
#define CTRL_H
#include <stdint.h>

#define CTRL_PERIOD_S 0.010f

typedef struct {
    float integrator;      /* PI 制御の積分項 [%] */
    float error;           /* 偏差 [rpm] */
    uint32_t task_counter; /* 周期タスクの実行回数 */
} ctrl_state_t;

/* XCP から名前で読めるよう、あえてグローバル変数にしている（RAM 計測の対象） */
extern float g_speed_meas;   /* [rpm] 入力 */
extern float g_speed_target; /* [rpm] 入力 */
extern float g_duty;         /* [%]   出力 */
extern float g_kp;           /* [%/rpm]   ゲイン（RAM 上のパラメータ） */
extern float g_ki;           /* [%/rpm/s] ゲイン（RAM 上のパラメータ） */
extern ctrl_state_t g_ctrl_state;

void ctrl_init(void);
void ctrl_step(void); /* g_speed_* を入力に g_duty を更新する。10ms 周期で呼ぶ */

#endif
