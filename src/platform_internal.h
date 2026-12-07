#ifndef PLATFORM_INTERNAL_H
#define PLATFORM_INTERNAL_H
#include "rvc_internal.h"
/* Internal integration boundary, not a public controller input protocol.
 * Implementations provide valid snapshots and monotonic, non-wrapping ticks.
 * Motion progress is actual nonnegative executed degrees for the current turn;
 * never derive it from evaluation count or a fixed tick duration.
 * start_turn resets the actuator's progress, maintain does not.
 * Hardware implementation is outside R6. Tests supply an internal fake. */
#ifdef __cplusplus
extern "C" {
#endif
SensorSnapshot rvc_platform_snapshot(void);
uint64_t rvc_platform_tick(void);
double rvc_motion_executed_degrees(void);
void rvc_motion_start_turn(Direction direction, unsigned target_degrees);
void rvc_motion_maintain(Direction direction);
void rvc_platform_clean(CleanMode cleaning);
#ifdef __cplusplus
}
#endif
#endif
