#ifndef RVC_INTERNAL_H
#define RVC_INTERNAL_H
#include <stdbool.h>
#include <stdint.h>
#include "rvc.h"

typedef enum { RVC_FORWARD, RVC_LEFT, RVC_RIGHT, RVC_TURN_AROUND } Direction;
typedef enum { RVC_NORMAL, RVC_OFF, RVC_BOOST } CleanMode;
typedef enum { STATE_NORMAL, STATE_BOOST, STATE_TURNING } State;
typedef struct { bool front, left, right, dust; } SensorSnapshot;
typedef struct { bool front, left, right; } ObstacleStatus;
typedef struct { ObstacleStatus obstacles; bool dust; } SensorData;
typedef struct {
    bool front, left, right, general_obstacle, all_blocked;
} ObstacleSituation;
typedef struct { ObstacleSituation situation; bool dust; } Evaluation;
typedef struct { Direction motion; CleanMode cleaning; } ActionPlan;
typedef struct { Direction motion; CleanMode cleaning; } Intents;
typedef struct { uint64_t now_tick; bool turn_complete; } Progress;
typedef struct { ActionPlan plan; bool begin_turn; } Decision;
typedef struct {
    State state;
    Direction active_direction;
    uint64_t boost_started_tick;
} ControllerContext;

#ifdef __cplusplus
extern "C" {
#endif
SensorSnapshot rvc_acquire_snapshot(void);
ObstacleStatus rvc_interpret_obstacle(const SensorSnapshot *snapshot);
bool rvc_interpret_dust(const SensorSnapshot *snapshot);
SensorData rvc_read_sensors(void);
ObstacleSituation rvc_evaluate_situation(const ObstacleStatus *obstacles);
Direction rvc_select_turn(bool left, bool right);
Decision rvc_advance_fsm(ControllerContext *context,
                         const Evaluation *evaluation, const Progress *progress);
Intents rvc_split_plan(const ActionPlan *plan);
Progress rvc_read_progress(bool turning, Direction active_direction);
void rvc_write_outputs(const Intents *intents, bool begin_turn);
void rvc_send_direction(Direction direction, bool begin_turn);
void rvc_send_clean(CleanMode cleaning);
#ifdef __cplusplus
}
#endif
#endif
