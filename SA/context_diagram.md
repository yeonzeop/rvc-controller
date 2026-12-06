# System Context Diagram — RVC Controller

상태: 2026-11-15 승인본에 2026-11-20 사용자 요청으로 Current Tick 입력 반영.
근거: [preliminary_requirements.md](../docs/preliminary_requirements.md), [Event List](event_list.md).

## 시스템 경계

분석 대상은 자동 청소 판단과 이동·청소 명령 생성을 담당하는 **RVC Controller**이다. 센서, 시간 제공부와 이동·청소 구동 하드웨어는 Controller 외부에 둔다. 이들은 요구사항의 감지 및 동작을 경계 인터페이스로 표현한 것이며, 실제 부품 수나 하드웨어 구성을 규정하지 않는다(R6, R7).

## Context Diagram

```mermaid
flowchart LR
    Front["전방 장애물 센서"]
    Left["좌측 장애물 센서"]
    Right["우측 장애물 센서"]
    Dust["먼지 센서"]
    Clock["시간 제공부"]
    Controller(("RVC Controller"))
    Drive["이동 구동부"]
    Cleaner["청소 구동부 · 물걸레 포함"]

    Front -->|Front Sensor Input| Controller
    Left -->|Left Sensor Input| Controller
    Right -->|Right Sensor Input| Controller
    Dust -->|Dust Sensor Input| Controller
    Clock -->|Current Tick| Controller
    Controller -->|Direction| Drive
    Controller -->|Clean| Cleaner
```

## 외부 엔터티 및 추적성

| 외부 엔터티 | Controller와의 관계 | 요구사항 참조 |
|---|---|---|
| 전방 장애물 센서 | 전방 장애물 감지 상태 제공 | R3, R4 |
| 좌측 장애물 센서 | 좌측 장애물 감지 상태 제공 | R3, R4 |
| 우측 장애물 센서 | 우측 장애물 감지 상태 제공 | R3, R4 |
| 먼지 센서 | 먼지 감지 상태 제공 | R5 |
| 시간 제공부 | 현재 누적 논리 Tick 값 제공; 강화 경과 시간 판단에 사용 | R5, Q5, 2026-11-20 사용자 요청 |
| 이동 구동부 | 전진·제자리 좌 90도·우 90도·180도 회전 명령 수신 | R2–R4 |
| 청소 구동부 · 물걸레 포함 | 흡입·물걸레 동시 시작/중단; 강화는 흡입만 적용 | R1–R5 |

R1–R7은 [Event List](event_list.md), 현재 확정 규칙은 [Q1–Q8 보완 기록](requirements_clarifications.md)을 따른다. 외부 엔터티의 회신이나 사용자 조작 흐름은 원문에 정의되지 않아 표시하지 않았다. Current Tick은 현재 누적 논리 시간 값이며 Boolean 센서 묶음과 구분한다. 강화 만료 조건은 Controller가 내부에서 계산한다. 시간 제공부의 HW 구현이나 Tick의 실제 초 단위 길이는 규정하지 않는다.

## 일관성 확인 범위

- 전체 시스템을 원형 프로세스 하나로, 외부 엔터티를 사각형으로 표현한다.
- 다섯 입력과 두 출력의 방향 및 레이블이 Event List와 일치하도록 구성한다.
- 내부 프로세스와 데이터 저장소는 이 다이어그램에 포함하지 않는다.
- Context 템플릿에 따라 경계 흐름은 실선으로 표시한다. DFD에서는 같은 이름과 방향을 유지하되 Direction과 Clean을 점선 제어 흐름으로 구분한다.
- 내부 분해는 [DFD Level 0](DFD/dfd_level_0.md)부터 이어진다. 전체 검토 상태는 [SA 검토 보고서](review_report.md)를 따른다.

## 변경 범위

2026-11-27 사용자 요청으로 하위 DFD·FSM·Data Dictionary·Process Specifications 및 SD의 Current Tick 경계와 인터페이스를 동기화했다. 검증 범위와 결과는 SA/SD 검토 보고서에 기록한다.

## 재구현 준비 확인 — 2026-12-06

TurnComplete는 Controller 내부의 회전 목표 달성 조건이다. 이동 구동부의 완료 회신이나 여섯 번째 외부 입력을 추가하지 않는다. 네 센서와 Current Tick의 5개 입력, Direction과 Clean의 2개 출력을 유지한다. 결정 근거와 검증 결과는 [재구현 준비 기록](../docs/reimplementation_preparation.md)을 참조한다.
