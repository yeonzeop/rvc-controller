# Structure Chart

작성일: 2026-11-15. 기존 승인: 2026-11-16. 현재는 2026-11-27 사용자 요청으로 Current Tick을 동기화한 개정본이며 재구현 전 검토 기준이다.
설계 기준: 승인된 SA와 Q1–Q8, 먼저 수행한 [Transform Analysis](transform_analysis.md).

## 1. Objective

C11/GCC로 구현할 함수 호출 계층과 계약을 정의한다. 아래 이름은 실제 구현 함수의 책임 단위다. 이 문서는 인터페이스 명세이며 구현 소스나 단위 테스트는 포함하지 않는다. Main은 C `main()`에 대응한다.

## 2. Notation

- 사각형: 모듈/함수. 이중 사각형: 부작용 없는 재사용 가능 함수(외부 라이브러리 의존성 아님).
- 실선 `CALL`: 호출자 → 피호출자. `repeat`, `if`는 반복·조건부 호출을 명시한다.
- D: 데이터 정보, C: 제어 정보. 함수 인수·반환은 아래 인터페이스 표와 별도 정보 교환 도식으로 구분한다.
- Mermaid의 점선은 데이터·제어 모두에 쓰되 레이블 `D:`/`C:`로 명확히 구분한다. 점선은 함수 호출이 아니다.

## 3. Module Hierarchy

```mermaid
flowchart TB
    Main["Main / main"]
    Controller["Controller / rvc_controller_cycle"]
    ReadProgress["ReadProgress / rvc_read_progress"]
    ReadSensors["ReadSensors / rvc_read_sensors"]
    AcquireSnapshot["AcquireSnapshot / rvc_acquire_snapshot"]
    InterpretObstacle[["InterpretObstacle / rvc_interpret_obstacle"]]
    InterpretDust[["InterpretDust / rvc_interpret_dust"]]
    EvaluateSituation[["EvaluateSituation / rvc_evaluate_situation"]]
    AdvanceFSM["AdvanceFSM / rvc_advance_fsm"]
    SelectTurn[["SelectTurn / rvc_select_turn"]]
    SplitPlan[["SplitPlan / rvc_split_plan"]]
    WriteOutputs["WriteOutputs / rvc_write_outputs"]
    SendDirection["SendDirection / rvc_send_direction"]
    SendClean["SendClean / rvc_send_clean"]
    Main -->|CALL repeat: evaluation cycle| Controller
    Controller -->|CALL 1: each cycle| ReadProgress
    Controller -->|CALL 2 if: not Turning or complete| ReadSensors
    ReadSensors -->|CALL 2a: once per snapshot| AcquireSnapshot
    ReadSensors -->|CALL 2b: same snapshot| InterpretObstacle
    ReadSensors -->|CALL 2c: same snapshot| InterpretDust
    Controller -->|CALL 3 if: snapshot acquired| EvaluateSituation
    Controller -->|CALL 4: each cycle| AdvanceFSM
    AdvanceFSM -->|CALL if: new avoidance starts| SelectTurn
    Controller -->|CALL 5: final plan only| SplitPlan
    Controller -->|CALL 6: each cycle| WriteOutputs
    WriteOutputs -->|CALL if Off: first; otherwise second| SendClean
    WriteOutputs -->|CALL if Off: second; otherwise first| SendDirection
```

Main은 자동 청소 실행 중 평가를 반복한다. 반복 호출 자체가 Tick 증가를 뜻하지 않는다. 평가 시각은 ReadProgress의 논리 시간으로 판단한다. 사용자 시작·정지 UI나 종료 정책은 추가하지 않는다.

정보 교환 예시(호출 관계는 위 도식이 유일한 기준):

```mermaid
flowchart TB
    RP["ReadProgress"]
    RS["ReadSensors"]
    C["Controller"]
    ES["EvaluateSituation"]
    AF["AdvanceFSM"]
    SP["SplitPlan"]
    WO["WriteOutputs"]
    RP -.->|D: Current Tick = Progress.now_tick; C: turn_complete| C
    RS -.->|D: SensorData return| C
    C -.->|D: Obstacle Status argument| ES
    ES -.->|D: Obstacle Situation return| C
    C -.->|D: Evaluation and Current Tick; C: turn_complete and context| AF
    AF -.->|C: Decision return| C
    C -.->|C: Action Plan argument| SP
    SP -.->|C: Intents return| C
    C -.->|C: Intents and begin_turn| WO
```

## 4. Module Descriptions

| Module | Responsibility | Called Modules |
|---|---|---|
| Main | C 진입점 및 평가 반복. 정책·센서값·상태에 직접 접근하지 않음 | Controller |
| Controller | 초기 Normal 설정, 비공개 상태 소유, 호출 순서 및 최종 출력 조정 | ReadProgress, ReadSensors, EvaluateSituation, AdvanceFSM, SplitPlan, WriteOutputs |
| ReadProgress | 외부 Current Tick 취득 및 내부 TurnComplete 조건 전달. 완료 판정의 구체적 방법은 미정 | 없음 |
| ReadSensors | 동일 묶음 수집과 두 입력 해석 결과 결합 | AcquireSnapshot, InterpretObstacle, InterpretDust |
| AcquireSnapshot | 네 Boolean을 하나의 일관된 값 객체로 취득하는 추상 입력 경계 | 없음 |
| InterpretObstacle | snapshot의 front/left/right 의미 해석 | 없음 |
| InterpretDust | 같은 snapshot의 dust 의미 해석; 강화 정책은 적용하지 않음 | 없음 |
| EvaluateSituation | general_obstacle=front, all_blocked=front AND left AND right 계산 | 없음 |
| AdvanceFSM | 승인 FSM 전이, 3 Tick 기간, 새 회전 여부 및 Action Plan 결정 | SelectTurn |
| SelectTurn | 장애물 회피 시 좌/우/180도 선택. 상태나 출력 부작용 없음 | 없음 |
| SplitPlan | Action Plan을 Motion Intent 및 Cleaning Intent로 분리 | 없음 |
| WriteOutputs | 최종 의도만 정해진 순서로 전달. 정책 재평가 없음 | SendClean, SendDirection |
| SendDirection | 전진/회전 추상 명령 전달. 회전 시작과 진행 유지 구분 | 없음 |
| SendClean | 흡입·물걸레의 정상/중단/강화 의미를 추상 출력에 전달 | 없음 |

AcquireSnapshot, SendDirection, SendClean은 HW 상세를 숨기는 말단 포트 함수다. ReadProgress는 Current Tick의 외부 취득과 내부 TurnComplete 조건 전달을 담당하는 보조 함수이며, 회전 완료를 받는 외부 포트가 아니다. 시스템 테스트에서는 같은 계약을 simulator에 연결할 수 있다. 포트 안의 물리 드라이버는 R6에 따라 이 설계의 호출 계층/구현 범위 밖이다. 포트가 다른 업무 모듈을 호출하는 우회 경로는 없다.

## 5. Module Interfaces

### 데이터 및 제어 타입 계약

| 타입 | 필드/의미 | 소유·수명 |
|---|---|---|
| SensorSnapshot | front, left, right, dust: C11 bool | AcquireSnapshot이 반환하는 한 묶음 값. 읽는 동안 변경되지 않음 |
| ObstacleStatus | front, left, right: bool | SensorSnapshot의 세 값 |
| SensorData | obstacles: ObstacleStatus, dust: bool | 같은 묶음의 해석 결과 |
| ObstacleSituation | front, left, right, general_obstacle, all_blocked: bool | SA의 Obstacle Situation과 동일 |
| Evaluation | situation: ObstacleSituation, dust: bool | 한 평가 호출의 입력. 회전 완료 전에는 없음 |
| Direction | Forward, Left, Right, TurnAround | Left/Right=제자리 90도, TurnAround=제자리 180도. 후방 이동 값 없음 |
| CleanMode | Normal, Off, Boost | Normal=흡입 정상+물걸레 켬, Off=둘 다 끔, Boost=흡입 강화+물걸레 정상 |
| ActionPlan | motion: Direction, cleaning: CleanMode | SA의 Action Plan 그대로 |
| Intents | motion: Direction, cleaning: CleanMode | SplitPlan의 두 출력 묶음 |
| Progress | now_tick: uint64_t, turn_complete: bool | now_tick은 외부 Current Tick 데이터, turn_complete는 내부 TurnComplete 제어 정보이며 외부 입력 필드가 아님. 호출 횟수가 아님 |
| Decision | plan: ActionPlan, begin_turn: bool | begin_turn은 새 회전 호출을 구분하는 SD 내부 제어 정보 |
| ControllerContext | state: Normal/Boost/Turning, active_direction, boost_started_tick | Controller 내부 전용. 다른 입출력 모듈에는 공개하지 않음 |

Direction, CleanMode, FSM 상태는 각각 다른 enum 타입으로 구분한다. enum의 숫자 인코딩은 동작 의미가 아니므로 구현 시 일관되게 정의한다. 센서는 `<stdbool.h>`, 논리 시각은 `<stdint.h>`의 C11 타입을 사용하도록 설계한다. uint64_t tick은 운영 구간 내 wrap 없이 비감소하는 포트 계약으로 두고, 초 단위 주기는 정하지 않는다.

Progress.now_tick은 SA의 외부 데이터 흐름 Current Tick을 C11 uint64_t로 구체화한 것이다. ReadProgress → Controller → AdvanceFSM 경로에서 동일한 값으로 전달한다. Progress.turn_complete는 내부 TurnComplete 조건의 모듈 간 전달 값이다. 외부 API/센서/시뮬레이터 입력으로 받지 않으며 외부 Current Tick과 구분한다. 내부 판정 방법은 아직 미정이므로 이 필드의 존재가 완료 알고리즘의 확정을 뜻하지 않는다. begin_turn은 SA의 “새 회전 시작”과 “회전 계속”의 구분을 보존하며 ActionPlan의 방향 값에 새로운 기능을 추가하지 않는다.

### 호출별 인터페이스

표의 `&`는 호출 동안 유효한 비-null 포인터, `const`는 읽기 전용을 뜻한다. optional만 null을 허용한다. 반환값은 값으로 전달하고 동적 할당은 요구하지 않는다. 구현 시 아래 시그니처 계약을 C11 선언으로 구체화한다.

| Caller | Callee | Input Data | Output Data | Control Information |
|---|---|---|---|---|
| 실행 환경 | Main | 없음 (`int main(void)`) | C 진입점 반환형 int; 업무 종료 동작 미정의 | 자동 청소 실행 루프 |
| Main | Controller | 없음 (`void rvc_controller_cycle(void)`) | void; 최종 출력 전달 부작용 | 최초 호출에서 Normal 초기화; 이후 context 보존 |
| Controller | ReadProgress | turning: bool, active_direction: Direction | Progress; now_tick = Current Tick (Data) | turning=false이면 내부 turn_complete 무시. 현재 진행 중인 회전만 완료 판정; 외부 완료 입력 없음 |
| Controller | ReadSensors | 없음 | SensorData | Turning 완료 전에는 호출하지 않음 |
| ReadSensors | AcquireSnapshot | 없음 | SensorSnapshot | 한 번에 묶음 취득; 값을 각각 다른 시각에 재독출하지 않음 |
| ReadSensors | InterpretObstacle | const SensorSnapshot& | ObstacleStatus | 없음 |
| ReadSensors | InterpretDust | const SensorSnapshot& | bool (Dust Status) | 없음 |
| Controller | EvaluateSituation | const ObstacleStatus& | ObstacleSituation | 없음 |
| Controller | AdvanceFSM | ControllerContext&, optional const Evaluation&, const Progress& | Decision | 유일한 FSM 상태 갱신 함수; 초기 context 설정은 Controller |
| AdvanceFSM | SelectTurn | left: bool, right: bool | Direction | front=true인 새 회피에서만 호출 |
| Controller | SplitPlan | const ActionPlan& | Intents | 상태 변경 없음 |
| Controller | WriteOutputs | const Intents&, begin_turn: bool | void | Off 여부에 따른 출력 순서 |
| WriteOutputs | SendClean | CleanMode | void; 외부 Clean 전달 | Boost도 물걸레는 정상 |
| WriteOutputs | SendDirection | Direction, begin_turn: bool | void; 외부 Direction 전달 | 새 회전 시작 또는 현재 회전 계속; Forward이면 begin_turn=false |

입력 센서 오류·통신 실패·HW 예외는 승인 요구사항에 없는 동작이므로 임의 오류 모드를 추가하지 않는다. 포트는 계약에 맞는 유효 입력을 제공한다. 향후 실제 HW 통합 시 실패 처리 요구사항이 필요하면 별도 변경으로 다룬다.

## 6. SA-to-SD Traceability

| SA Process ID | SA Process Name | SD Module | Design Rationale |
|---|---|---|---|
| 0 | RVC 자동 청소 제어 | Main, Controller | 시스템 실행 및 전체 조정 |
| 1 | 센서 정보 해석 | ReadSensors, AcquireSnapshot | 묶음 취득 및 해석 조정 |
| 1.1 | 장애물 입력 해석 | InterpretObstacle | 세 방향 Boolean 의미 보존 |
| 1.2 | 먼지 입력 해석 | InterpretDust | 같은 묶음의 dust 해석 |
| 2 | 자동 청소 동작 결정 | Controller, EvaluateSituation, AdvanceFSM | 상황 판단 및 정책 실행 조정 |
| 2.1 | 장애물 상황 평가 | EvaluateSituation | front 및 all_blocked 계산 |
| 2.2 | 동작 계획 수립 | Controller, AdvanceFSM, SplitPlan | 정책 결정과 의도 분리 조정 |
| 2.2.1 | Controller | Controller, AdvanceFSM, SelectTurn, ReadProgress | FSM 상태·방향 선택·Current Tick 취득 및 경과 계산·회전 완료 조건 |
| 2.2.2 | 동작 계획 분리 | SplitPlan | 중앙 변환 후 무상태 출력 변환 |
| 3 | 구동 명령 출력 | WriteOutputs | 출력 호출 순서 조정 |
| 3.1 | 이동 명령 전달 | SendDirection | 추상 이동 명령 전달 |
| 3.2 | 청소 명령 전달 | SendClean | 추상 청소 명령 전달 |

모든 모듈이 SA 책임에 대응한다. Main/Controller는 상위 프로세스의 실행 계층을 구현하므로 SA 분해와 함수 호출 트리가 문자 그대로 같을 필요는 없다. 특히 1 → 2 → 3이라는 DFD 흐름을 Input → Decision → Output의 직접 호출 사슬로 복사하지 않았다.

## 7. 실행 순서 및 FSM 계약

### 평가 주기

1. Controller는 최초 호출에 context를 Normal로 설정한다. 초기 출력은 아직 보내지 않는다.
2. ReadProgress로 외부 Current Tick을 Progress.now_tick에 취득하고 진행 중인 회전의 내부 TurnComplete 조건을 전달받는다. 외부 완료 신호를 읽는 단계가 아니다. 처음 또는 Normal/Boost에서는 완료 조건을 무시한다.
3. Turning이고 미완료면 센서 수집·상황 평가를 건너뛴다. 그 밖에는 ReadSensors를 한 번 호출해 최신 묶음을 얻고 EvaluateSituation을 호출한다. 완료 판단 뒤에 새 snapshot을 얻으므로 회전 시작 당시 값을 재사용하지 않는다.
4. AdvanceFSM으로 최종 Decision을 만든다. Turning 미완료에서만 Evaluation=null이 허용된다. 다른 경우 유효한 Evaluation이 필수다.
5. SplitPlan을 호출한 뒤 WriteOutputs에 Intents와 begin_turn을 전달한다.
6. 다음 평가 주기에 반복한다. 한 번의 평가 내 Normal 복귀 후 먼지 재평가는 같은 묶음으로 수행하며 시간을 다시 증가시키거나 snapshot을 다시 얻지 않는다.

### AdvanceFSM 상태별 계약

| 현재 상태/조건 | 결과 및 상태 변경 | SelectTurn 호출 |
|---|---|---|
| Turning, 완료 전 | 상태/방향 유지, Off, begin_turn=false; 센서 무시 | 없음 |
| Turning, 완료 후 front=true | Off, 새 방향과 목표 각도, Turning, begin_turn=true | 1회 |
| Turning, 완료 후 front=false | Normal로 복귀 후 아래 Normal 규칙을 같은 묶음으로 적용 | 없음 |
| Normal 또는 Boost, front=true | 강화 구간 종료, Off, Turning, begin_turn=true | 1회 |
| Boost, front=false, now_tick-start < 3 | Forward/Boost 유지; dust 무시 | 없음 |
| Boost, front=false, now_tick-start >= 3 | Normal로 복귀 후 아래 Normal 규칙 적용 | 없음 |
| Normal, front=false, dust=true | Boost 진입, boost_started_tick=now_tick, Forward/Boost | 없음 |
| Normal, front=false, dust=false | Normal 유지, Forward/Normal | 없음 |

SelectTurn: left=false/right=true이면 Left; left=true/right=true이면 TurnAround; 나머지 두 조합은 Right. 이 함수는 front=true일 때만 호출한다.

Normal 복귀 재평가는 AdvanceFSM 내부의 유한한 순서 처리이며 재귀 호출이 아니다. Boost 만료 → Normal → 새 Boost가 한 평가에서 일어나도 새 시작 시각은 now_tick이고 같은 평가에서 다시 만료를 검사하지 않는다. 먼지가 계속 있어도 무한 내부 루프가 생기지 않는다.

### 출력 순서 및 회전 생명주기

- cleaning=Off이면 SendClean(Off) → SendDirection 순서로 호출하여 청소·물걸레를 중단한 뒤 회전을 시작/유지한다.
- cleaning=Normal/Boost이면 SendDirection(Forward,false) → SendClean 순서로 최종 전진·청소 의도를 전달한다. 앞이 막혔던 중간 Normal 상태를 출력하지 않는다.
- begin_turn=true인 회전 명령은 현재 완료 표시를 소비/해제하고 새 90도/180도 동작을 시작한다. 같은 Direction으로 다시 회전해도 새 동작으로 구분된다.
- begin_turn=false인 회전 명령은 기존 회전을 유지하며 각도 누적이나 완료 상태를 초기화하지 않는다. 이를 통해 반복 평가가 회전을 끝없이 재시작하는 문제를 막는다.
- ReadProgress의 turn_complete는 현재 회전과 대응해야 한다. 이전 동작의 완료 표시를 다음 회전의 완료로 재사용하지 않는 것은 내부 회전 생명주기 계약이다. 물리 검출 방식은 정하지 않는다.
- 180도 회전 후에는 전방을 재평가한다. 추가 90도 회전은 새 장애물 조건이 성립할 때만 시작한다.

## 8. Design Validation

- 정보 은닉: FSM context는 Controller/AdvanceFSM 내부 전용이며 입력·출력 모듈에 공유하지 않는다. 센서 묶음과 ActionPlan은 불변 값 계약으로 전달한다.
- 응집도: 센서 해석, 상황 평가, 상태 전이, 명령 분리, 출력 전달의 책임을 구별했다. 상위 2/2.2를 위한 단순 중계 함수를 만들지 않았다.
- 결합도: 호출자·피호출자 관계는 위 트리와 같으며 형제 모듈 간 직접 호출, 출력→정책 역호출, 전역 상태 버스가 없다.
- 재사용: InterpretObstacle, InterpretDust, EvaluateSituation, SelectTurn, SplitPlan은 입력→출력 순수 함수로 설계했다. 별도 서드파티 라이브러리는 요구하지 않는다.
- 구현 한계: 실제 HW 제어, Tick의 초 단위 주기, 회전의 물리적 완료 보장은 범위 밖이다. 시뮬레이터는 같은 포트 계약을 충족해야 하며 회전 시간을 임의 고정한 요구사항으로 바꾸면 안 된다.
- 실행한 정적 점검과 한계는 [검토 보고서](review_report.md)에 기록한다. SD 승인 전 TDD/구현은 시작하지 않는다.


## 9. Current Tick 추적성 — 2026-11-27

| SA 경계/흐름 | SD 취득 및 전달 | 소비/내부 상태 |
|---|---|---|
| Clock → Current Tick → 0 / 2 / 2.2 / 2.2.1 | ReadProgress 반환 Progress.now_tick → Controller → AdvanceFSM 인수 | Boost 진입 시 boost_started_tick 저장; now_tick - boost_started_tick >= 3 판단 |

Current Tick은 Boolean 센서 묶음에 추가되는 다섯 번째 센서가 아니다. 같은 평가 안에서 시각을 재취득하거나 증가시키지 않는다. 동일 Tick의 반복 호출은 경과를 늘리지 않으며 Tick 값이 건너뛰어도 차이가 3 이상이면 만료 조건을 만족한다. 장애물 우선순위와 회피 시 기존 강화 취소는 유지한다. 14개 모듈과 호출 계층은 변경하지 않는다.

## 10. 재구현 준비 기준 — 2026-12-06

이번 보완은 TurnComplete의 내부 조건 분류를 명확히 한다. 14개 모듈의 호출 계층과 Progress의 모듈 간 전달 형태는 유지하며 외부 완료 입력은 추가하지 않는다. ReadProgress의 내부 완료 판정 방법 및 검증 가능한 내부 테스트 경계는 구현 전에 구체화하고 검토해야 한다. 90도/180도 회전에 필요한 Tick 수는 확정하지 않는다.

향후 구현은 Statement >= 90%, Branch >= 90%, MC/DC >= 90%를 각각 충족해야 한다. 측정 방법·범위와 결정별 근거/관찰/이유/검증 기록은 [재구현 준비 기록](../docs/reimplementation_preparation.md)을 따른다. 이번 요청은 문서 정리만 허용하며 과거 승인을 재구현 착수 승인으로 간주하지 않는다.


## 내부 회전 실행 계약 확정 — 2026-12-07

신규 SD 기반 구현 요청과 외부 완료 입력·고정 회전 시간 금지에 대한 사용자 후속 지시를 적용한다. 기존 미정 표기는 이전 검토 이력이며 아래 계약으로 구체화한다.

- TurnComplete는 현재 내부 회전 실행부의 `executed_degrees >= target_degrees`다. Left/Right 목표는 90°, TurnAround 목표는 180°다. 진행량은 현재 동작에 대해 실제 실행된 유한한 비음수 각도이며 시간이나 호출 횟수로 추정하지 않는다.
- SendDirection은 새 회전일 때 내부 실행부의 start_turn(direction, target_degrees)를 호출한다. 실행부는 새 동작의 진행량을 0으로 초기화한다. 유지 명령은 maintain(direction)으로 전달하고 진행량을 초기화하지 않는다. Forward에는 새 회전 시작을 적용하지 않는다.
- ReadProgress는 Turning일 때만 내부 실행부의 executed_degrees를 조회하여 현재 방향의 목표와 비교한다. 외부 Clock의 Current Tick은 별도로 취득하고 강화 기간에만 사용한다.
- 실행부의 물리 각도 획득과 모터 제어는 R6의 HW 제외 범위다. 내부 링크 계약은 `src/platform_internal.h`에 두며 공개 컨트롤러 헤더, 외부 센서 묶음, 시뮬레이터 입력에는 노출하지 않는다. 반환 bool 완료 포트를 만들지 않는다.
- 단위 테스트는 실행부 내부 대역으로 목표 미달/도달/초과, 재시작의 이전 진행량 폐기, 유지 시 진행량 보존을 검증한다. 대역은 HW 동작의 검증 증거가 아니다. HW backend가 없는 실행 파일을 정상 동작 제품으로 제시하지 않는다.
- 14개 업무 모듈과 그 호출 관계는 유지한다. 기존에 범위 밖으로 둔 말단 포트 내부의 Clock/snapshot/구동 경계를 링크 가능한 내부 함수로 명명한다. 형제 업무 모듈을 우회 호출하지 않는다.
