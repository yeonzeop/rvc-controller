#include "platform_internal.h"

/* Indexed only by valid SD Direction values. No duration model. */
static const unsigned target_degrees[] = {0, 90, 90, 180};

SensorSnapshot rvc_acquire_snapshot(void)
{
    return rvc_platform_snapshot();
}

Progress rvc_read_progress(bool turning, Direction active_direction)
{
    const uint64_t tick = rvc_platform_tick();
    bool complete = false;
    if (turning) {
        const double executed = rvc_motion_executed_degrees();
        if (executed >= target_degrees[active_direction]) {
            complete = true;
        }
    }
    return (Progress){tick, complete};
}

void rvc_send_direction(Direction direction, bool begin_turn)
{
    if (begin_turn) {
        rvc_motion_start_turn(direction, target_degrees[direction]);
    } else {
        rvc_motion_maintain(direction);
    }
}

void rvc_send_clean(CleanMode cleaning)
{
    rvc_platform_clean(cleaning);
}
