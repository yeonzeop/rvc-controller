#include "fake_platform.h"
FakePlatform fake;
void (*after_clean)() = nullptr;
extern "C" SensorSnapshot rvc_platform_snapshot(void)
{
    ++fake.snapshots;
    fake.events.push_back('S');
    return fake.snapshot;
}
extern "C" uint64_t rvc_platform_tick(void)
{
    ++fake.ticks;
    fake.events.push_back('T');
    return fake.tick;
}
extern "C" double rvc_motion_executed_degrees(void)
{
    ++fake.progress_reads;
    fake.events.push_back('P');
    return fake.degrees;
}
extern "C" void rvc_motion_start_turn(Direction direction, unsigned target)
{
    ++fake.starts;
    fake.degrees = 0;
    fake.target = target;
    fake.direction = direction;
    fake.events.push_back('B');
}
extern "C" void rvc_motion_maintain(Direction direction)
{
    fake.direction = direction;
    fake.events.push_back('D');
}
extern "C" void rvc_platform_clean(CleanMode cleaning)
{
    fake.cleaning = cleaning;
    fake.events.push_back('C');
    if (after_clean) after_clean();
}
