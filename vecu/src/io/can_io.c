#include "can_io.h"

#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "silkit/capi/SilKit.h"
#include "vecu_plant.h" /* cantools が DBC から生成 */

static SilKit_Participant *g_participant;
static SilKit_CanController *g_can;
static pthread_mutex_t g_lock = PTHREAD_MUTEX_INITIALIZER;
static float g_rx_speed, g_rx_target;
static bool g_rx_speed_valid, g_rx_target_valid;

#define CHECK(call)                                                                  \
    do {                                                                             \
        SilKit_ReturnCode rc_ = (call);                                              \
        if (rc_ != SilKit_ReturnCode_SUCCESS) {                                      \
            fprintf(stderr, "SIL Kit error in %s: %s\n", #call, SilKit_GetLastErrorString()); \
            return false;                                                            \
        }                                                                            \
    } while (0)

/* 受信コールバック（SIL Kit のスレッドから呼ばれる） */
static void on_frame(void *ctx, SilKit_CanController *c, SilKit_CanFrameEvent *ev) {
    (void)ctx; (void)c;
    const SilKit_CanFrame *f = ev->frame;
    pthread_mutex_lock(&g_lock);
    if (f->id == VECU_PLANT_PLANT_STATUS_FRAME_ID) {
        struct vecu_plant_plant_status_t m;
        if (vecu_plant_plant_status_unpack(&m, f->data.data, f->data.size) == 0) {
            g_rx_speed = (float)vecu_plant_plant_status_speed_meas_decode(m.speed_meas);
            g_rx_speed_valid = true;
        }
    } else if (f->id == VECU_PLANT_TARGET_CMD_FRAME_ID) {
        struct vecu_plant_target_cmd_t m;
        if (vecu_plant_target_cmd_unpack(&m, f->data.data, f->data.size) == 0) {
            g_rx_target = (float)vecu_plant_target_cmd_target_speed_decode(m.target_speed);
            g_rx_target_valid = true;
        }
    }
    pthread_mutex_unlock(&g_lock);
}

static char *read_file(const char *path) {
    FILE *fp = fopen(path, "rb");
    if (!fp) return NULL;
    fseek(fp, 0, SEEK_END); long n = ftell(fp); fseek(fp, 0, SEEK_SET);
    char *buf = malloc((size_t)n + 1);
    if (buf && fread(buf, 1, (size_t)n, fp) == (size_t)n) buf[n] = 0; else { free(buf); buf = NULL; }
    fclose(fp);
    return buf;
}

bool can_io_init(const char *registry_uri, const char *participant_name, const char *config_path) {
    char *cfg_text = config_path ? read_file(config_path) : NULL;
    SilKit_ParticipantConfiguration *cfg = NULL;
    CHECK(SilKit_ParticipantConfiguration_FromString(&cfg, cfg_text ? cfg_text : ""));
    free(cfg_text);
    CHECK(SilKit_Participant_Create(&g_participant, cfg, participant_name, registry_uri));
    CHECK(SilKit_CanController_Create(&g_can, g_participant, "CAN1", "CAN1"));
    SilKit_HandlerId hid;
    CHECK(SilKit_CanController_AddFrameHandler(g_can, NULL, on_frame, SilKit_Direction_Receive, &hid));
    CHECK(SilKit_CanController_SetBaudRate(g_can, 500000, 0, 0));
    CHECK(SilKit_CanController_Start(g_can));
    return true;
}

bool can_io_get_inputs(float *speed, float *target) {
    pthread_mutex_lock(&g_lock);
    if (g_rx_speed_valid) *speed = g_rx_speed;
    if (g_rx_target_valid) *target = g_rx_target;
    bool ok = g_rx_speed_valid || g_rx_target_valid;
    pthread_mutex_unlock(&g_lock);
    return ok;
}

bool can_io_send_duty(float duty) {
    struct vecu_plant_vecu_cmd_t m = {.duty = vecu_plant_vecu_cmd_duty_encode(duty)};
    uint8_t buf[8] = {0};
    int n = vecu_plant_vecu_cmd_pack(buf, &m, sizeof buf);
    if (n < 0) return false;
    SilKit_CanFrame f;
    SilKit_Struct_Init(SilKit_CanFrame, f);
    f.id = VECU_PLANT_VECU_CMD_FRAME_ID;
    f.flags = 0;
    f.dlc = (uint16_t)n;
    f.data.data = buf;
    f.data.size = (size_t)n;
    CHECK(SilKit_CanController_SendFrame(g_can, &f, NULL));
    return true;
}

void can_io_shutdown(void) {
    if (g_participant) SilKit_Participant_Destroy(g_participant);
    g_participant = NULL;
}
