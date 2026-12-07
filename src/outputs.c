#include "rvc_internal.h"

void rvc_write_outputs(const Intents *intents, bool begin_turn)
{
    if (intents->cleaning == RVC_OFF) {
        rvc_send_clean(intents->cleaning);
        rvc_send_direction(intents->motion, begin_turn);
    } else {
        rvc_send_direction(intents->motion, begin_turn);
        rvc_send_clean(intents->cleaning);
    }
}
