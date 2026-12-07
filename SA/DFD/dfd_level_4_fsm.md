# DFD Level 4 — Controller FSM

상태: 2026-11-15 승인본을 바탕으로 2026-11-27 사용자 요청에 따라 Current Tick 입력을 동기화했다. 개정본 검토 대상. 근거: [요구사항 보완 기록](../requirements_clarifications.md).
대상은 Level 3의 **2.2.1 Controller**다. 별도 Level 4 Process Specification은 만들지 않는다.

## 경계와 내부 상태

- 입력: `Obstacle Situation`, `Dust Status`, `Current Tick`. 앞의 두 값은 같은 Boolean 센서 묶음에서 파생되며 Current Tick은 별도의 누적 논리 시각 데이터다.
- 출력: `Action Plan = {motion: Motion Intent, cleaning: Cleaning Intent}`. 2.2.2가 두 의도로 분리한다.
- 상태: Normal(정상 청소), Boost(흡입 강화), Turning(청소 중단 및 회전).
- 초기 상태: Normal. 초기 센서 묶음을 먼저 평가하여 장애물이 있으면 전진/청소를 출력하기 전에 회피를 선택한다. 사용자 시작 신호는 추가하지 않는다.
- 내부 기억: 현재 상태, 선택한 회전 명령 D 및 목표 각도, Boost 진입 후 경과 시간. 영속 Data Store가 아니다.
- 시간 제공부의 `Current Tick`을 사용한다. Boost 진입 시 `boost_started_tick := Current Tick`, 이후 `elapsed := Current Tick - boost_started_tick`으로 계산한다. 진입 경과는 0이며 3 Tick 경과 시 만료한다. 같은 Tick의 반복 평가는 시간을 증가시키지 않는다.
- TurnComplete는 D의 목표 각도(90도 또는 180도)에 도달한 내부 추상 조건이다. 외부 입력 또는 구동부 회신 이벤트가 아니다. 내부 판정 방법은 구현 전 구체화할 미정 항목이며, 회전 HW 구현/검출 방식은 범위 밖이다.

## 방향 선택 및 출력

`F`, `L`, `R`, `Dust`는 같은 묶음의 전방·좌측·우측·먼지 Boolean이다. `choose(L,R)`는 **F=true일 때만** 적용한다.

| F | L | R | 동작 | 목표 |
|---|---|---|---|---|
| false | 무관 | 무관 | Forward | 전진하며 청소 |
| true | false | true | Left | 제자리 좌 90도 |
| true | true | false | Right | 제자리 우 90도 |
| true | false | false | Right | 제자리 우 90도 |
| true | true | true | TurnAround | 제자리 180도; 후방 이동 없음 |

| 청소 명령 | 흡입 | 물걸레 |
|---|---|---|
| Normal | 정상 | 켬 |
| Boost | 강화 | 정상 동작 |
| Off | 끔 | 끔 |

`avoid` = cleaning=Off, D=choose(L,R), motion=D, 목표 각도 설정. Boost에서 avoid로 나가면 기존 강화 구간은 종료된다. 회전 중에는 D를 바꾸지 않는다. 180도 회전의 시계/반시계 선택은 이 요구사항에서 지정하지 않는다.

## FSM

```mermaid
stateDiagram-v2
    state "정상 청소" as Normal
    state "흡입 강화 (3 Tick)" as Boost
    state "청소 중단 및 회전" as Turning
    [*] --> Normal
    Normal --> Turning : Evaluate [F] / avoid
    Normal --> Boost : Evaluate [not F and Dust] / motion=Forward, cleaning=Boost, boost_started_tick=Current Tick, elapsed=0
    Normal --> Normal : Evaluate [not F and not Dust] / motion=Forward, cleaning=Normal
    Boost --> Turning : Evaluate [F] / avoid, 강화 구간 종료
    Boost --> Normal : Evaluate [not F and elapsed >= 3 Tick] / 정상 모드 복귀 후 평가
    Boost --> Boost : Evaluate [not F and elapsed < 3 Tick] / motion=Forward, cleaning=Boost
    Turning --> Turning : Progress [not TurnComplete] / cleaning=Off, 선택한 회전 계속
    Turning --> Turning : TurnComplete [새 묶음 F] / avoid, 새 회전 시작
    Turning --> Normal : TurnComplete [새 묶음 not F] / 정상 모드 복귀 후 평가
```

## Transition Table

| Current State | Event | Condition | Action | Next State | 근거 |
|---|---|---|---|---|---|
| 초기 | AutoCleaningEstablished | 항상 | Normal에서 최초 묶음을 평가; 평가 전 전진 출력 없음 | Normal의 평가 결과 | Q7 |
| Normal | Evaluate | F | 청소 중단, 방향 선택, 회전 시작 | Turning | Q1/Q2/Q4 |
| Normal | Evaluate | NOT F AND Dust | 전진, 흡입 강화, 물걸레 유지, boost_started_tick=Current Tick, 강화 경과=0 | Boost | Q5/Q6 |
| Normal | Evaluate | NOT F AND NOT Dust | 전진, 흡입 정상, 물걸레 켬 | Normal | Q5/Q6 |
| Boost | Evaluate | F | 청소 중단, 강화 구간 종료, 회전 시작 | Turning | Q1/Q4/Q5 |
| Boost | Evaluate | NOT F AND elapsed >= 3 Tick | Normal 복귀 후 정상 모드의 현재 묶음 평가 | Normal의 평가 결과 | Q5 |
| Boost | Evaluate | NOT F AND elapsed < 3 Tick | 전진·흡입 강화·물걸레 유지; Dust 무시 | Boost | Q5/Q6 |
| Turning | Progress | NOT TurnComplete | 청소 중단 및 선택 회전 계속; 센서 변화 무시 | Turning | Q3/Q4 |
| Turning | TurnComplete | 새 묶음 F | 청소를 끈 채 새 방향 선택 및 회전; 전진하지 않음 | Turning | Q2/Q3/Q4 |
| Turning | TurnComplete | 새 묶음 NOT F | Normal 복귀 후 해당 묶음의 먼지 평가, 전진·청소 재개 | Normal의 평가 결과 | Q3/Q5 |

## 평가 순서와 일관성

1. Turning이고 완료 전이면 센서 변화로 상태를 전이하지 않는다. 회전 명령이 매 평가마다 새로 시작되는 의미가 아니다.
2. Turning 완료 시 최신 묶음을 재확인한다. 장애물이 있으면 새 회전을 시작한다. 장애물이 없으면 Normal에 복귀한다.
3. Normal/Boost의 평가에서 장애물을 최우선으로 처리한다.
4. 장애물이 없고 Boost 기간이 끝났으면 먼저 Normal로 복귀한다. Boost 안에서는 먼지를 재판단하지 않는다.
5. Normal 진입/복귀 평가에서 장애물이 없고 Dust=true이면 새로운 Boost 구간을 시작한다. 따라서 계속 먼지가 있으면 만료 후 Normal을 거쳐 새 3 Tick 구간이 시작될 수 있다. Normal을 강제로 1 Tick 유지하는 규칙은 추가하지 않는다.
6. 같은 평가에서 둘 이상의 조건이 참이어도 `장애물 > 시간 만료 = 동작 완료 > 먼지` 순서를 따른다. 시간 만료와 회전 완료는 서로 다른 상태에 속하므로 동률 충돌이 없다.
7. 출력은 해당 평가의 최종 결정으로 구성한다. 회전 완료 후 앞이 막혔을 때 청소·전진을 잠깐 켰다가 끄는 중간 출력은 내보내지 않는다.

표의 조건은 각 상태에서 상호 배타적이고 가능한 논리 조건을 덮는다. 모든 상태는 입력 조건에 따라 구문상 도달 가능하다. 회전 완료의 물리적 보장이나 무한 장애물 환경 탈출은 원문 범위 밖이므로 검증된 것으로 주장하지 않는다. 명시적 종료 조건은 요구사항에 없어 종료 상태를 추가하지 않았다.


## 내부 완료 설계 구체화 — 2026-12-07

신규 구현 요청과 외부 완료 입력·고정 회전 시간 금지 지시에 따라 SD에서 내부 실행 각도와 현재 90°/180° 목표의 비교 계약을 구체화했다. 이전의 “내부 판정 방법 미정” 문구는 준비 단계 이력이며 현재 구현 계약은 SD/structure_chart.md의 2026-12-07 절을 따른다. 외부 경계, FSM 전이, Current Tick 계약은 바꾸지 않는다. 물리 각도 검출·HW 구현은 R6의 범위 밖이며 내부 대역 테스트로 물리 완료를 증명했다고 주장하지 않는다.
