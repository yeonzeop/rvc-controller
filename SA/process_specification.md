# Process Specification

상태: 2026-11-15 승인본을 바탕으로 2026-11-27 사용자 요청에 따라 Current Tick 입력을 동기화했다. 개정본 검토 대상. Level 0–3의 프로세스를 단계별로 누적한다. Q 번호는 requirements_clarifications.md의 확정된 보완 요구사항이다. Level 4는 별도 프로세스 명세를 만들지 않는다.

## DFD Level 0

### 0 RVC 자동 청소 제어

#### Process Identification

| Field | Description |
|---|---|
| Process ID | 0 |
| Process Name | RVC 자동 청소 제어 |
| DFD Level | 0 |
| Parent Process | None |

#### Purpose

RVC 자동 청소 제어를 수행하여 부모 기능의 해당 책임을 충족한다.

#### Inputs

Front Sensor Input, Left Sensor Input, Right Sensor Input, Dust Sensor Input, Current Tick

#### Outputs

Direction, Clean

#### Trigger / Execution Condition

자동 청소 평가 주기에 Current Tick과 해당 상태에서 유효한 센서/회전 완료 조건을 평가한다. 회전 도중 센서 변화에 의한 전이는 하지 않는다.

#### Processing Logic

센서 묶음을 해석하고 전방 장애물 회피·3 Tick 흡입 강화를 판단하여 이동 및 청소 명령을 출력한다. 청소와 물걸레는 함께 시작·중단하며 강화는 흡입에만 적용한다. 기본 정상 청소에서 첫 센서 평가를 수행하고 장애물이 있으면 전진 출력 전에 회피한다. 원문 R4의 후방 이동은 Q3 추가 확인에 따라 180도 제자리 회전으로 대체한다. Current Tick을 현재 시각으로 사용한다. Boost 진입 시 boost_started_tick := Current Tick을 저장하고, Boost에서 elapsed := Current Tick - boost_started_tick으로 경과를 계산한다. elapsed >= 3이면 강화 만료 조건이며 장애물이 우선한다. 평가 호출 횟수로 Tick을 증가시키지 않는다.

Data Store 상호작용: 없음.

#### Relevant Requirements

R1–R7

## DFD Level 1

### 1 센서 정보 해석

#### Process Identification

| Field | Description |
|---|---|
| Process ID | 1 |
| Process Name | 센서 정보 해석 |
| DFD Level | 1 |
| Parent Process | 0 |

#### Purpose

센서 정보 해석를 수행하여 부모 기능의 해당 책임을 충족한다.

#### Inputs

Front Sensor Input, Left Sensor Input, Right Sensor Input, Dust Sensor Input

#### Outputs

Obstacle Status, Dust Status

#### Trigger / Execution Condition

동일 센서 묶음이 제공될 때. Controller는 회전 중 이 입력으로 전이하지 않는다.

#### Processing Logic

네 Boolean 센서 입력을 같은 묶음으로 해석하여 Obstacle Status와 Dust Status를 만든다. 두 출력은 같은 평가 묶음의 구성 요소로서 함께 소비한다. HW 샘플링·필터·오류 정책은 범위 밖이다.

Data Store 상호작용: 없음.

#### Relevant Requirements

R3–R6

### 2 자동 청소 동작 결정

#### Process Identification

| Field | Description |
|---|---|
| Process ID | 2 |
| Process Name | 자동 청소 동작 결정 |
| DFD Level | 1 |
| Parent Process | 0 |

#### Purpose

자동 청소 동작 결정를 수행하여 부모 기능의 해당 책임을 충족한다.

#### Inputs

Obstacle Status, Dust Status, Current Tick

#### Outputs

Motion Intent, Cleaning Intent

#### Trigger / Execution Condition

자동 청소 평가 주기에 Current Tick과 해당 상태에서 유효한 센서/회전 완료 조건을 평가한다. 회전 도중 센서 변화에 의한 전이는 하지 않는다.

#### Processing Logic

전방 장애물이 있으면 청소를 중단하고 방향 선택 규칙에 따라 회전한다. 전방이 비면 정상 청소하며 전진하고, 정상 모드에서 먼지를 감지하면 3 Tick 동안 흡입을 강화한다. 회전 중에는 센서로 전이하지 않는다. 완료 후 새 센서 묶음으로 장애물을 먼저 재확인한다. 우선순위는 장애물 > 강화 만료 = 회전 완료 > 먼지다. 자세한 상태 전이는 2.2.1 FSM을 따른다. Current Tick을 현재 시각으로 사용한다. Boost 진입 시 boost_started_tick := Current Tick을 저장하고, Boost에서 elapsed := Current Tick - boost_started_tick으로 경과를 계산한다. elapsed >= 3이면 강화 만료 조건이며 장애물이 우선한다. 평가 호출 횟수로 Tick을 증가시키지 않는다.

Data Store 상호작용: 없음.

#### Relevant Requirements

R1–R5

### 3 구동 명령 출력

#### Process Identification

| Field | Description |
|---|---|
| Process ID | 3 |
| Process Name | 구동 명령 출력 |
| DFD Level | 1 |
| Parent Process | 0 |

#### Purpose

구동 명령 출력를 수행하여 부모 기능의 해당 책임을 충족한다.

#### Inputs

Motion Intent, Cleaning Intent

#### Outputs

Direction, Clean

#### Trigger / Execution Condition

이동 또는 청소 의도 제공 시

#### Processing Logic

이동·청소 의도를 Direction·Clean으로 전달한다. Left/Right는 90도, TurnAround는 제자리 180도 회전이다. Normal/Off는 흡입과 물걸레를 함께 켜고 끄며 Boost는 흡입만 강화한다. HW 신호 변환은 범위 밖이다.

Data Store 상호작용: 없음.

#### Relevant Requirements

R1–R7

## DFD Level 2

### 1.1 장애물 입력 해석

#### Process Identification

| Field | Description |
|---|---|
| Process ID | 1.1 |
| Process Name | 장애물 입력 해석 |
| DFD Level | 2 |
| Parent Process | 1 |

#### Purpose

장애물 입력 해석를 수행하여 부모 기능의 해당 책임을 충족한다.

#### Inputs

Front Sensor Input, Left Sensor Input, Right Sensor Input

#### Outputs

Obstacle Status

#### Trigger / Execution Condition

동일 센서 묶음이 제공될 때. Controller는 회전 중 이 입력으로 전이하지 않는다.

#### Processing Logic

같은 센서 묶음의 Front Sensor Input, Left Sensor Input, Right Sensor Input Boolean 값을 각각 front, left, right에 대응한다. 같은 묶음의 1.2 결과와 함께 평가하도록 의미를 보존한다.

Data Store 상호작용: 없음.

#### Relevant Requirements

R3, R4, R6

### 1.2 먼지 입력 해석

#### Process Identification

| Field | Description |
|---|---|
| Process ID | 1.2 |
| Process Name | 먼지 입력 해석 |
| DFD Level | 2 |
| Parent Process | 1 |

#### Purpose

먼지 입력 해석를 수행하여 부모 기능의 해당 책임을 충족한다.

#### Inputs

Dust Sensor Input

#### Outputs

Dust Status

#### Trigger / Execution Condition

동일 센서 묶음이 제공될 때. Controller는 회전 중 이 입력으로 전이하지 않는다.

#### Processing Logic

동일 센서 묶음의 Dust Sensor Input Boolean을 Dust Status로 전달한다. 여기서는 강화/회전 상태에 따라 값을 필터링하지 않는다. 감지에 따른 상태 전이 허용 여부는 Controller에서 판단한다.

Data Store 상호작용: 없음.

#### Relevant Requirements

R5, R6

### 2.1 장애물 상황 평가

#### Process Identification

| Field | Description |
|---|---|
| Process ID | 2.1 |
| Process Name | 장애물 상황 평가 |
| DFD Level | 2 |
| Parent Process | 2 |

#### Purpose

장애물 상황 평가를 수행하여 부모 기능의 해당 책임을 충족한다.

#### Inputs

Obstacle Status

#### Outputs

Obstacle Situation

#### Trigger / Execution Condition

동일 센서 묶음이 제공될 때. Controller는 회전 중 이 입력으로 전이하지 않는다.

#### Processing Logic

general_obstacle := front. all_blocked := front AND left AND right. 세 방향 Boolean을 Obstacle Situation에 보존한다. 좌·우 단독 감지는 회피 사유가 아니다.

Data Store 상호작용: 없음.

#### Relevant Requirements

R3, R4

### 2.2 동작 계획 수립

#### Process Identification

| Field | Description |
|---|---|
| Process ID | 2.2 |
| Process Name | 동작 계획 수립 |
| DFD Level | 2 |
| Parent Process | 2 |

#### Purpose

동작 계획 수립를 수행하여 부모 기능의 해당 책임을 충족한다.

#### Inputs

Dust Status, Obstacle Situation, Current Tick

#### Outputs

Motion Intent, Cleaning Intent

#### Trigger / Execution Condition

자동 청소 평가 주기에 Current Tick과 해당 상태에서 유효한 센서/회전 완료 조건을 평가한다. 회전 도중 센서 변화에 의한 전이는 하지 않는다.

#### Processing Logic

동일 묶음의 Obstacle Situation과 Dust Status를 Controller에 전달하여 이동·청소 상태를 결정하고 결과를 Motion Intent와 Cleaning Intent로 분리한다. 회전 완료는 기존 추상 조건으로 유지한다. Current Tick을 현재 시각으로 사용한다. Boost 진입 시 boost_started_tick := Current Tick을 저장하고, Boost에서 elapsed := Current Tick - boost_started_tick으로 경과를 계산한다. elapsed >= 3이면 강화 만료 조건이며 장애물이 우선한다. 평가 호출 횟수로 Tick을 증가시키지 않는다.

Data Store 상호작용: 없음.

#### Relevant Requirements

R1–R5

### 3.1 이동 명령 전달

#### Process Identification

| Field | Description |
|---|---|
| Process ID | 3.1 |
| Process Name | 이동 명령 전달 |
| DFD Level | 2 |
| Parent Process | 3 |

#### Purpose

이동 명령 전달를 수행하여 부모 기능의 해당 책임을 충족한다.

#### Inputs

Motion Intent

#### Outputs

Direction

#### Trigger / Execution Condition

Motion Intent 제공 시

#### Processing Logic

Motion Intent를 Direction으로 의미 변경 없이 전달한다. Forward는 전진, Left/Right는 각각 제자리 90도 회전, TurnAround는 제자리 180도 회전이다. 후진 이동이나 추가 90도 회전을 만들지 않는다.

Data Store 상호작용: 없음.

#### Relevant Requirements

R2–R4, R6

### 3.2 청소 명령 전달

#### Process Identification

| Field | Description |
|---|---|
| Process ID | 3.2 |
| Process Name | 청소 명령 전달 |
| DFD Level | 2 |
| Parent Process | 3 |

#### Purpose

청소 명령 전달를 수행하여 부모 기능의 해당 책임을 충족한다.

#### Inputs

Cleaning Intent

#### Outputs

Clean

#### Trigger / Execution Condition

Cleaning Intent 제공 시

#### Processing Logic

Cleaning Intent를 Clean으로 의미 변경 없이 전달한다. Normal: 흡입 정상+물걸레 켬. Off: 흡입 끔+물걸레 끔. Boost: 흡입 강화+물걸레 정상. 강화 기간은 Controller에서 결정한다.

Data Store 상호작용: 없음.

#### Relevant Requirements

R1–R6

## DFD Level 3

### 2.2.1 Controller

#### Process Identification

| Field | Description |
|---|---|
| Process ID | 2.2.1 |
| Process Name | Controller |
| DFD Level | 3 |
| Parent Process | 2.2 |

#### Purpose

Controller를 수행하여 부모 기능의 해당 책임을 충족한다.

#### Inputs

Obstacle Situation, Dust Status, Current Tick

#### Outputs

Action Plan

#### Trigger / Execution Condition

자동 청소 평가 주기에 Current Tick과 해당 상태에서 유효한 센서/회전 완료 조건을 평가한다. 회전 도중 센서 변화에 의한 전이는 하지 않는다.

#### Processing Logic

초기 상태는 Normal이다. 전방이 막혔으면 청소를 끄고 왼쪽만 비면 Left, 오른쪽만 비거나 양쪽이 비면 Right, 양쪽 모두 막히면 TurnAround를 선택한다. Turning 동안 센서 변화와 먼지는 무시하고 선택한 회전을 완료한다. 완료 후 새 묶음을 재평가하여 전방이 막혔으면 청소를 끈 채 다시 회전한다. 전방이 비었으면 Normal로 복귀해 전진·청소를 재개하며 먼지를 평가한다. Normal에서 전방이 비고 먼지가 있으면 Boost를 시작한다. Boost 중 먼지는 재판단하지 않으며 3 Tick 경과 시 Normal로 복귀한다. 장애물은 강화 만료보다 우선하며 회피 진입 시 기존 강화 구간은 종료한다. FSM 및 보완 요구사항 문서가 전체 전이·출력 계약이다. 단계·회전 목표·강화 경과는 내부 상태이며 별도 Data Store가 아니다. Current Tick을 현재 시각으로 사용한다. Boost 진입 시 boost_started_tick := Current Tick을 저장하고, Boost에서 elapsed := Current Tick - boost_started_tick으로 경과를 계산한다. elapsed >= 3이면 강화 만료 조건이며 장애물이 우선한다. 평가 호출 횟수로 Tick을 증가시키지 않는다.

Data Store 상호작용: 없음.

#### Relevant Requirements

R1–R5

### 2.2.2 동작 계획 분리

#### Process Identification

| Field | Description |
|---|---|
| Process ID | 2.2.2 |
| Process Name | 동작 계획 분리 |
| DFD Level | 3 |
| Parent Process | 2.2 |

#### Purpose

동작 계획 분리를 수행하여 부모 기능의 해당 책임을 충족한다.

#### Inputs

Action Plan

#### Outputs

Motion Intent, Cleaning Intent

#### Trigger / Execution Condition

Action Plan 제공 시

#### Processing Logic

Action Plan.motion을 Motion Intent로, Action Plan.cleaning을 Cleaning Intent로 분리한다. 정책이나 상태 전이를 추가하지 않는다.

Data Store 상호작용: 없음.

#### Relevant Requirements

R1–R5

## 재구현 준비 확인 — 2026-12-06

0 / 2 / 2.2 / 2.2.1의 실행 조건에서 회전 완료는 TurnComplete 내부 조건을 뜻한다. 위 Inputs 목록에 외부 완료 신호를 추가하지 않는다. 2.2.1의 목표 각도 완료 판정 방법은 구현 전 구체화할 항목이며, FSM 전이와 완료 후 최신 센서 묶음 재평가 규칙은 유지한다.


## 내부 완료 설계 구체화 — 2026-12-07

신규 구현 요청과 외부 완료 입력·고정 회전 시간 금지 지시에 따라 SD에서 내부 실행 각도와 현재 90°/180° 목표의 비교 계약을 구체화했다. 이전의 “내부 판정 방법 미정” 문구는 준비 단계 이력이며 현재 구현 계약은 SD/structure_chart.md의 2026-12-07 절을 따른다. 외부 경계, FSM 전이, Current Tick 계약은 바꾸지 않는다. 물리 각도 검출·HW 구현은 R6의 범위 밖이며 내부 대역 테스트로 물리 완료를 증명했다고 주장하지 않는다.
