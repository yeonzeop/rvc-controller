# 구현 및 테스트 결과 — 2026-12-07

SD의 14개 모듈을 C11/GCC로 구현했다. 단위/모듈 통합 테스트 36개가 모두 통과했고, 전체 생산 C 코드에서 세 커버리지 목표를 각각 충족했다. 외부 회전 완료 입력과 고정 회전 시간은 없다.

| 지표 | 실행/입증 수 | 전체 의무 수 | 결과 | 기준 |
|---|---:|---:|---:|---:|
| Statement | 61 | 61 | 100% | ≥90% |
| Branch | 34 | 34 | 100% | ≥90% |
| MC/DC | 18 | 18 | 100% | ≥90% |

[기계 판독 결과](coverage/summary.json), [문장별 실행 횟수](coverage/statements.json), [분기별 횟수](coverage/branches.json), [MC/DC 실행 쌍](coverage/mcdc_pairs.md), [원시 실행 추적](coverage/decision-trace.jsonl)을 제공한다. 수치는 테스트 성공과 별도로 판정했다. 미실행 문장/분기와 입증하지 못한 조건 의무는 없다.

## 측정 범위와 방법

대상은 src/의 생산 C 파일 6개 전체다: controller.c, fsm.c, main.c, outputs.c, ports.c, sensors.c. 생산 파일을 수치 달성을 위해 제외하지 않았다. 헤더는 타입·선언이며 실행 코드가 없다. tests/, GoogleTest, 검증용 추적 runtime, Python 검증 도구는 생산 코드 분모에 넣지 않았다. HW backend와 웹 시뮬레이터는 아직 구현하지 않았으며 그에 대한 커버리지를 주장하지 않는다.

- **Statement**: Clang AST로 실행 가능한 소스 구문을 먼저 목록화한다. 초기화가 있는 지역 선언, if 평가, 표현식/대입/호출, return을 각각 1개로 센다. 복합문 괄호, 비초기화 선언, 정적 데이터 초기화, 실행할 조건/증감이 없는 `for (;;)` 문법은 실행 의무가 아니다. main의 반복 호출은 포함한다. 각 구문은 고유한 소스 행에 있으며 GCC gcov 실행 카운터를 이 목록에 대응한다. 함수 선언 행이나 중괄호 등 gcov의 line 분모를 사용하지 않는다. 대응이 없거나 한 행에 여러 문장이 있으면 측정을 실패시킨다. 파일별 구문 수는 controller 11, fsm 24, main 1, outputs 5, ports 12, sensors 8이다.
- **Branch**: GCC의 전체 조건 분기 결과 중 실행 횟수가 0보다 큰 결과를 센다. 호출 횟수/비조건 점프를 분모에 혼합하지 않는다. 원시 GCC JSON과 미실행 여부를 모두 보존한다.
- **MC/DC**: masking 방식을 사용하며 단락 평가로 실행되지 않은 조건은 `-1`/`-`로 기록한다. if 결정뿐 아니라 복합 Boolean 계산과 `turning` Boolean 비교 초기화도 포함한다. 각 원자 조건이 실제로 0과 1로 평가되고, 결정 결과가 반대로 바뀌며, 다른 실행된 조건은 동일하거나 단락 평가로 마스킹된 두 실행을 증거로 남긴다. 조건별 쌍에는 테스트 이름, 실행 순번, 조건 벡터, 결정 결과가 있다. 혼합 AND/OR 등 현재 검증기가 지원하지 않는 형태가 생기면 자동 통과하지 않고 실패한다.
- GCC 자체 `-fcondition-coverage`/`gcov --conditions` 결과는 34/34 condition outcomes다. 이는 17개 원자 조건의 true/false 의무에 해당한다. 별도 추적은 컴파일러 CFG 분기가 없는 `turning` 비교 초기화도 포함하여 18개 조건 의무를 검증한다. GCC outcome 수를 그대로 조건 의무 수라고 보고하지 않는다.
- MC/DC 실행 추적은 build/trace-source/에 생산 소스의 조건만 값을 보존하는 로깅 함수로 감싼 사본을 생성하고 동일 GCC/G++와 동일 테스트 36개를 다시 실행한다. 단락 평가 순서를 유지하고 임의의 미평가 조건을 실행하지 않는다. 실제 생산 소스는 수정하지 않는다. Statement/Branch 및 기본 GCC MC/DC 수치는 원본 소스에서 얻는다. 추적 소스는 `python3 tools/coverage.py`로 재생성할 수 있다.
- 0개 의무는 100%로 간주하지 않는다. 이번 전체 분모는 모두 0보다 크며, 검증기는 0이면 검토가 필요하도록 실패한다. main처럼 결정이 없는 개별 파일은 해당 지표 N/A다.

측정 옵션은 `-std=c11 -O0 -g --coverage -fcondition-coverage`, 생산 경고 옵션은 `-Wall -Wextra -Werror -pedantic`이다. GCC/G++/gcov 16.2.0, CMake 4.4.5, GoogleTest 1.18.0을 사용했다. Apple Clang 21.0.0은 AST 구문 목록과 호출 관계 검사에만 사용했다. 생산 코드와 테스트 실행 파일은 GCC/G++로 컴파일했다. GoogleTest도 G++로 소스 빌드했다.

## 요구사항별 실행 증거

| 근거 | 주요 GoogleTest | 검증 내용 |
|---|---|---|
| Q1/Q2, 2.1, SelectTurn | SituationTest 전 8조합, TurnTest 전 4조합, Fsm.Q1Q5ObstacleOverridesEveryStateAndDust | 전방만 회피, 좌/우/180도 선택, 장애물 최우선 |
| Q3/Q4, Turning FSM | Fsm.Q3IncompleteTurnNeedsNoEvaluationAndIgnoresTick, AngleTest 전 9조합 | 센서 없이 회전 유지, 90/180도 미달·도달·초과, Tick과 완료 분리 |
| Q3, 새 회전 계약 | Ports.Q3NewTurnResetsProgressAndMaintainingPreservesIt | 같은 방향 재시작도 이전 완료 폐기, 유지 시 진행 보존 |
| Q3/Q5, 회전 후 재평가 | Controller.Q1ThroughQ8LifecycleWithFreshSnapshotAfterEachTurn | 완료 뒤 새 묶음, 180도 뒤 불필요한 추가 회전 없음, 기존 강화 취소 |
| Q5, 강화 3 Tick | Fsm.Q5BoostIgnoresDustUntilThreeElapsedTicks, Q5ExpiryReentersBoostAtCurrentTickWithoutOneTickDelay, Q5NearMaximumTickDoesNotOverflow | 경과 0/1/2/3, 같은 Tick, Tick 점프, UINT64_MAX 경계, 먼지 재감지 |
| Q6, 출력 계약 | Ports.Q4Q6OnlyFinalPlanAndRequiredOutputOrder | Off 먼저 출력, Normal/Boost 전진 후 청소, 세 청소 enum 의미 보존 |
| Q7, 초기/반복 | ControllerInitial.Q7StartsWithNormalCleaningWhenNoFrontObstacleOrDust, Controller 통합 테스트, Main.Q7RepeatsControllerWithoutInventingTickOrExitPolicy | 첫 출력 전 센서 평가, 반복 자체로 Tick 증가하지 않음 |
| Q8, 입력 묶음 | Sensors.Q8AllSixteenSnapshotsRemainAtomic | 16조합 및 묶음당 취득 1회 |

## TDD와 재현

RED/GREEN 로그는 evidence/에 보존했다. 센서 RED 8실패 → 9통과, FSM 신규 11실패 → 전체 21통과, 내부 포트/Controller 신규 13실패 → 전체 34통과, Main 1실패 → 전체 35통과다. 실패 테스트 실행을 확인한 후 해당 생산 스텁을 구현했다. 함수 책임과 공통 Normal 재평가를 검토하고, 완료 비교를 명시적 if로 정리한 뒤 전체 회귀를 수행했다. 최종 검토에서 Q7의 초기 무장애물·무먼지 Normal 출력을 추가 검증하여 최종 36개가 통과했다.

```sh
cmake -S . -B build \
  -DCMAKE_C_COMPILER=/opt/homebrew/bin/gcc-16 \
  -DCMAKE_CXX_COMPILER=/opt/homebrew/bin/g++-16 \
  -DRVC_GTEST_ROOT=/opt/homebrew/opt/googletest
cmake --build build -j 4
ctest --test-dir build --output-on-failure
python3 tools/test_coverage.py
python3 tools/coverage.py --gcov /opt/homebrew/bin/gcov-16
python3 tools/validate_implementation.py
python3 SA/validation/validate_sa.py
python3 SD/validation/validate_sd.py
```

coverage.py는 해당 build/CMakeFiles 아래 gcda만 지우고 모든 CTest를 새로 실행한다. CTest는 케이스별 새 프로세스를 사용하여 Controller 정적 상태를 분리한다. Main은 동일 C 소스를 진입점 심볼만 바꾸어 테스트하며, 내부 대역이 3주기 후 테스트로 복귀한다. 제품에는 종료/리셋 API를 추가하지 않았다.

## 한계

실제 HW 각도 측정·모터·흡입·물걸레 동작과 웹 기반 시스템 테스트는 실행하지 않았다. 내부 대역의 생명주기 계약 검증은 물리 HW의 완료를 증명하지 않는다. 제공하는 제품 빌드는 정적 controller 라이브러리와 main object이며, 실행 환경 연결에는 내부 backend가 필요하다. 시스템 테스트는 별도 단계 승인 후 실제 C 제어기를 연결한 웹 시뮬레이터에서 수행해야 한다. 자체 AST/추적 도구는 이 소스 형태에 대한 검토 가능한 증거 도구이며 인증된 도구라는 주장은 하지 않는다.

최종 정적 확인: SA 137/137, SD 102/102, 구현 14개 모듈의 직접 호출 집합 일치. 측정 도구의 독립성 쌍 선택 테스트도 8/8 통과했다. 정적 확인은 동작 테스트와 별도이며 Mermaid 렌더링은 수행하지 않았다.
