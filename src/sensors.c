#include "rvc_internal.h"

ObstacleStatus rvc_interpret_obstacle(const SensorSnapshot *snapshot)
{
    return (ObstacleStatus){snapshot->front, snapshot->left, snapshot->right};
}

bool rvc_interpret_dust(const SensorSnapshot *snapshot)
{
    return snapshot->dust;
}

SensorData rvc_read_sensors(void)
{
    const SensorSnapshot snapshot = rvc_acquire_snapshot();
    const ObstacleStatus obstacles = rvc_interpret_obstacle(&snapshot);
    const bool dust = rvc_interpret_dust(&snapshot);
    return (SensorData){obstacles, dust};
}

ObstacleSituation rvc_evaluate_situation(const ObstacleStatus *obstacles)
{
    const bool all_blocked = obstacles->front && obstacles->left && obstacles->right;
    return (ObstacleSituation){obstacles->front, obstacles->left, obstacles->right, obstacles->front, all_blocked};
}
