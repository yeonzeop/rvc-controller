#include "rvc_internal.h"

Direction rvc_select_turn(bool left, bool right)
{
    if (right) {
        if (left) {
            return RVC_TURN_AROUND;
        }
        return RVC_LEFT;
    }
    return RVC_RIGHT;
}

Decision rvc_advance_fsm(ControllerContext *context,
                         const Evaluation *evaluation, const Progress *progress)
{
    if (context->state == STATE_TURNING) {
        if (!progress->turn_complete) {
            return (Decision){{context->active_direction, RVC_OFF}, false};
        }
        context->state = STATE_NORMAL;
    }
    /* Evaluation is required except during an incomplete turn (SD contract). */
    if (evaluation->situation.general_obstacle) {
        const Direction direction = rvc_select_turn(evaluation->situation.left, evaluation->situation.right);
        context->state = STATE_TURNING;
        context->active_direction = direction;
        return (Decision){{direction, RVC_OFF}, true};
    }
    if (context->state == STATE_BOOST) {
        if (progress->now_tick - context->boost_started_tick < UINT64_C(3)) {
            return (Decision){{RVC_FORWARD, RVC_BOOST}, false};
        }
        context->state = STATE_NORMAL;
    }
    if (evaluation->dust) {
        context->state = STATE_BOOST;
        context->boost_started_tick = progress->now_tick;
        return (Decision){{RVC_FORWARD, RVC_BOOST}, false};
    }
    return (Decision){{RVC_FORWARD, RVC_NORMAL}, false};
}

Intents rvc_split_plan(const ActionPlan *plan)
{
    return (Intents){plan->motion, plan->cleaning};
}
