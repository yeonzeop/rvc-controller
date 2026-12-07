#ifndef FAKE_PLATFORM_H
#define FAKE_PLATFORM_H
#include <vector>
#include "platform_internal.h"

struct FakePlatform {
    SensorSnapshot snapshot{};
    uint64_t tick{};
    double degrees{};
    unsigned snapshots{}, ticks{}, progress_reads{}, starts{};
    Direction direction = RVC_FORWARD;
    CleanMode cleaning = RVC_NORMAL;
    unsigned target{};
    std::vector<char> events;
};
extern FakePlatform fake;
extern void (*after_clean)();
#endif
