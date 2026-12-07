#include <gtest/gtest.h>
#include <csetjmp>
#include "fake_platform.h"

extern "C" int rvc_application_main(void);
static std::jmp_buf stop_loop;
static void stopAfterThreeCycles()
{
    if (fake.ticks == 3) std::longjmp(stop_loop, 1);
}

TEST(Main, Q7RepeatsControllerWithoutInventingTickOrExitPolicy)
{
    fake = FakePlatform{};
    fake.snapshot.dust = true;
    after_clean = stopAfterThreeCycles;
    if (setjmp(stop_loop) == 0) {
        rvc_application_main();
        ADD_FAILURE() << "Main must keep evaluating";
    }
    after_clean = nullptr;
    EXPECT_EQ(fake.ticks, 3u);
    EXPECT_EQ(fake.snapshots, 3u);
    EXPECT_EQ(fake.tick, 0u);
    EXPECT_EQ(fake.direction, RVC_FORWARD);
    EXPECT_EQ(fake.cleaning, RVC_BOOST);
}
