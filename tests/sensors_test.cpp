#include <gtest/gtest.h>
#include "rvc_internal.h"

static SensorSnapshot supplied;
static unsigned reads;
extern "C" SensorSnapshot rvc_acquire_snapshot(void)
{
    ++reads;
    return supplied;
}

TEST(Sensors, Q8AllSixteenSnapshotsRemainAtomic)
{
    for (unsigned bits = 0; bits < 16; ++bits) {
        SCOPED_TRACE(bits);
        supplied = {bool(bits & 1), bool(bits & 2), bool(bits & 4), bool(bits & 8)};
        reads = 0;
        const SensorData data = rvc_read_sensors();
        EXPECT_EQ(reads, 1u);
        EXPECT_EQ(data.obstacles.front, supplied.front);
        EXPECT_EQ(data.obstacles.left, supplied.left);
        EXPECT_EQ(data.obstacles.right, supplied.right);
        EXPECT_EQ(data.dust, supplied.dust);
    }
}

class SituationTest : public testing::TestWithParam<unsigned> {};
TEST_P(SituationTest, Q1FrontOnlyAndAllBlocked)
{
    const unsigned bits = GetParam();
    const ObstacleStatus obstacles{bool(bits & 1), bool(bits & 2), bool(bits & 4)};
    const auto situation = rvc_evaluate_situation(&obstacles);
    EXPECT_EQ(situation.front, obstacles.front);
    EXPECT_EQ(situation.left, obstacles.left);
    EXPECT_EQ(situation.right, obstacles.right);
    EXPECT_EQ(situation.general_obstacle, obstacles.front);
    EXPECT_EQ(situation.all_blocked, bits == 7);
}
INSTANTIATE_TEST_SUITE_P(AllInputs, SituationTest, testing::Range(0u, 8u));
