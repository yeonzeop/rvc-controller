# MC/DC independence pairs

Masking MC/DC. `-` means short-circuited. Each observation is identified by CTest name and per-process sequence number.

| Source / decision | Condition | Evaluation A | Evaluation B |
|---|---|---|---|
| `src/controller.c:9` `context.state == STATE_TURNING` | `context.state == STATE_TURNING` | `ControllerInitial.Q7StartsWithNormalCleaningWhenNoFrontObstacleOrDust#0`: 0 → 0 | `Controller.Q1ThroughQ8LifecycleWithFreshSnapshotAfterEachTurn#10`: 1 → 1 |
| `src/controller.c:13` `!turning &#124;&#124; progress.turn_complete` | `!turning` | `ControllerInitial.Q7StartsWithNormalCleaningWhenNoFrontObstacleOrDust#2`: 1,- → 1 | `Controller.Q1ThroughQ8LifecycleWithFreshSnapshotAfterEachTurn#13`: 0,0 → 0 |
| `src/controller.c:13` `!turning &#124;&#124; progress.turn_complete` | `progress.turn_complete` | `Controller.Q1ThroughQ8LifecycleWithFreshSnapshotAfterEachTurn#13`: 0,0 → 0 | `Controller.Q1ThroughQ8LifecycleWithFreshSnapshotAfterEachTurn#21`: 0,1 → 1 |
| `src/fsm.c:5` `right` | `right` | `Fsm.Q1Q5ObstacleOverridesEveryStateAndDust#2`: 0 → 0 | `Fsm.Q1Q5ObstacleOverridesEveryStateAndDust#8`: 1 → 1 |
| `src/fsm.c:6` `left` | `left` | `Fsm.Q1Q5ObstacleOverridesEveryStateAndDust#9`: 0 → 0 | `Fsm.Q1Q5ObstacleOverridesEveryStateAndDust#13`: 1 → 1 |
| `src/fsm.c:17` `context->state == STATE_TURNING` | `context->state == STATE_TURNING` | `Fsm.Q1Q5ObstacleOverridesEveryStateAndDust#0`: 0 → 0 | `Fsm.Q1Q5ObstacleOverridesEveryStateAndDust#56`: 1 → 1 |
| `src/fsm.c:18` `!progress->turn_complete` | `!progress->turn_complete` | `Fsm.Q1Q5ObstacleOverridesEveryStateAndDust#57`: 0 → 0 | `Fsm.Q3IncompleteTurnNeedsNoEvaluationAndIgnoresTick#1`: 1 → 1 |
| `src/fsm.c:24` `evaluation->situation.general_obstacle` | `evaluation->situation.general_obstacle` | `Fsm.Q1Q5ObstacleOverridesEveryStateAndDust#1`: 1 → 1 | `Fsm.Q3Q5CompletedTurnReevaluatesDustWithoutResumingOldBoost#2`: 0 → 0 |
| `src/fsm.c:30` `context->state == STATE_BOOST` | `context->state == STATE_BOOST` | `Fsm.Q3Q5CompletedTurnReevaluatesDustWithoutResumingOldBoost#3`: 0 → 0 | `Fsm.Q5BoostIgnoresDustUntilThreeElapsedTicks#6`: 1 → 1 |
| `src/fsm.c:31` `progress->now_tick - context->boost_started_tick < UINT64_C(3)` | `progress->now_tick - context->boost_started_tick < UINT64_C(3)` | `Fsm.Q5BoostIgnoresDustUntilThreeElapsedTicks#7`: 1 → 1 | `Fsm.Q5BoostIgnoresDustUntilThreeElapsedTicks#31`: 0 → 0 |
| `src/fsm.c:36` `evaluation->dust` | `evaluation->dust` | `Fsm.Q3Q5CompletedTurnReevaluatesDustWithoutResumingOldBoost#4`: 0 → 0 | `Fsm.Q3Q5CompletedTurnReevaluatesDustWithoutResumingOldBoost#9`: 1 → 1 |
| `src/outputs.c:5` `intents->cleaning == RVC_OFF` | `intents->cleaning == RVC_OFF` | `ControllerInitial.Q7StartsWithNormalCleaningWhenNoFrontObstacleOrDust#8`: 0 → 0 | `Ports.Q4Q6OnlyFinalPlanAndRequiredOutputOrder#0`: 1 → 1 |
| `src/ports.c:15` `turning` | `turning` | `ControllerInitial.Q7StartsWithNormalCleaningWhenNoFrontObstacleOrDust#1`: 0 → 0 | `Ports.Q3NewTurnResetsProgressAndMaintainingPreservesIt#2`: 1 → 1 |
| `src/ports.c:17` `executed >= target_degrees[active_direction]` | `executed >= target_degrees[active_direction]` | `Ports.Q3NewTurnResetsProgressAndMaintainingPreservesIt#3`: 1 → 1 | `Ports.Q3NewTurnResetsProgressAndMaintainingPreservesIt#6`: 0 → 0 |
| `src/ports.c:26` `begin_turn` | `begin_turn` | `ControllerInitial.Q7StartsWithNormalCleaningWhenNoFrontObstacleOrDust#9`: 0 → 0 | `Ports.Q3NewTurnResetsProgressAndMaintainingPreservesIt#0`: 1 → 1 |
| `src/sensors.c:23` `obstacles->front && obstacles->left && obstacles->right` | `obstacles->front` | `AllInputs/SituationTest.Q1FrontOnlyAndAllBlocked/0#0`: 0,-,- → 0 | `AllInputs/SituationTest.Q1FrontOnlyAndAllBlocked/7#0`: 1,1,1 → 1 |
| `src/sensors.c:23` `obstacles->front && obstacles->left && obstacles->right` | `obstacles->left` | `AllInputs/SituationTest.Q1FrontOnlyAndAllBlocked/1#0`: 1,0,- → 0 | `AllInputs/SituationTest.Q1FrontOnlyAndAllBlocked/7#0`: 1,1,1 → 1 |
| `src/sensors.c:23` `obstacles->front && obstacles->left && obstacles->right` | `obstacles->right` | `AllInputs/SituationTest.Q1FrontOnlyAndAllBlocked/3#0`: 1,1,0 → 0 | `AllInputs/SituationTest.Q1FrontOnlyAndAllBlocked/7#0`: 1,1,1 → 1 |
