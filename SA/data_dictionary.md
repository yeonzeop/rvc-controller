# Data Dictionary

상태: 2026-11-15 승인본을 바탕으로 2026-11-27 사용자 요청에 따라 Current Tick 입력을 동기화했다. 개정본 검토 대상. 논리 타입은 분석 표기이며 C 타입이나 HW 형식을 확정하지 않는다.

## 1. External Input/Output Events

| Input/Output Event | Description | Format / Type | Flow Category | Source | Destination | DFD Level | Requirement Reference |
|---|---|---|---|---|---|---|---|
| Front Sensor Input | 전방 장애물 센서가 Controller에 전방 장애물 감지 상태를 전달한다. | Boolean {false, true}; 네 센서의 동일 묶음, HW 인코딩 범위 밖 | Data | Front | 0 | Context; 이후 단계별 위치는 아래 참조 | R3, R4; Q1–Q8 |
| Left Sensor Input | 좌측 장애물 센서가 Controller에 좌측 장애물 감지 상태를 전달한다. | Boolean {false, true}; 네 센서의 동일 묶음, HW 인코딩 범위 밖 | Data | Left | 0 | Context; 이후 단계별 위치는 아래 참조 | R3, R4; Q1–Q8 |
| Right Sensor Input | 우측 장애물 센서가 Controller에 우측 장애물 감지 상태를 전달한다. | Boolean {false, true}; 네 센서의 동일 묶음, HW 인코딩 범위 밖 | Data | Right | 0 | Context; 이후 단계별 위치는 아래 참조 | R3, R4; Q1–Q8 |
| Dust Sensor Input | 먼지 센서가 Controller에 먼지 감지 상태를 전달한다. | Boolean {false, true}; 네 센서의 동일 묶음, HW 인코딩 범위 밖 | Data | Dust | 0 | Context; 이후 단계별 위치는 아래 참조 | R5; Q1–Q8 |
| Current Tick | 시간 제공부의 현재 누적 논리 Tick 값 | 0 이상의 비감소 정수; 센서 Boolean 묶음과 별도 | Data | Clock | 0 | Context | R5; Q5; 사용자 Tick 입력 요청 |
| Direction | 전진 또는 제자리 좌 90도·우 90도·180도 회전 명령. 후방 이동 없음. | 개념 열거 {Forward, Left, Right, TurnAround}; Q2/Q3 | Control | 0 | Drive | Context; 이후 단계별 위치는 아래 참조 | R2–R4; Q1–Q8 |
| Clean | Normal은 흡입 정상 및 물걸레 켬, Off는 둘 다 끔, Boost는 흡입 강화 및 물걸레 정상. | 개념 열거 {Normal, Off, Boost}; Q4/Q5/Q6 | Control | 0 | Cleaner | Context; 이후 단계별 위치는 아래 참조 | R1–R5; Q1–Q8 |

## 2. Internal Data and Control Flows

단계별 신규 정의와 위치를 아래에 누적한다.

## 3. Data Store Definitions

독립 Data Store 없음. 요구사항은 지도·로그·영속 저장소를 요구하지 않는다. Controller의 동작 단계와 강화 경과 상태는 프로세스 내부 기억이다.

## 4. Detailed Data Definitions and Incremental Updates

- 초기화: 기존 Event List의 6개 이름과 의미를 보존하고 2026-11-27 Current Tick을 추가하여 현재 경계 이벤트는 7개다. 출발/도착의 숫자는 프로세스 ID이며 외부 이름은 Context Diagram과 같다.

## DFD Level 0 증분

기존 정의를 유지하고 이 단계의 정의/위치를 추가한다. 타입과 값은 의미 영역만 명시하며 구현 형식은 TBD다.

| Data Name | Description | Format / Type | Flow Category | Source | Destination | DFD Level | Requirement Reference |
|---|---|---|---|---|---|---|---|
| Current Tick | 현재 누적 논리 시각; 강화 시작 시각과 비교 | 0 이상의 비감소 정수; 초 단위 주기 미정의 | Data | Clock | 0 | 0 | R5; Q5; 사용자 Tick 입력 요청 |
| Front Sensor Input | 전방 장애물 센서가 Controller에 전방 장애물 감지 상태를 전달한다. | Boolean {false, true}; 네 센서의 동일 묶음, HW 인코딩 범위 밖 | Data | Front | 0 | 0 | R3, R4; Q1–Q8 |
| Left Sensor Input | 좌측 장애물 센서가 Controller에 좌측 장애물 감지 상태를 전달한다. | Boolean {false, true}; 네 센서의 동일 묶음, HW 인코딩 범위 밖 | Data | Left | 0 | 0 | R3, R4; Q1–Q8 |
| Right Sensor Input | 우측 장애물 센서가 Controller에 우측 장애물 감지 상태를 전달한다. | Boolean {false, true}; 네 센서의 동일 묶음, HW 인코딩 범위 밖 | Data | Right | 0 | 0 | R3, R4; Q1–Q8 |
| Dust Sensor Input | 먼지 센서가 Controller에 먼지 감지 상태를 전달한다. | Boolean {false, true}; 네 센서의 동일 묶음, HW 인코딩 범위 밖 | Data | Dust | 0 | 0 | R5; Q1–Q8 |
| Direction | 전진 또는 제자리 좌 90도·우 90도·180도 회전 명령. 후방 이동 없음. | 개념 열거 {Forward, Left, Right, TurnAround}; Q2/Q3 | Control | 0 | Drive | 0 | R2–R4; Q1–Q8 |
| Clean | Normal은 흡입 정상 및 물걸레 켬, Off는 둘 다 끔, Boost는 흡입 강화 및 물걸레 정상. | 개념 열거 {Normal, Off, Boost}; Q4/Q5/Q6 | Control | 0 | Cleaner | 0 | R1–R5; Q1–Q8 |

## DFD Level 1 증분

기존 정의를 유지하고 이 단계의 정의/위치를 추가한다. 타입과 값은 의미 영역만 명시하며 구현 형식은 TBD다.

| Data Name | Description | Format / Type | Flow Category | Source | Destination | DFD Level | Requirement Reference |
|---|---|---|---|---|---|---|---|
| Current Tick | 현재 누적 논리 시각; 강화 시작 시각과 비교 | 0 이상의 비감소 정수; 초 단위 주기 미정의 | Data | Clock | 2 | 1 | R5; Q5; 사용자 Tick 입력 요청 |
| Front Sensor Input | 전방 장애물 센서가 Controller에 전방 장애물 감지 상태를 전달한다. | Boolean {false, true}; 네 센서의 동일 묶음, HW 인코딩 범위 밖 | Data | Front | 1 | 1 | R3, R4; Q1–Q8 |
| Left Sensor Input | 좌측 장애물 센서가 Controller에 좌측 장애물 감지 상태를 전달한다. | Boolean {false, true}; 네 센서의 동일 묶음, HW 인코딩 범위 밖 | Data | Left | 1 | 1 | R3, R4; Q1–Q8 |
| Right Sensor Input | 우측 장애물 센서가 Controller에 우측 장애물 감지 상태를 전달한다. | Boolean {false, true}; 네 센서의 동일 묶음, HW 인코딩 범위 밖 | Data | Right | 1 | 1 | R3, R4; Q1–Q8 |
| Dust Sensor Input | 먼지 센서가 Controller에 먼지 감지 상태를 전달한다. | Boolean {false, true}; 네 센서의 동일 묶음, HW 인코딩 범위 밖 | Data | Dust | 1 | 1 | R5; Q1–Q8 |
| Obstacle Status | 전방·좌측·우측 감지 상태를 의미 해석한 묶음. | {front, left, right}: Boolean; 같은 센서 묶음의 Dust Status와 함께 평가 | Data | 1 | 2 | 1 | R3, R4; Q1–Q8 |
| Dust Status | 먼지 존재 여부를 의미 해석한 결과. | Boolean; Obstacle Status와 같은 센서 묶음 | Data | 1 | 2 | 1 | R5; Q1–Q8 |
| Motion Intent | 전진 또는 좌 90도·우 90도·180도 회전 의도. 후방 이동 없음. | Direction과 동일한 의미 집합; 인코딩 TBD | Control | 2 | 3 | 1 | R2–R4; Q1–Q8 |
| Cleaning Intent | Normal은 흡입 정상 및 물걸레 켬, Off는 둘 다 끔, Boost는 흡입 강화 및 물걸레 정상. | Clean과 동일한 의미 집합; 인코딩 TBD | Control | 2 | 3 | 1 | R1–R5; Q1–Q8 |
| Direction | 전진 또는 제자리 좌 90도·우 90도·180도 회전 명령. 후방 이동 없음. | 개념 열거 {Forward, Left, Right, TurnAround}; Q2/Q3 | Control | 3 | Drive | 1 | R2–R4; Q1–Q8 |
| Clean | Normal은 흡입 정상 및 물걸레 켬, Off는 둘 다 끔, Boost는 흡입 강화 및 물걸레 정상. | 개념 열거 {Normal, Off, Boost}; Q4/Q5/Q6 | Control | 3 | Cleaner | 1 | R1–R5; Q1–Q8 |

## DFD Level 2 증분

기존 정의를 유지하고 이 단계의 정의/위치를 추가한다. 타입과 값은 의미 영역만 명시하며 구현 형식은 TBD다.

| Data Name | Description | Format / Type | Flow Category | Source | Destination | DFD Level | Requirement Reference |
|---|---|---|---|---|---|---|---|
| Current Tick | 현재 누적 논리 시각; 강화 시작 시각과 비교 | 0 이상의 비감소 정수; 초 단위 주기 미정의 | Data | Clock | 2.2 | 2 | R5; Q5; 사용자 Tick 입력 요청 |
| Front Sensor Input | 전방 장애물 센서가 Controller에 전방 장애물 감지 상태를 전달한다. | Boolean {false, true}; 네 센서의 동일 묶음, HW 인코딩 범위 밖 | Data | Front | 1.1 | 2 | R3, R4; Q1–Q8 |
| Left Sensor Input | 좌측 장애물 센서가 Controller에 좌측 장애물 감지 상태를 전달한다. | Boolean {false, true}; 네 센서의 동일 묶음, HW 인코딩 범위 밖 | Data | Left | 1.1 | 2 | R3, R4; Q1–Q8 |
| Right Sensor Input | 우측 장애물 센서가 Controller에 우측 장애물 감지 상태를 전달한다. | Boolean {false, true}; 네 센서의 동일 묶음, HW 인코딩 범위 밖 | Data | Right | 1.1 | 2 | R3, R4; Q1–Q8 |
| Dust Sensor Input | 먼지 센서가 Controller에 먼지 감지 상태를 전달한다. | Boolean {false, true}; 네 센서의 동일 묶음, HW 인코딩 범위 밖 | Data | Dust | 1.2 | 2 | R5; Q1–Q8 |
| Obstacle Status | 전방·좌측·우측 감지 상태를 의미 해석한 묶음. | {front, left, right}: Boolean; 같은 센서 묶음의 Dust Status와 함께 평가 | Data | 1.1, 1 | 2, 2.1 | 2 | R3, R4; Q1–Q8 |
| Dust Status | 먼지 존재 여부를 의미 해석한 결과. | Boolean; Obstacle Status와 같은 센서 묶음 | Data | 1.2, 1 | 2, 2.2 | 2 | R5; Q1–Q8 |
| Obstacle Situation | 동일 묶음의 전방·좌·우 감지와 전방 반응 조건 및 세 방향 차단 여부. | {front,left,right,all_blocked,general_obstacle}; general_obstacle=front, all_blocked=front AND left AND right | Data | 2.1 | 2.2 | 2 | R3, R4; Q1–Q8 |
| Motion Intent | 전진 또는 좌 90도·우 90도·180도 회전 의도. 후방 이동 없음. | Direction과 동일한 의미 집합; 인코딩 TBD | Control | 2.2, 2 | 3, 3.1 | 2 | R2–R4; Q1–Q8 |
| Cleaning Intent | Normal은 흡입 정상 및 물걸레 켬, Off는 둘 다 끔, Boost는 흡입 강화 및 물걸레 정상. | Clean과 동일한 의미 집합; 인코딩 TBD | Control | 2.2, 2 | 3, 3.2 | 2 | R1–R5; Q1–Q8 |
| Direction | 전진 또는 제자리 좌 90도·우 90도·180도 회전 명령. 후방 이동 없음. | 개념 열거 {Forward, Left, Right, TurnAround}; Q2/Q3 | Control | 3.1 | Drive | 2 | R2–R4; Q1–Q8 |
| Clean | Normal은 흡입 정상 및 물걸레 켬, Off는 둘 다 끔, Boost는 흡입 강화 및 물걸레 정상. | 개념 열거 {Normal, Off, Boost}; Q4/Q5/Q6 | Control | 3.2 | Cleaner | 2 | R1–R5; Q1–Q8 |

## DFD Level 3 증분

기존 정의를 유지하고 이 단계의 정의/위치를 추가한다. 타입과 값은 의미 영역만 명시하며 구현 형식은 TBD다.

| Data Name | Description | Format / Type | Flow Category | Source | Destination | DFD Level | Requirement Reference |
|---|---|---|---|---|---|---|---|
| Current Tick | 현재 누적 논리 시각; 강화 시작 시각과 비교 | 0 이상의 비감소 정수; 초 단위 주기 미정의 | Data | Clock | 2.2.1 | 3 | R5; Q5; 사용자 Tick 입력 요청 |
| Obstacle Situation | 동일 묶음의 전방·좌·우 감지와 전방 반응 조건 및 세 방향 차단 여부. | {front,left,right,all_blocked,general_obstacle}; general_obstacle=front, all_blocked=front AND left AND right | Data | 2.1 | 2.2.1 | 3 | R3, R4; Q1–Q8 |
| Dust Status | 먼지 존재 여부를 의미 해석한 결과. | Boolean; Obstacle Status와 같은 센서 묶음 | Data | 1 | 2.2.1 | 3 | R5; Q1–Q8 |
| Action Plan | Controller가 결정한 이동 및 청소 의도를 함께 전달하는 논리 묶음. | {motion: Motion Intent, cleaning: Cleaning Intent} | Control | 2.2.1 | 2.2.2 | 3 | R1–R5; Q1–Q8 |
| Motion Intent | 전진 또는 좌 90도·우 90도·180도 회전 의도. 후방 이동 없음. | Direction과 동일한 의미 집합; 인코딩 TBD | Control | 2.2.2 | 3 | 3 | R2–R4; Q1–Q8 |
| Cleaning Intent | Normal은 흡입 정상 및 물걸레 켬, Off는 둘 다 끔, Boost는 흡입 강화 및 물걸레 정상. | Clean과 동일한 의미 집합; 인코딩 TBD | Control | 2.2.2 | 3 | 3 | R1–R5; Q1–Q8 |

## Level 4 FSM 정합성 보완 — 2026-11-15

기존 경계 흐름은 유지한다. 다음 항목은 2.2.1 내부 조건/상태이며 외부 이벤트가 아니다.

| Data Name | Description | Format / Type | Flow Category | Source | Destination | DFD Level | Requirement Reference |
|---|---|---|---|---|---|---|---|
| SituationUpdated | 같은 묶음의 전방·좌·우 상태 평가 | Boolean 묶음; 회전 중 전이 유발 안 함 | Internal condition | 2.2.1 입력 | 2.2.1 | 4 | Q1/Q3/Q8 |
| DustDetected | 정상 모드에서 먼지가 true인 조건 | Boolean; Boost/Turning에서는 재판단 안 함 | Internal condition | 2.2.1 입력 | 2.2.1 | 4 | Q5/Q8 |
| TurnComplete | 선택한 회전 목표 각도 달성 | Left/Right=90도, TurnAround=180도; HW 검출 범위 밖 | Internal condition | 2.2.1 | 2.2.1 | 4 | Q3 |
| BoostExpired | 강화 진입 이후 3 Tick 경과 | elapsed = Current Tick - boost_started_tick; elapsed >= 3; 진입 경과=0 | Internal condition | 2.2.1 | 2.2.1 | 4 | Q5 |
| Tick | Current Tick 및 강화 기간의 논리 시간 단위 | 실제 초 단위 주기는 HW/실행 환경 사항 | Time unit | 시간 제공부 및 2.2.1 | 2.2.1 | 0–4 | Q5/R6 |
| AutoCleaningEstablished | 기본 정상 청소 상태의 분석상 시작 | 최초 센서 묶음 평가 후 출력 | Internal condition | 2.2.1 | 2.2.1 | 4 | Q7 |
| Movement Phase | 청소 중 전진 또는 회전 단계 | Forward / Turning; FSM 상태에 통합 | Internal state | 2.2.1 | 2.2.1 | 4 | Q1–Q5 |
| Cleaning Mode | 정상·흡입 강화·청소 중단 | Normal / Boost / Off; Turning에서 Off | Internal state | 2.2.1 | 2.2.1 | 4 | Q4–Q6 |
| D / ResumeMode | 회전 선택 및 복귀 모드 | D=Left/Right/TurnAround; ResumeMode=Normal 이후 먼지 평가 | Internal decision | 2.2.1 | Action Plan | 4 | Q2/Q3/Q5 |
| ReverseComplete | 폐기된 후방 이동 완료 조건; Q3에서 TurnComplete로 대체 | 현재 사용하지 않음 | Historical definition | 해당 없음 | 해당 없음 | 이전 4 | 원 R4 → Q3 |

Action Plan은 Level 3과 FSM에서 같은 이동/청소 의도 묶음이다. 기존 Backward 의미는 Q3 추가 확인으로 폐기되었고 모든 현재 Direction/Motion Intent 정의는 TurnAround를 사용한다. 원래의 정의 이력은 2026-11-13 검토 및 보완 기록으로 추적한다.

Current Tick의 소비자는 Level 0의 0 → Level 1의 2 → Level 2의 2.2 → Level 3/4의 2.2.1이다. boost_started_tick은 Boost 진입 시 저장하는 내부 시각이며, 같은 Tick에서 여러 번 평가해도 경과 시간이 증가하지 않는다.

## 재구현 준비 확인 — 2026-12-06

TurnComplete의 `Internal condition` 분류를 유지한다. SD의 Progress.turn_complete는 이 내부 조건을 모듈 간에 전달하는 표현이며 외부 입력 데이터가 아니다. 내부 판정 방법은 미정이고 Current Tick만으로 회전 완료를 계산할 수 있다고 가정하지 않는다.
