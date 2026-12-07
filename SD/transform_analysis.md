# Transform Analysis

작성일: 2026-11-15. 2026-11-16 승인본에 2026-11-27 사용자 요청으로 Current Tick을 반영한 개정본이다. SA 승인 근거: [SA 검토 보고서](../SA/review_report.md). 사용자가 갱신 SA 승인 및 SD 진행 질문에 “네.”로 응답했다.

## 1. Objective

승인된 [Event List](../SA/event_list.md), [Context](../SA/context_diagram.md), [DFD 0](../SA/DFD/dfd_level_0.md), [DFD 1](../SA/DFD/dfd_level_1.md), [DFD 2](../SA/DFD/dfd_level_2.md), [DFD 3](../SA/DFD/dfd_level_3.md), [FSM](../SA/DFD/dfd_level_4_fsm.md), [사전](../SA/data_dictionary.md), [프로세스 명세](../SA/process_specification.md), [Q1–Q8](../SA/requirements_clarifications.md)를 기준으로 입력·정책·출력 책임을 구분한다. 이 분석을 먼저 작성한 뒤 [Structure Chart](structure_chart.md)를 도출했다.

Level 3에서 분해한 2.2뿐 아니라 Level 2의 말단 1.1, 1.2, 2.1, 3.1, 3.2도 포함한다. DFD의 흐름 방향은 호출 관계를 뜻하지 않는다.

## 2. Transform Regions

### Afferent Flow (Input)

| Process ID | Process Name | Input | Output |
|---|---|---|---|
| 1 | 센서 정보 해석 | 네 Sensor Input | Obstacle Status, Dust Status |
| 1.1 | 장애물 입력 해석 | Front Sensor Input, Left Sensor Input, Right Sensor Input | Obstacle Status |
| 1.2 | 먼지 입력 해석 | Dust Sensor Input | Dust Status |

Current Tick 취득은 2/2.2/2.2.1에 도달하는 별도 외부 입력 경계이며 ReadProgress로 매핑한다. 별도의 SA 센서 해석 프로세스를 만들지 않는다.

입력 경계에서 동일 시점의 네 Boolean을 하나의 snapshot으로 수집하고 의미 해석한다. 센서 읽기와 해석은 청소 정책을 결정하지 않는다. 동일 snapshot을 두 말단 함수에 전달하여 Q8의 묶음 평가를 보존한다.

### Central Transformation (Process)

| Process ID | Process Name | Input | Output |
|---|---|---|---|
| 2 | 자동 청소 동작 결정 | Obstacle Status, Dust Status, Current Tick | Motion Intent, Cleaning Intent |
| 2.1 | 장애물 상황 평가 | Obstacle Status | Obstacle Situation |
| 2.2 | 동작 계획 수립 | Obstacle Situation, Dust Status, Current Tick | Motion Intent, Cleaning Intent |
| 2.2.1 | Controller | Obstacle Situation, Dust Status, Current Tick; 내부 TurnComplete 조건(경계 입력 아님) | Action Plan |

2.1은 감지값을 회피 판단 조건으로 바꾸므로 중앙 변환에 속한다. 2.2.1은 Normal/Boost/Turning 상태와 3 Tick 기간, 회전 목표를 소유한다. 상위 2와 2.2는 기능 집합이며 별도의 무의미한 중계 함수를 강제하지 않는다.

### Efferent Flow (Output)

| Process ID | Process Name | Input | Output |
|---|---|---|---|
| 2.2.2 | 동작 계획 분리 | Action Plan | Motion Intent, Cleaning Intent |
| 3 | 구동 명령 출력 | Motion Intent, Cleaning Intent | Direction, Clean |
| 3.1 | 이동 명령 전달 | Motion Intent | Direction |
| 3.2 | 청소 명령 전달 | Cleaning Intent | Clean |

2.2.2는 정책이 결정된 계획을 출력 의도로 분리하는 무상태 변환이므로 Efferent에 둔다. DFD상 부모 2.2 내부에 있어도 변환 경계가 그 부모 내부를 가를 수 있다. 3.1/3.2는 HW 제어를 구현하지 않고 추상 명령을 전달한다.

## 3. Transform Boundaries

- Afferent → Central: `Obstacle Status`, `Dust Status` (Data). Q8의 동일 snapshot에서 파생된다. 1.1 → 2.1, 1.2 → 2.2.1의 의미 연결이다.
- Central → Efferent: `Action Plan` (Control). 2.2.1 → 2.2.2에서 정책이 완료되며 이후에는 상태 전이나 방향 재선택을 하지 않는다.
- Efferent 내부: `Motion Intent`, `Cleaning Intent` (Control), 최종 외부 출력 `Direction`, `Clean` (Control).
- Process 0은 세 영역 전체를 묶는 시스템 책임으로 Main/Controller의 실행 조정에 대응한다. 특정 변환 영역 하나에 배정하지 않는다.
- 외부 시간 제공부의 `Current Tick` (Data)은 입력 취득 포트 ReadProgress를 통해 중앙 변환에 전달된다. DFD에서는 0 → 2 → 2.2 → 2.2.1의 경계로 보존하며 센서 해석 프로세스 1을 거치지 않는다. 시간 취득은 Afferent 책임이고 경과 계산·만료 판단은 Central 책임이다. TurnComplete는 Central 내부 조건이다. ReadProgress가 전달하는 완료 정보는 외부 취득 흐름이 아니며 완료 센서나 외부 회신을 추가하지 않는다(2026-12-06 확인).

## 4. Transform Analysis Diagram

이 도식의 화살표는 **DFD 의미 흐름**이다. Structure Chart의 호출 화살표와 구별한다. 사각형은 영역 배치를 위한 표현이며 새로운 DFD가 아니다.

```mermaid
flowchart LR
    subgraph A["Afferent"]
        P11["1.1 장애물 입력 해석"]
        P12["1.2 먼지 입력 해석"]
        Clock["시간 제공부 · Current Tick 입력 경계"]
    end
    subgraph C["Central"]
        P21["2.1 장애물 상황 평가"]
        P221["2.2.1 Controller"]
    end
    subgraph E["Efferent"]
        P222["2.2.2 동작 계획 분리"]
        P31["3.1 이동 명령 전달"]
        P32["3.2 청소 명령 전달"]
    end
    Clock -->|Current Tick| P221
    P11 -->|Obstacle Status| P21
    P12 -->|Dust Status| P221
    P21 -->|Obstacle Situation| P221
    P221 -.->|Action Plan| P222
    P222 -.->|Motion Intent| P31
    P222 -.->|Cleaning Intent| P32
```

## 5. 설계 도출 및 제약

Main이 반복 실행을 담당하고 Controller를 호출한다. Controller가 입력 수집, 상황 판단, FSM 갱신, 계획 분리, 출력을 순서대로 호출한다. 입력 함수가 FSM 또는 출력 함수를 직접 호출하지 않는다. 정책 함수는 HW를 호출하지 않는다.

90도 및 180도 회전 완료는 목표 각도 달성을 뜻한다. 회전 시간을 1 Tick 등으로 가정하지 않는다. Tick의 실제 주기와 회전 HW 방식은 R6 범위 밖이다. 후방 이동, 180도 회전 후 무조건 추가 90도 회전, 충전·도킹·지도·사용자 조작은 도입하지 않는다. 180도 회전의 시계/반시계 방향도 강제하지 않는다.

## 6. 재구현 준비 보완 — 2026-12-06

ReadProgress는 외부 Current Tick 취득과 내부 TurnComplete 조건 전달을 구별하는 보조 함수다. 후자는 새 Afferent 경계가 아니다. 내부 완료 판정의 구체적 방법은 아직 정의되지 않았으며, 이 문서는 고정 회전 시간이나 완료 알고리즘을 확정하지 않는다. [재구현 준비 기록](../docs/reimplementation_preparation.md)의 미정 항목을 해결하고 개정 SA/SD 검토 및 구현 승인을 받은 뒤 TDD를 진행한다.


## 내부 회전 실행 계약 확정 — 2026-12-07

신규 SD 기반 구현 요청과 외부 완료 입력·고정 회전 시간 금지에 대한 사용자 후속 지시를 적용한다. 기존 미정 표기는 이전 검토 이력이며 아래 계약으로 구체화한다.

- TurnComplete는 현재 내부 회전 실행부의 `executed_degrees >= target_degrees`다. Left/Right 목표는 90°, TurnAround 목표는 180°다. 진행량은 현재 동작에 대해 실제 실행된 유한한 비음수 각도이며 시간이나 호출 횟수로 추정하지 않는다.
- SendDirection은 새 회전일 때 내부 실행부의 start_turn(direction, target_degrees)를 호출한다. 실행부는 새 동작의 진행량을 0으로 초기화한다. 유지 명령은 maintain(direction)으로 전달하고 진행량을 초기화하지 않는다. Forward에는 새 회전 시작을 적용하지 않는다.
- ReadProgress는 Turning일 때만 내부 실행부의 executed_degrees를 조회하여 현재 방향의 목표와 비교한다. 외부 Clock의 Current Tick은 별도로 취득하고 강화 기간에만 사용한다.
- 실행부의 물리 각도 획득과 모터 제어는 R6의 HW 제외 범위다. 내부 링크 계약은 `src/platform_internal.h`에 두며 공개 컨트롤러 헤더, 외부 센서 묶음, 시뮬레이터 입력에는 노출하지 않는다. 반환 bool 완료 포트를 만들지 않는다.
- 단위 테스트는 실행부 내부 대역으로 목표 미달/도달/초과, 재시작의 이전 진행량 폐기, 유지 시 진행량 보존을 검증한다. 대역은 HW 동작의 검증 증거가 아니다. HW backend가 없는 실행 파일을 정상 동작 제품으로 제시하지 않는다.
- 14개 업무 모듈과 그 호출 관계는 유지한다. 기존에 범위 밖으로 둔 말단 포트 내부의 Clock/snapshot/구동 경계를 링크 가능한 내부 함수로 명명한다. 형제 업무 모듈을 우회 호출하지 않는다.
