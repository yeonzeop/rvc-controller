# SD 검토 보고서

작성일: 2026-11-15. 상태: **SD 승인 완료 (2026-11-16)**. 사용자가 SD 승인 및 TDD 진행 질문에 “진행하세요”로 답변했다. 이는 기존 구현 당시의 승인 이력이다. 2026-11-27 Current Tick 개정본에서는 설계 동기화까지만 수행했다. 시스템 테스트 단계 승인은 별도다.

## 산출물

1. [Transform Analysis](transform_analysis.md): 입력 해석, 중앙 판단, 출력 전달의 영역 및 실제 DFD 흐름을 기준으로 한 경계.
2. [Structure Chart](structure_chart.md): Main → Controller 아래 14개 함수의 호출 계층, 모듈 책임, 입력/반환/제어 계약, 상태 소유, 출력 순서 및 SA 추적성.

## 핵심 설계 결정

- 센서는 한 snapshot으로 읽고 장애물·먼지 해석에 같은 값을 사용한다.
- Controller가 실행을 조정하고 AdvanceFSM이 정책을 판단한다. FSM 상태는 외부 모듈에 노출하지 않는다.
- 전방 장애물만 회피를 유발한다. 한쪽이 비면 그쪽, 양쪽이 비면 우 90도, 양쪽이 막히면 제자리 180도다.
- 회전 중에는 센서 평가를 건너뛰고 회전을 유지한다. 회전 완료 후 새 snapshot을 얻어 전방을 재확인한다.
- 내부 begin_turn 제어 정보로 회전 시작과 유지를 구분한다. 같은 방향으로 연속 회전하는 경우도 새 동작으로 시작할 수 있다.
- 강화 기간은 호출 횟수가 아닌 3 Tick 경과로 판단한다. Boost에서는 먼지를 재판단하지 않고 Normal 복귀 후 다시 평가한다.
- 청소 중단을 회전 명령보다 먼저 출력한다. 최종 판단 결과만 출력하여 재회피 중 잠깐 청소/전진하는 중간 출력을 방지한다.
- 외부 Current Tick은 ReadProgress의 Progress.now_tick 반환 → Controller → AdvanceFSM 경로로 전달한다. 시간 취득은 Afferent, 경과 계산·만료 판단은 Central 책임이다. 회전 완료 추상화는 기존 계약으로 유지한다.

## 검증

[SD 정적 점검 스크립트](validation/validate_sd.py)와 [실행 결과](validation/results.json)를 제공한다. 점검 범위는 호출 트리, 모듈 책임/인터페이스 일치, 12개 SA 프로세스의 이름·매핑, 모든 모듈의 역추적, 변환 경계, 문서 링크다. 실행 결과: **97개 정적 점검 통과, 실패 0개** (2026-11-27 Current Tick 변환 경계·반환·인수 추적 검사 포함).

[SA 구조 점검](../SA/validation/results.json)도 승인 상태 표기 변경 이후 재실행했다. Current Tick 입력 경계, 강화 시작 시각 저장 및 경과 계산 추적성을 갱신했다. 청소 상태 전이·회피 우선순위와 모듈 호출 계층은 유지했다.

문서 검토로 FSM의 초기 상태, 회전 중 감지 무시, 회전 후 재평가, 3 Tick 만료, 먼지 재감지, 장애물 우선순위 및 물걸레 범위를 대조했다. 이 검토는 실행 테스트나 형식적 FSM 증명이 아니다. Mermaid 렌더링, C 컴파일, 단위/시스템 테스트는 수행하지 않았다.

## 남은 범위 및 승인

이번 요청의 Current Tick 관련 SA–SD 불일치는 정리했다. TurnComplete를 외부 경계 흐름으로 표현하는 문제는 이번 개정에 포함하지 않았다. 실제 Tick의 초 단위 주기, 회전의 물리적 수행/완료 검출, 180도 회전의 시계/반시계 방향은 승인된 SA와 같이 HW 범위 밖으로 둔다. 이러한 세부사항을 시스템 요구로 임의 확정하지 않았다.

SD 승인 후 요구사항과 승인 SA/SD에서 테스트를 도출하여 TDD의 Red–Green–Refactor를 수행하고 C11/GCC로 구현한다. 이번 개정에서는 설계 문서 및 문서 정적 점검 도구만 수정했으며 생산 코드는 변경하지 않았다.

승인 근거: [AGENTS.md](../../AGENTS.md)의 “Do not proceed to TDD without human approval.” 및 [sd-structured-chart 스킬](../../.agents/skills/sd-structured-chart/SKILL.md)의 같은 지침. 승인 이력: 2026-11-15의 “네.”는 SA 승인 및 SD 진행, 2026-11-16의 “진행하세요”는 제시된 SD 승인 및 TDD 구현 진행을 허용했다.


## Current Tick 개정 요약 — 2026-11-27

- SA의 Current Tick과 SD의 Progress.now_tick을 명시적으로 대응시켰다.
- 정보 교환 도식에 ReadProgress의 Tick 반환과 Controller의 AdvanceFSM 전달을 추가했다. 함수 호출 도식은 기존 14개 모듈/13개 호출 관계를 유지한다.
- 같은 평가의 동일 시각 사용, 반복 호출과 Tick 증가의 구별, 시작 시각 저장과 경과 차이 계산을 명시했다.
- 개정본을 재구현 기준으로 검토할 수 있도록 준비했다. 새 구현/TDD 승인을 받았다고 기록하지 않는다.
