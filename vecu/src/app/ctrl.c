#include "ctrl.h"

float g_speed_meas = 0.0f;
float g_speed_target = 0.0f;
float g_duty = 0.0f;
float g_kp = 0.02f;
float g_ki = 0.10f;
ctrl_state_t g_ctrl_state;

void ctrl_init(void) {
    g_ctrl_state.integrator = 0.0f;
    g_ctrl_state.error = 0.0f;
    g_ctrl_state.task_counter = 0;
}

static float clampf(float v, float lo, float hi) { return v < lo ? lo : (v > hi ? hi : v); }

void ctrl_step(void) {
    g_ctrl_state.error = g_speed_target - g_speed_meas;
    g_ctrl_state.integrator += g_ki * g_ctrl_state.error * CTRL_PERIOD_S;
    g_ctrl_state.integrator = clampf(g_ctrl_state.integrator, 0.0f, 100.0f); /* アンチワインドアップ */
    g_duty = clampf(g_kp * g_ctrl_state.error + g_ctrl_state.integrator, 0.0f, 100.0f);
    g_ctrl_state.task_counter++;
}
