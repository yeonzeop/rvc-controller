# SA 검토 보고서

현재 개정: 2026-12-06 재구현 준비 문서 정리. TurnComplete는 내부 조건으로 유지한다. 아래 기존 승인은 과거 버전의 이력이며 재구현 착수 승인이 아니다.

작성일: 2026-11-13 / 갱신일: 2026-11-15 (Asia/Seoul)  
과거 상태: **SA 승인 완료 (2026-11-15)**. 사용자가 갱신된 SA 승인 및 SD 진행 질문에 “네.”로 응답했다. 승인 범위는 Q1–Q8과 Q3 추가 확인을 반영한 당시 SA 산출물이다. SD 진행이 승인되었으며 TDD 승인은 포함하지 않는다.

## 적용 기준과 산출물

요구사항 원본: [preliminary_requirements.md](../docs/preliminary_requirements.md). 원문을 변경하지 않았다. 현재 규칙은 [요구사항 보완 기록](requirements_clarifications.md)을 함께 적용한다. 특히 원문 R4의 후방 이동은 사용자 확인에 따라 제자리 180도 회전으로 대체했다. R1–R7은 [Event List](event_list.md)의 문장 순서 기반 추적 식별자다.

수정된 `sa-event-list`, `sa-context-diagram`, `sa-dfd`, `sa-data-dictionary`, `sa-process-specification` 스킬과 각 템플릿을 적용했다. 현재는 Current Tick/시간 제공부를 포함하여 Event List의 경계 이벤트 7개와 Context의 외부 엔터티 7개를 정의한다. 데이터 사전을 초기화한 후 Level 0 → 사전/명세 갱신 → Level 1 → 갱신 → Level 2 → 갱신 → Level 3 → 갱신 → FSM 순서로 작성했다. 기존 정의와 상위 프로세스 명세를 보존했다.

| 산출물 | 내용 |
|---|---|
| [Event List](event_list.md) | 4개 센서 입력 및 Current Tick, 2개 구동 명령 출력과 R1–R7 |
| [Context Diagram](context_diagram.md) | Controller 경계, 센서 및 구동 하드웨어의 외부 배치 |
| [DFD Level 0](DFD/dfd_level_0.md) | 단일 Process 0; Context 입출력 보존 |
| [DFD Level 1](DFD/dfd_level_1.md) | 센서 해석 → 동작 결정 → 구동 명령 출력 |
| [DFD Level 2](DFD/dfd_level_2.md) | 부모 1, 2, 3의 개별 분해 |
| [DFD Level 3](DFD/dfd_level_3.md) | 2.2의 Controller 및 동작 계획 분리 |
| [DFD Level 4 / FSM](DFD/dfd_level_4_fsm.md) | 2.2.1의 Normal/Boost/Turning 및 우선순위를 반영한 전이표 |
| [Data Dictionary](data_dictionary.md) | 13개 DFD 흐름 이름의 의미·타입·범주·단계별 위치와 FSM 내부 조건 |
| [Process Specification](process_specification.md) | Level 0–3의 12개 프로세스; Level 4 별도 명세 없음 |
| [구조 검증 스크립트](validation/validate_sa.py) / [결과](validation/results.json) | 실제 Markdown과 기대 모델을 비교한 정적 구조 점검 |

## 요구사항 추적성

| 요구사항 | 분석 위치 | 제한 |
|---|---|---|
| R1 자동 청소 및 물걸레 | 0, 2, 3.2; Clean/Normal | Q6: 동시 시작/중단, 강화는 흡입만 |
| R2 청소하며 직진 | 2.2.1; Forward + Normal/Boost | Q7: 기본 Normal, 최초 센서 평가 |
| R3 장애물 감지 시 청소 중단→회전→청소하며 전진 | 1.1, 2.1, 2.2.1, 3.1, 3.2; Turn/Off | Q1–Q3: 전방 감지, 방향 선택, 90도 완료 |
| R4 전방·좌·우 차단 시 회피 (원 R4를 Q3으로 변경) | 2.1의 all_blocked, 2.2.1의 Turning(180도) 및 재확인 | Q3/Q4: 제자리 180도, 청소 중단, 완료 후 재확인 |
| R5 먼지 감지 시 일정 시간 강화 | 1.2, 2.2.1, 3.2; Boost | Q5: 3 Tick, Boost 중 재감지 안 함, 회피 후 Normal |
| R6 HW 제어 상세 제외 | 논리 센서/구동 경계, 모든 타입의 구현 형식 TBD | 시간 제공부는 논리적 경계로만 정의; HW 타이머/완료 센서 상세 미정의 |
| R7 자동 청소에 한정 | 모든 산출물 | 사용자 버튼·충전·도킹·지도 기능 없음 |

## DFD balancing

| 상위 → 하위 | 부모 | 입력 이름 | 출력 이름 | 결과 |
|---|---|---|---|---|
| Context → L0 | 시스템 | Front Sensor Input, Left Sensor Input, Right Sensor Input, Dust Sensor Input, Current Tick | Direction, Clean | 동일 |
| L0 → L1 | 0 | 위 5개 입력 | Direction, Clean | 동일 |
| L1 → L2 | 1 | 네 Sensor Input | Obstacle Status, Dust Status | 동일 |
| L1 → L2 | 2 | Obstacle Status, Dust Status, Current Tick | Motion Intent, Cleaning Intent | 동일 |
| L1 → L2 | 3 | Motion Intent, Cleaning Intent | Direction, Clean | 동일 |
| L2 → L3 | 2.2 | Obstacle Situation, Dust Status, Current Tick | Motion Intent, Cleaning Intent | 동일 |
| L3 → FSM | 2.2.1 | Obstacle Situation, Dust Status, Current Tick | Action Plan | 이름·의미 유지; FSM은 흐름 분해가 아닌 상태 명세 |

하위 다이어그램의 사각형 1, 2, 3, 2.1은 기존 상위/동료 프로세스의 경계 참조다. 새로운 외부 엔터티가 아니다. 독립 Data Store는 요구사항상 필요하지 않으며 Controller의 단계·강화 상태는 내부 기억으로 표현했다.

## 확정된 보완 요구사항

[보완 기록](requirements_clarifications.md)에 Q1–Q8 답변과 Q3 추가 확인, 원문 변경 근거를 보존했다.

- 전방이 막혔을 때만 회피한다. 한쪽만 비면 그쪽으로, 양쪽 모두 비면 우 90도, 양쪽 모두 막히면 제자리 180도 회전한다.
- 회전 중 청소·물걸레를 끄고 센서 변화에 반응하지 않는다. 완료 후 새 센서 묶음으로 전방을 재확인한다. 앞이 여전히 막혔으면 청소를 끈 채 다시 회전한다.
- 흡입 강화는 3 Tick이다. 강화 중 먼지는 재판단하지 않고 회피 후에는 Normal로 돌아와 먼지를 다시 평가한다. 기존 강화 구간을 재개하지 않는다.
- 장애물 > 시간 만료 = 동작 완료 > 먼지 순서로 판단한다. 회전 중 센서 무시 규칙은 유지하고, 완료 시 재개 전에 장애물을 확인한다.
- 물걸레는 청소와 함께 켜고 끈다. 강화는 흡입만 적용한다.
- 기본 상태는 Normal이며 첫 출력 전 센서 묶음을 평가한다. 네 센서는 Boolean으로 한 묶음으로 평가한다.

이전 Q1–Q8 미정 사항은 해소되었다. 실제 Tick 주기, 회전 실행/검출 HW, 180도 회전의 시계/반시계 방향은 규정하지 않았다. 현재 SA는 논리 시간 및 목표 각도 계약을 사용하며 구현 시 범위에 맞게 구체화한다.

## 변경 반영 방식

기존 경계 이벤트 6개를 보존하고 Current Tick을 일곱 번째 경계 이벤트로 추가했다. DFD Level 0부터 Level 3까지 각각 의미를 정제한 뒤 기존 사전/명세를 읽고 갱신했다. 프로세스 12개는 유지하고 흐름 이름은 Current Tick을 포함하여 13개다. 후방 이동 명령 Backward는 현재 Direction/Motion Intent에서 TurnAround로 대체하고, ReverseComplete는 폐기 이력으로 보존했다. FSM은 Normal/Boost/Turning의 단일 제어 상태 모델로 정리했다.

## 수행한 검증과 한계

현재 저장소의 실행 명령: `python3 SA/validation/validate_sa.py`

- 실제 실행 결과: **137개 정적 구조 점검 통과, 실패 0개** (2026-11-27 Current Tick 경계·FSM 시간 계산 점검 포함).
- 점검 범위: 실제 DFD 흐름·데이터/제어 분류, Context/Event List 일치, 부모별 경계 상대 노드를 포함한 balancing, 12개 프로세스의 이름·부모·명세 입출력, 단계별 사전 정의, FSM의 상태 참조 및 구문상 도달 경로.
- 문서 내용 검토 범위: 원문 R1–R7 및 Q1–Q8 대응, 회전 선택표, 3 Tick 강화, 청소/물걸레 매핑, 상태별 배타적 조건과 우선순위. 2026-11-15 사용자 승인을 받았다.
- Mermaid 렌더링 도구를 사용할 수 없어 **렌더링 검증은 수행하지 않았다**. 스크립트는 Mermaid 파서가 아니며 구문 전체의 유효성을 증명하지 않는다.
- 동작 테스트·시뮬레이터·코드 테스트는 수행하지 않았다. SA 단계의 정적 점검이며 실행 기능이나 FSM 완전성/결정성을 검증한 결과가 아니다.

## 기존 승인 이력 및 다음 단계

2026-11-27 요청은 SA/SD의 Current Tick 불일치 정리까지를 허용한다. 이번 개정에서 새 구현이나 TDD는 시작하지 않았다. 아래는 이전 버전의 승인 이력이며 개정본에 대한 신규 구현 승인으로 간주하지 않는다.

단계 승인 근거: [AGENTS.md](../AGENTS.md)의 “Present the completed SA artifacts for human approval before proceeding to SD.” 및 [SD 스킬](../skills/sd-structured-chart/SKILL.md)의 “Use approved SA artifacts as the design basis.” 2026-11-15 갱신된 SA를 제시한 뒤 사용자의 명시적 “네.” 응답으로 이 승인 조건을 충족했다.

스킬 경로 표기 참고: 일부 입력 목록의 `premilinary_requirements.md`는 실제 `docs/preliminary_requirements.md`로 해석했고, SD 입력의 `process_specifications.md`는 SA 스킬 출력인 `process_specification.md`를 사용해야 한다. SD 스킬이 참조하는 `templates/structure-chart.md` 대신 실제 파일은 `templates/structured-chart.md`다. 2026-11-27 당시 스킬 원본은 변경하지 않았다. 2026-12-06에는 아래 준비 기준에 해당하는 스킬을 보완했다.


## Current Tick 개정 — 2026-11-27

현재 개정본은 사용자 요청에 따라 Context의 Current Tick을 DFD 0의 0, DFD 1의 2, DFD 2의 2.2, DFD 3/FSM의 2.2.1로 전달한다. 네 센서 묶음은 그대로 유지한다. Boost 진입 시 시작 Tick을 저장하고 외부 현재 Tick과의 차로 3 Tick 만료를 계산한다. 하위 레벨의 입출력, 사전 및 명세도 함께 갱신했다.

이번 검증은 Current Tick 동기화와 문서 구조에 한정한다. 당시에는 TurnComplete의 경계 결정을 유보하고 기존 추상 조건으로 보존했다. 2026-12-06 준비 기준에서는 내부 조건으로 유지한다고 명시했다. 이는 모든 외부 인터페이스 정합성에 대한 포괄적 검증 완료 선언이 아니다.

## 재구현 준비 개정 — 2026-12-06

TurnComplete의 내부 조건 분류를 요구사항 보완 기록·Event List·Context·DFD·FSM·사전·프로세스 명세에서 일치시켰다. 새 외부 입력이나 완료 알고리즘은 추가하지 않았다. 외부 경계 5개 입력/2개 출력과 12개 프로세스는 유지한다. Statement, Branch, MC/DC 각각 90% 이상 및 중요한 결정의 증거 기록 기준을 보완 요구사항과 저장소 지침에 반영했다.

근거 문서, 관찰 결과, 변경 이유와 이번 실행 결과는 [재구현 준비 기록](../docs/reimplementation_preparation.md)의 D-01~D-04 및 V-01~V-03에 기록한다. 이는 문서 검토이며 구현·실행 테스트·커버리지 달성을 의미하지 않는다.
