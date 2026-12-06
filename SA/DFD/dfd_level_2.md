# DFD Level 2

상태: 2026-11-15 승인본을 바탕으로 2026-11-27 사용자 요청에 따라 Current Tick 입력을 동기화했다. 개정본 검토 대상. 요구사항 R1–R7과 확정된 Q1–Q8은 [보완 기록](../requirements_clarifications.md) 참조. Q3에 따라 후방 이동 대신 180도 제자리 회전을 사용한다.

원형은 데이터 프로세스, 점선 원형은 제어 프로세스, 실선은 데이터 흐름, 점선 화살표는 제어 흐름이다. 하위 분해의 사각형 프로세스 번호는 경계 밖의 기존 프로세스 참조이며 새로운 외부 엔터티가 아니다.

## 부모 1 분해

```mermaid
flowchart LR
    Front["전방 장애물 센서"]
    P1_1(("1.1 장애물 입력 해석"))
    Left["좌측 장애물 센서"]
    Right["우측 장애물 센서"]
    Dust["먼지 센서"]
    P1_2(("1.2 먼지 입력 해석"))
    P2["2 자동 청소 동작 결정"]
    Front -->|Front Sensor Input| P1_1
    Left -->|Left Sensor Input| P1_1
    Right -->|Right Sensor Input| P1_1
    Dust -->|Dust Sensor Input| P1_2
    P1_1 -->|Obstacle Status| P2
    P1_2 -->|Dust Status| P2
```

## 부모 2 분해

```mermaid
flowchart LR
    Clock["시간 제공부"]
    P1["1 센서 정보 해석"]
    P2_1(("2.1 장애물 상황 평가"))
    P2_2(("2.2 동작 계획 수립"))
    style P2_2 stroke-dasharray: 5 5
    P3["3 구동 명령 출력"]
    P1 -->|Obstacle Status| P2_1
    P1 -->|Dust Status| P2_2
    P2_1 -->|Obstacle Situation| P2_2
    P2_2 -.->|Motion Intent| P3
    P2_2 -.->|Cleaning Intent| P3
    Clock -->|Current Tick| P2_2
```

## 부모 3 분해

```mermaid
flowchart LR
    P2["2 자동 청소 동작 결정"]
    P3_1(("3.1 이동 명령 전달"))
    P3_2(("3.2 청소 명령 전달"))
    Drive["이동 구동부"]
    Cleaner["청소 구동부 · 물걸레 포함"]
    P2 -.->|Motion Intent| P3_1
    P2 -.->|Cleaning Intent| P3_2
    P3_1 -.->|Direction| Drive
    P3_2 -.->|Clean| Cleaner
```

## 2026-11-15 의미 정제

기존 흐름 이름을 유지하고 Current Tick을 부모와 자식 경계에 함께 추가했다. 센서는 같은 묶음의 Boolean이며, Direction/Motion Intent의 Backward를 TurnAround(제자리 180도)로 대체한다. 회전 완료 후 전방을 재확인한다. Clean의 Boost는 흡입만 강화하고 물걸레는 정상 동작한다. Current Tick은 시간 제공부의 외부 데이터 입력이다. BoostExpired는 이 값과 내부 시작 시각의 차로 계산한다. TurnComplete는 회전 목표 각도 달성에 대한 내부 조건으로 유지하며 외부 완료 입력을 추가하지 않는다(2026-12-06 확인).
