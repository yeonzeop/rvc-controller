#include <gtest/gtest.h>
#include "fake_platform.h"

class Ports : public testing::Test {
    void SetUp() override { fake = FakePlatform{}; }
};

TEST(ControllerInitial, Q7StartsWithNormalCleaningWhenNoFrontObstacleOrDust)
{
    fake = FakePlatform{};
    fake.snapshot = {false, true, true, false};
    rvc_controller_cycle();
    EXPECT_EQ(fake.events, (std::vector<char>{'T', 'S', 'D', 'C'}));
    EXPECT_EQ(fake.direction, RVC_FORWARD);
    EXPECT_EQ(fake.cleaning, RVC_NORMAL);
    EXPECT_EQ(fake.snapshots, 1u);
    EXPECT_EQ(fake.starts, 0u);
}

TEST_F(Ports, SnapshotAndExternalTickAreReadOnce)
{
    fake.snapshot = {true, false, true, true};
    fake.tick = 314;
    const auto s = rvc_acquire_snapshot();
    EXPECT_TRUE(s.front);
    EXPECT_FALSE(s.left);
    EXPECT_TRUE(s.right);
    EXPECT_TRUE(s.dust);
    const auto p = rvc_read_progress(false, RVC_FORWARD);
    EXPECT_EQ(p.now_tick, 314u);
    EXPECT_FALSE(p.turn_complete);
    EXPECT_EQ(fake.snapshots, 1u);
    EXPECT_EQ(fake.ticks, 1u);
    EXPECT_EQ(fake.progress_reads, 0u);
}

class AngleTest : public testing::TestWithParam<unsigned> {};
TEST_P(AngleTest, Q3ActualAngleThresholdWithoutTimeAssumption)
{
    fake = FakePlatform{};
    const unsigned index = GetParam();
    const Direction directions[] = {RVC_LEFT, RVC_RIGHT, RVC_TURN_AROUND};
    const Direction dir = directions[index / 3];
    const unsigned target = dir == RVC_TURN_AROUND ? 180 : 90;
    const double offsets[] = {-0.25, 0.0, 0.25};
    fake.degrees = target + offsets[index % 3];
    fake.tick = UINT64_MAX;
    auto p = rvc_read_progress(true, dir);
    EXPECT_EQ(p.now_tick, UINT64_MAX);
    EXPECT_EQ(p.turn_complete, index % 3 != 0);
    EXPECT_EQ(fake.progress_reads, 1u);
}
INSTANTIATE_TEST_SUITE_P(AllTargets, AngleTest, testing::Range(0u, 9u));

TEST_F(Ports, Q3NewTurnResetsProgressAndMaintainingPreservesIt)
{
    for (Direction dir : {RVC_LEFT, RVC_RIGHT, RVC_TURN_AROUND}) {
        rvc_send_direction(dir, true);
        EXPECT_EQ(fake.direction, dir);
        EXPECT_EQ(fake.target, dir == RVC_TURN_AROUND ? 180u : 90u);
        fake.degrees = 45;
        rvc_send_direction(dir, false);
        EXPECT_EQ(fake.degrees, 45);
        fake.degrees = fake.target;
        EXPECT_TRUE(rvc_read_progress(true, dir).turn_complete);
        rvc_send_direction(dir, true);
        EXPECT_FALSE(rvc_read_progress(true, dir).turn_complete);
    }
    EXPECT_EQ(fake.starts, 6u);
}

TEST_F(Ports, Q4Q6OnlyFinalPlanAndRequiredOutputOrder)
{
    const Intents off{RVC_LEFT, RVC_OFF};
    rvc_write_outputs(&off, true);
    EXPECT_EQ(fake.events, (std::vector<char>{'C', 'B'}));
    EXPECT_EQ(fake.cleaning, RVC_OFF);
    for (CleanMode mode : {RVC_NORMAL, RVC_BOOST}) {
        fake.events.clear();
        const Intents on{RVC_FORWARD, mode};
        rvc_write_outputs(&on, false);
        EXPECT_EQ(fake.events, (std::vector<char>{'D', 'C'}));
        EXPECT_EQ(fake.cleaning, mode);
        EXPECT_EQ(fake.direction, RVC_FORWARD);
    }
}

TEST(Controller, Q1ThroughQ8LifecycleWithFreshSnapshotAfterEachTurn)
{
    fake = FakePlatform{};
    fake.snapshot = {true, false, true, true};
    rvc_controller_cycle();
    EXPECT_EQ(fake.events, (std::vector<char>{'T', 'S', 'C', 'B'}));
    EXPECT_EQ(fake.direction, RVC_LEFT);
    EXPECT_EQ(fake.cleaning, RVC_OFF);
    EXPECT_EQ(fake.snapshots, 1u);

    fake.events.clear();
    fake.snapshot = {false, false, false, false};
    fake.tick = 100; // No elapsed time can finish a turn.
    rvc_controller_cycle();
    EXPECT_EQ(fake.events, (std::vector<char>{'T', 'P', 'C', 'D'}));
    EXPECT_EQ(fake.snapshots, 1u);
    EXPECT_EQ(fake.starts, 1u);
    EXPECT_EQ(fake.cleaning, RVC_OFF);

    fake.events.clear();
    fake.degrees = 90;
    fake.snapshot = {true, true, true, true};
    rvc_controller_cycle();
    EXPECT_EQ(fake.events, (std::vector<char>{'T', 'P', 'S', 'C', 'B'}));
    EXPECT_EQ(fake.direction, RVC_TURN_AROUND);
    EXPECT_EQ(fake.degrees, 0);
    EXPECT_EQ(fake.target, 180u);

    fake.degrees = 179.9;
    rvc_controller_cycle();
    EXPECT_EQ(fake.snapshots, 2u);
    fake.degrees = 180;
    fake.snapshot = {false, true, true, true};
    rvc_controller_cycle();
    EXPECT_EQ(fake.snapshots, 3u);
    EXPECT_EQ(fake.direction, RVC_FORWARD);
    EXPECT_EQ(fake.cleaning, RVC_BOOST);
    EXPECT_EQ(fake.starts, 2u); // No unconditional extra 90-degree turn.

    fake.snapshot.dust = false;
    rvc_controller_cycle(); // same tick
    EXPECT_EQ(fake.cleaning, RVC_BOOST);
    fake.tick = 102;
    rvc_controller_cycle();
    EXPECT_EQ(fake.cleaning, RVC_BOOST);
    fake.tick = 103;
    rvc_controller_cycle();
    EXPECT_EQ(fake.cleaning, RVC_NORMAL);

    fake.snapshot.dust = true;
    rvc_controller_cycle();
    EXPECT_EQ(fake.cleaning, RVC_BOOST);
    fake.tick = 104;
    fake.snapshot = {true, false, false, true};
    rvc_controller_cycle();
    EXPECT_EQ(fake.direction, RVC_RIGHT);
    EXPECT_EQ(fake.cleaning, RVC_OFF);
    fake.degrees = 90;
    fake.snapshot = {false, false, false, false};
    rvc_controller_cycle();
    EXPECT_EQ(fake.cleaning, RVC_NORMAL); // Previous boost is cancelled.
}
