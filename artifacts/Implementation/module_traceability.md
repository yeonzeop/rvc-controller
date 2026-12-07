# SD → C11 구현 추적성

기준: `SD/structure_chart.md`의 14개 업무 모듈 및 2026-12-07 내부 회전 계약. 공개 API는 `include/rvc.h`의 `rvc_controller_cycle(void)` 하나다. 타입과 내부 모듈 선언은 `src/rvc_internal.h`, 실행 환경과의 내부 링크 계약은 `src/platform_internal.h`에 둔다.

| SD 모듈 | C 함수 | 생산 파일 | SA 프로세스 |
|---|---|---|---|
| Main | main | src/main.c | 0 |
| Controller | rvc_controller_cycle | src/controller.c | 0, 2, 2.2, 2.2.1 |
| ReadProgress | rvc_read_progress | src/ports.c | 2.2.1 |
| ReadSensors | rvc_read_sensors | src/sensors.c | 1 |
| AcquireSnapshot | rvc_acquire_snapshot | src/ports.c | 1 |
| InterpretObstacle | rvc_interpret_obstacle | src/sensors.c | 1.1 |
| InterpretDust | rvc_interpret_dust | src/sensors.c | 1.2 |
| EvaluateSituation | rvc_evaluate_situation | src/sensors.c | 2.1 |
| AdvanceFSM | rvc_advance_fsm | src/fsm.c | 2, 2.2, 2.2.1 |
| SelectTurn | rvc_select_turn | src/fsm.c | 2.2.1 |
| SplitPlan | rvc_split_plan | src/fsm.c | 2.2, 2.2.2 |
| WriteOutputs | rvc_write_outputs | src/outputs.c | 3 |
| SendDirection | rvc_send_direction | src/ports.c | 3.1 |
| SendClean | rvc_send_clean | src/ports.c | 3.2 |

`python3 tools/validate_implementation.py`는 Clang AST에서 실제 직접 호출을 추출하여 14개 모듈의 호출 집합과 대조한다. 실행 결과는 [call-hierarchy.json](evidence/call-hierarchy.json)에 보존했다. 호출 순서는 Controller/출력 통합 테스트의 실제 이벤트 순서로 별도 검증했다.

ControllerContext는 controller.c에서 정적 소유하며 AdvanceFSM만 상태 전이를 수행한다. 센서/출력/플랫폼 모듈에는 전달하지 않는다. 센서 한 묶음을 값으로 해석하고, 회전 미완료에는 Evaluation을 null로 전달한다. SD의 non-null/enum/비감소 Tick 유효 입력 계약을 그대로 적용한다.

내부 말단 의존성은 snapshot, tick, 실제 회전 실행 각도 조회, 회전 시작/유지, 청소 명령 전달이다. 이들은 기존 HW 제외 범위의 링크 경계이며 새로운 외부 Controller 입력이나 업무 모듈 호출 계층이 아니다. 정상 모드는 흡입 정상+물걸레 켬, Off는 둘 다 끔, Boost는 흡입 강화+물걸레 정상이라는 enum 의미를 그대로 전달한다.

HW backend는 제공하지 않는다. 테스트의 fake_platform.cpp는 내부 실행부 대역이며 제품 구현으로 포함하지 않는다. 회전 진행량은 테스트에서만 설정하며 공개 API에 완료/각도 주입을 만들지 않았다. 실제 물리 각도의 검출, HW 제어, 웹 시뮬레이터와의 연동은 이번 단위 구현 검증의 범위 밖이다.
