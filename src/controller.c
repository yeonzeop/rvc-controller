#include "rvc_internal.h"
#include <stddef.h>

/* Static initialization produces no output before the first sensor snapshot. */
static ControllerContext context = {STATE_NORMAL, RVC_FORWARD, 0};

void rvc_controller_cycle(void)
{
    const bool turning = context.state == STATE_TURNING;
    const Progress progress = rvc_read_progress(turning, context.active_direction);
    Evaluation evaluation;
    const Evaluation *current = NULL;
    if (!turning || progress.turn_complete) {
        const SensorData sensors = rvc_read_sensors();
        evaluation.situation = rvc_evaluate_situation(&sensors.obstacles);
        evaluation.dust = sensors.dust;
        current = &evaluation;
    }
    const Decision decision = rvc_advance_fsm(&context, current, &progress);
    const Intents intents = rvc_split_plan(&decision.plan);
    rvc_write_outputs(&intents, decision.begin_turn);
}
