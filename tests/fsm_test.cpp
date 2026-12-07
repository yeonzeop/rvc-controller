#include <gtest/gtest.h>
#include "rvc_internal.h"

static Evaluation input(bool front = false, bool left = false,
                        bool right = false, bool dust = false)
{
    return {{front, left, right, front, front && left && right}, dust};
}
static Decision step(ControllerContext &ctx, const Evaluation &e,
                     uint64_t tick, bool complete = false)
{
    const Progress progress{tick, complete};
    return rvc_advance_fsm(&ctx, &e, &progress);
}
static void expectPlan(const Decision &d, Direction motion, CleanMode cleaning,
                       bool begin = false)
{
    EXPECT_EQ(d.plan.motion, motion);
    EXPECT_EQ(d.plan.cleaning, cleaning);
    EXPECT_EQ(d.begin_turn, begin);
}

class TurnTest : public testing::TestWithParam<unsigned> {};
TEST_P(TurnTest, Q2DirectionTable)
{
    const Direction expected[] = {RVC_RIGHT, RVC_RIGHT, RVC_LEFT, RVC_TURN_AROUND};
    unsigned bits = GetParam();
    EXPECT_EQ(rvc_select_turn(bits & 1, bits & 2), expected[bits]);
}
INSTANTIATE_TEST_SUITE_P(AllSides, TurnTest, testing::Range(0u, 4u));

TEST(Fsm, Q1Q5ObstacleOverridesEveryStateAndDust)
{
    const Direction directions[] = {RVC_RIGHT, RVC_RIGHT, RVC_LEFT, RVC_TURN_AROUND};
    for (State state : {STATE_NORMAL, STATE_BOOST, STATE_TURNING}) {
        for (unsigned bits = 0; bits < 8; ++bits) {
            ControllerContext ctx{state, RVC_LEFT, 0};
            auto e = input(true, bits & 1, bits & 2, bits & 4);
            expectPlan(step(ctx, e, 10, true), directions[bits & 3], RVC_OFF, true);
            EXPECT_EQ(ctx.state, STATE_TURNING);
            EXPECT_EQ(ctx.active_direction, directions[bits & 3]);
        }
    }
}

TEST(Fsm, Q3IncompleteTurnNeedsNoEvaluationAndIgnoresTick)
{
    for (Direction dir : {RVC_LEFT, RVC_RIGHT, RVC_TURN_AROUND}) {
        ControllerContext ctx{STATE_TURNING, dir, 0};
        const Progress p{UINT64_MAX, false};
        expectPlan(rvc_advance_fsm(&ctx, nullptr, &p), dir, RVC_OFF);
        EXPECT_EQ(ctx.state, STATE_TURNING);
    }
}

TEST(Fsm, Q3Q5CompletedTurnReevaluatesDustWithoutResumingOldBoost)
{
    for (bool dust : {false, true}) {
        ControllerContext ctx{STATE_TURNING, RVC_TURN_AROUND, 7};
        expectPlan(step(ctx, input(false, true, true, dust), 100, true),
                   RVC_FORWARD, dust ? RVC_BOOST : RVC_NORMAL);
        EXPECT_EQ(ctx.state, dust ? STATE_BOOST : STATE_NORMAL);
        if (dust) EXPECT_EQ(ctx.boost_started_tick, 100u);
    }
}

TEST(Fsm, Q5BoostIgnoresDustUntilThreeElapsedTicks)
{
    ControllerContext ctx{STATE_NORMAL, RVC_FORWARD, 0};
    expectPlan(step(ctx, input(false, false, false, true), 100), RVC_FORWARD, RVC_BOOST);
    EXPECT_EQ(ctx.boost_started_tick, 100u);
    for (uint64_t now : {100u, 101u, 102u}) {
        for (bool dust : {false, true}) {
            expectPlan(step(ctx, input(false, false, false, dust), now), RVC_FORWARD, RVC_BOOST);
            EXPECT_EQ(ctx.boost_started_tick, 100u);
        }
    }
    expectPlan(step(ctx, input(), 103), RVC_FORWARD, RVC_NORMAL);
    EXPECT_EQ(ctx.state, STATE_NORMAL);
}

TEST(Fsm, Q5ExpiryReentersBoostAtCurrentTickWithoutOneTickDelay)
{
    ControllerContext ctx{STATE_BOOST, RVC_FORWARD, 200};
    expectPlan(step(ctx, input(false, false, false, true), 203), RVC_FORWARD, RVC_BOOST);
    EXPECT_EQ(ctx.boost_started_tick, 203u);
    expectPlan(step(ctx, input(), 205), RVC_FORWARD, RVC_BOOST);
    expectPlan(step(ctx, input(), 1000), RVC_FORWARD, RVC_NORMAL);
}

TEST(Fsm, Q5NearMaximumTickDoesNotOverflow)
{
    ControllerContext ctx{STATE_NORMAL, RVC_FORWARD, 0};
    expectPlan(step(ctx, input(false, false, false, true), UINT64_MAX - 3), RVC_FORWARD, RVC_BOOST);
    expectPlan(step(ctx, input(), UINT64_MAX - 1), RVC_FORWARD, RVC_BOOST);
    expectPlan(step(ctx, input(), UINT64_MAX), RVC_FORWARD, RVC_NORMAL);
}

TEST(Fsm, Q1SideObstaclesAloneDoNotAvoid)
{
    for (unsigned bits = 0; bits < 4; ++bits) {
        ControllerContext ctx{STATE_NORMAL, RVC_FORWARD, 0};
        expectPlan(step(ctx, input(false, bits & 1, bits & 2), 0), RVC_FORWARD, RVC_NORMAL);
    }
}

TEST(Fsm, SplitPlanPreservesEveryValidOutput)
{
    const ActionPlan plans[] = {{RVC_FORWARD, RVC_NORMAL}, {RVC_FORWARD, RVC_BOOST},
        {RVC_LEFT, RVC_OFF}, {RVC_RIGHT, RVC_OFF}, {RVC_TURN_AROUND, RVC_OFF}};
    for (const auto &p : plans) {
        auto intents = rvc_split_plan(&p);
        EXPECT_EQ(intents.motion, p.motion);
        EXPECT_EQ(intents.cleaning, p.cleaning);
    }
}
