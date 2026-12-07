# RVC 재구현 준비 기록

기록일: 2026-12-06 (Asia/Seoul). 범위: 요구사항·SA·SD·관련 스킬의 문서 정리. 이번 사용자 지시는 생산 코드 구현이나 TDD 착수를 허용하지 않는다. 과거 SA/SD 승인 기록은 보존하되 현재 개정본의 구현 승인으로 재사용하지 않는다.

## 기준과 확인 자료

요구사항은 [원문](preliminary_requirements.md)과 [보완 기록](../SA/requirements_clarifications.md)을 함께 적용한다. [AGENTS.md](../AGENTS.md)의 SA → SD → 승인 후 TDD → 시스템 테스트 순서를 유지한다. 이번 확인 시 저장소에는 생산 C 소스, 빌드 구성, 단위 테스트, 시뮬레이터가 없었으며 새로 만들지 않았다.

- SA: [Event List](../SA/event_list.md), [Context](../SA/context_diagram.md), [DFD 0](../SA/DFD/dfd_level_0.md), [DFD 1](../SA/DFD/dfd_level_1.md), [DFD 2](../SA/DFD/dfd_level_2.md), [DFD 3](../SA/DFD/dfd_level_3.md), [FSM](../SA/DFD/dfd_level_4_fsm.md), [사전](../SA/data_dictionary.md), [프로세스 명세](../SA/process_specification.md), [검토 보고서](../SA/review_report.md).
- SD: [Transform Analysis](../SD/transform_analysis.md), [Structure Chart](../SD/structure_chart.md), [검토 보고서](../SD/review_report.md).
- 스킬: 저장소 `skills/`의 SA 5종, SD, TDD, C 구현, 시스템 테스트 스킬을 읽었다. 이번 수정은 아래 결정과 관련된 스킬 지침으로 한정한다.

## 결정 기록

### D-01 — TurnComplete를 내부 조건으로 유지

- 근거 문서: 사용자 지시(2026-12-06), 보완 요구사항 Q3/Q4, FSM의 경계와 내부 상태, 사전의 `TurnComplete / Internal condition` 정의.
- 관찰 결과: Context와 DFD의 외부 입력은 네 센서와 Current Tick뿐이다. 반면 Event List와 과거 검토 보고서는 TurnComplete 경계 결정을 유보했고, SD의 ReadProgress는 완료 정보를 “실행 환경에서 취득”한다고 기술하여 외부 입력으로 해석될 여지가 있었다.
- 결정·변경 이유: TurnComplete는 선택한 90도/180도 목표 각도 달성의 내부 조건이다. SA 설명과 SD 책임·인터페이스 문구를 일치시킨다. Progress.turn_complete는 모듈 간 내부 제어 정보로 유지하며 외부 API, 센서, 시뮬레이터 입력 필드로 노출하지 않는다. Current Tick은 외부 입력으로 유지한다. 호출 계층, FSM 전이, 회전 중 센서 무시 및 완료 후 새 묶음 재평가는 바꾸지 않는다.
- 미정 사항: 내부 완료 판정 방법과 이를 검증할 내부 테스트 경계는 아직 정의되지 않았다. 현재 문서만으로 구현 준비가 완전히 끝났다고 볼 수 없다. Current Tick만으로 회전 각도를 알 수 있다고 가정하거나 1 Tick 회전, 각속도, 완료 센서를 추가하지 않는다. 다음 설계 검토에서 구체화하고 근거와 승인 범위를 기록한다.
- 검증 결과: 기존 검증기의 DFD balancing·입출력·FSM 구조·SD 호출 관계 점검과 변경 문구 검토로 확인한다. 실행 결과는 아래 V-01/V-02/V-03에 기록한다. 이 검증은 실제 회전 완료 알고리즘의 동작 증명이 아니다.

### D-02 — 세 커버리지 목표를 각각 90% 이상으로 명시

- 근거 문서: 사용자 지시(2026-12-06), [Testing Policy](../AGENTS.md), [TDD 스킬](../skills/impl-tdd-development/SKILL.md), [C 구현 스킬](../skills/impl-c-implementation/SKILL.md).
- 관찰 결과: 기존 지침은 측정·보고를 요구했고 스킬은 line/branch 측정만 요구했다. Statement·MC/DC와 각 90% 기준은 없었다.
- 결정·변경 이유: Statement >= 90%, Branch >= 90%, MC/DC >= 90%를 독립적인 완료 기준으로 추가한다. 평균값으로 판정하거나 line coverage를 Statement로, Branch를 MC/DC로 대체하지 않는다. AGENTS, 보완 요구사항, SD 준비 기준과 TDD/C 구현 스킬에 반영한다.
- 검증 결과: 문서 대조로 세 기준의 일치를 확인한다(V-03). 현재는 생산 코드와 테스트가 없으므로 세 수치 모두 **미측정**이며 0%나 달성으로 보고하지 않는다. 측정 도구 지원 여부도 미검증이다.

### D-03 — 중요한 결정의 증거와 검증 한계를 함께 기록

- 근거 문서: 사용자 지시(2026-12-06), AGENTS의 추적성·단계 승인·실행 없는 검증 성공 주장 금지, SA/SD 검토 보고서.
- 관찰 결과: 기존 문서에는 결정과 일부 승인·검증 이력이 있지만, 중요한 결정마다 근거·관찰·변경 이유·검증 결과를 남기는 공통 의무는 없었다.
- 결정·변경 이유: 이 문서를 결정 기록의 시작점으로 삼고 AGENTS와 수정 대상 스킬에서 연결한다. 이후 중요한 결정에도 아래 양식을 적용한다. 정적 문서 검사, 실행 테스트, 사람의 승인을 서로 구분하여 기록한다.
- 검증 결과: D-01부터 D-04까지 근거·관찰·이유·검증 항목을 기록했다. 과거 승인과 이번 문서 정리 허용 범위를 구분했으며 구현·단위/시스템 테스트는 시작하지 않았다(V-03).

### D-04 — 기존 산출물 위치를 보존하고 참조를 복구

- 근거 문서: AGENTS의 산출물 위치 규칙, SA/SD 검토 보고서, 저장소 파일 목록, SA/SD 정적 검증기.
- 관찰 결과: 실제 파일은 `SA/`, `SD/`, `skills/`에 있고 지침·스킬에는 `artifacts/SA/`, `artifacts/SD/`, `.agents/skills/`가 남아 있다. 수정 전 SA 검증은 137/137 통과했으나 SD는 97개 중 95개만 통과했다. 실패는 SD 검토 보고서의 `../../AGENTS.md`, `../../.agents/skills/sd-structured-chart/SKILL.md` 두 링크다. SA의 원문 요구사항 링크도 현재 폴더 깊이와 맞지 않았다.
- 결정·변경 이유: 문서 정리 범위에서 기존 폴더를 이동·복제하지 않고 실제 위치를 가리키도록 링크와 실행 명령을 복구한다. 이번 작업의 기존 산출물 읽기·수정 위치 해석을 AGENTS에 명시한다. 새 단계 산출물의 `artifacts/` 저장 지침은 유지하며 향후 이동 시 링크·검증 경로도 함께 갱신해야 한다.
- 경로 해석: 스킬의 `premilinary_requirements.md`는 `docs/preliminary_requirements.md`, `process_specifications.md`/`Process_Specifications.md`는 `SA/process_specification.md`, `artifacts/SA/dfd_level_4_fsm.md`는 `SA/DFD/dfd_level_4_fsm.md`, `artifacts/SA/Structure_Chart.md`는 `SD/structure_chart.md`를 읽는다. SD 템플릿 실제 이름은 `skills/sd-structured-chart/templates/structured-chart.md`다. 원본 파일의 일괄 이동·이름 변경은 수행하지 않았다.
- 검증 결과: 수정 전 실패를 위에 보존하고, 수정 후 링크 검사와 SA/SD 재실행 결과를 V-01/V-02/V-03에 기록한다. 기존 검증기 소스와 기대 모델은 수정하지 않는다.

## 향후 커버리지 측정 계약

대상은 승인 설계에 따라 재구현하는 생산 C 코드다. 테스트 코드·테스트 프레임워크·시뮬레이터 UI를 생산 코드 수치에 섞지 않는다. 측정 대상 파일과 제외 파일·사유, 사용 도구/컴파일러 버전·옵션, 실행 명령과 원시 결과를 보고서에 남긴다. 생산 코드 제외는 수치 달성을 위한 수단으로 삼지 말고 근거와 검토 결과를 기록한다.

| 지표 | 보고할 증거 | 통과 기준 | 현재 결과 |
|---|---|---|---|
| Statement | 실행된 실행 가능 문장 수 / 전체 실행 가능 문장 수, 소스 위치 대응 | 90% 이상 | 미측정 |
| Branch | 실행된 분기 결과 수 / 전체 분기 결과 수, 미실행 분기 목록 | 90% 이상 | 미측정 |
| MC/DC | 각 원자 조건이 결정 결과에 독립적으로 영향을 준다는 테스트 쌍으로 입증한 조건 의무 수 / 전체 조건 의무 수, 결정·조건·테스트 쌍 매핑 | 90% 이상 | 미측정 |

측정 전 각 도구의 집계 단위와 분모가 위 의미에 맞는지 확인한다. MC/DC 방식과 단락 평가 처리, 분모가 0인 경우의 표기·판정 방법도 기록한다. 도구가 내보내는 line/condition/branch 이름만으로 다른 지표의 달성을 추정하지 않는다. 지원하지 않는 지표는 미검증으로 남기고 대체 도구 또는 검토 가능한 증거 방법을 확정한다. 방법 선택·환경 구성은 후속 작업이며 이번에는 수행하지 않았다.

모든 필수 테스트 통과와 세 커버리지 목표 달성은 별도의 조건이다. 수치만으로 요구사항 충족을 주장하지 않는다. 향후 단위 테스트는 요구사항·승인 SA/SD에서 도출하고 Red–Green–Refactor 결과와 요구사항-테스트 연결을 남긴다. 시스템 테스트는 해당 단계 승인 후 실제 C 제어기를 사용하는 웹 시뮬레이터에서 수행한다.

## 검증 기록 — 이번 문서 변경

| ID | 실제 수행 항목 | 결과 및 한계 |
|---|---|---|
| V-01 | `python3 SA/validation/validate_sa.py` | 수정 전·후 모두 **137/137 통과, 실패 0**. 구조 점검이며 동작 테스트가 아니다. |
| V-02 | `python3 SD/validation/validate_sd.py` | 수정 전 95/97 통과, 링크 2개 실패. 수정 후 **100/100 통과, 실패 0**. 준비 문서 링크 3개가 추가되어 점검 수가 증가했다. 호출·문서 추적성 점검이다. |
| V-03 | 문서 대조, Markdown 로컬 링크 검사, 수정 스킬의 `quick_validate.py`, `git diff --check`, 변경 파일 범위 확인 | 로컬 링크 **79개 통과**, 수정 스킬 **5개 통과**. CRLF를 줄 끝으로 인정한 diff 검사 통과. 변경은 Markdown 22개와 SD 문서 정적 검증 결과 JSON 1개에 한정한다. 생산 코드·검증기 소스·기대 모델 변경 없음. |

V-03 실행 상세: `python3` 인라인 검사에서 AGENTS/README 및 SA·SD·docs·skills 아래 Markdown의 상대 링크를 `pathlib`로 확인했다. 스킬 검증은 `PYTHONPATH=/private/tmp/rvc-doc-validation-deps python3 /Users/yeonzeop/.codex/skills/.system/skill-creator/scripts/quick_validate.py skills/<스킬명>`을 수정한 5개 스킬에 각각 실행했다. 최초에는 `ModuleNotFoundError: yaml`로 실행이 막혔고, 승인된 임시 폴더에 PyYAML 6.0.4를 설치한 뒤 모두 통과했다. 저장소 의존성 파일은 추가하지 않았다. 기본 `git diff --check`는 기존 CRLF 파일의 추가 행을 공백 오류로 표시했다. 기존 줄바꿈을 보존하고 `git -c core.whitespace=blank-at-eol,blank-at-eof,space-before-tab,cr-at-eol diff --check`로 재검사하여 통과했다. Git 설정은 변경하지 않았다.

Mermaid 렌더링, C 컴파일, 단위/시스템 테스트, 커버리지 측정은 이번에 수행하지 않았다. 과거 JSON 결과와 승인 기록은 이번 실행의 증거나 신규 구현 승인으로 대신 사용하지 않는다.

## 다음 작업의 선행 조건

1. 내부 TurnComplete 판정과 내부 테스트 경계를 구체화하고 SA/SD 일관성을 검토한다. 외부 완료 입력 추가는 이번 기준과 충돌하므로 대안으로 채택하지 않는다.
2. 세 커버리지 지표를 실제로 측정할 방법·범위·환경을 검토하고 증거 수집 방법을 정한다.
3. 개정 SA/SD 및 미정 항목 해결 내용을 사람에게 제시하고 TDD/재구현 착수 승인을 받은 뒤 다음 단계로 진행한다. 이번 문서 커밋은 해당 승인을 뜻하지 않는다.

## 후속 결정 기록 양식

- 결정 ID / 날짜 / 승인 또는 요청 근거:
- 근거 문서와 해당 절:
- 관찰 결과(문서 내용, 실행 명령, 실제 출력):
- 결정·변경 내용과 이유:
- 영향받는 산출물과 추적 관계:
- 검증 명령·결과·한계(미실행이면 명시):
- 미정 사항과 후속 검토/승인 상태:

## 구현 요청 검토 — 2026-12-07

### D-05 — 신규 구현 승인과 미정 설계의 구분

- 요청 근거: 사용자가 현재 SD 기반 구현, Statement/Branch/MC/DC 각각 90% 이상, 기능별 커밋을 요청했다. 이는 2026-12-06 문서 정리 범위를 넘어서는 신규 구현 요청이다. 과거 승인을 재사용하지 않는다.
- 근거 문서: Structure Chart §4/5/7/10, 요구사항 보완 Q3/Q4 및 재구현 준비 기준, D-01, C 구현 스킬의 Reimplementation Baseline.
- 관찰: SD의 ReadProgress에는 내부 회전 완료 판정 방법이 명시적으로 미정이다. 외부 Current Tick과 네 Boolean 센서만으로 실제 각도 도달을 도출할 수 있는 계약은 없다.
- 결정: 사용자에게 구현 허용 자체를 다시 묻지 않는다. 미정인 내부 회전 실행 계약만 구체화하여 확인한다. 고정 회전 시간이나 외부 완료 입력을 임의로 구현하지 않는다.
- 검토 제안(아직 승인/구현되지 않음): 추상 출력 포트 내부의 회전 실행부가 현재 회전의 목표 각도와 실제 실행 진행량을 소유한다. 새 Left/Right는 90°, TurnAround는 180° 목표를 설정하고 이전 완료 상태를 폐기한다. 유지 명령은 진행량을 초기화하지 않는다. ReadProgress는 현재 동작의 진행량이 목표 이상인지 판정하며, Current Tick을 각도로 변환하지 않는다. 실행 진행량을 획득하는 HW 세부 구현은 R6 범위 밖으로 유지한다.
- 내부 테스트 경계 제안: 회전 실행부 대역을 내부 링크 경계에만 연결하여 목표 미달/도달/초과, 같은 방향 재시작, 유지 시 진행 보존을 검증한다. public API 및 시뮬레이터 입력에 turn_complete나 테스트용 진행량 입력을 추가하지 않는다. 대역 검증으로 실제 HW 회전 완료를 증명했다고 주장하지 않는다. 이 제안을 채택하면 SD의 내부 의존 관계와 범위도 명시한 후 구현한다.
- 검증: `python3 SA/validation/validate_sa.py` 137/137 통과, `python3 SD/validation/validate_sd.py` 100/100 통과. 문서 구조 검사이며 실행 동작·미정 설계 해결의 증거는 아니다.
- 환경 확인: `/opt/homebrew/bin/gcc-16 --version`은 GCC 16.2.0, `cmake --version`은 4.4.5. GoogleTest 1.18.0 설치 파일을 확인했다. `/opt/homebrew/bin/gcov-16 --help`에서 `--conditions`가 masking MC/DC를 제공함을 확인했다. 실제 계측 빌드, G++/GoogleTest 링크 호환성, Statement 집계 방법과 MC/DC 독립성 테스트 쌍 수집은 아직 검증하지 않았다.
- 상태: 내부 회전 실행 계약에 대한 사용자 답변 대기. 생산 코드, TDD 및 시스템 테스트 미실행. 세 커버리지 모두 미측정이며 목표 달성으로 보고하지 않는다.

### D-06 — 회전 내부 계약 및 TDD 착수

- 근거: 신규 구현 요청과 후속 “외부 완료 입력과 고정 회전 시간은 추가하지 말아줘.” 지시, D-05의 제안, Q3/Q4/R6.
- 결정: D-05 제안을 위 제약 안에서 구체화하여 SD에 내부 실행 각도와 목표의 비교, 새 동작 초기화, 유지 계약, HW 제외 범위를 명시했다. 공개 완료 입력·고정 시간·호출 수 기반 완료는 구현하지 않는다. HW 구현 대신 내부 링크 대역을 사용하며 그 검증 한계를 보고한다.
- 도구: GCC/G++ 16.2.0, CMake 4.4.5, GoogleTest 1.18.0 소스를 G++로 빌드한다. 설치된 사전 빌드 라이브러리의 C++ ABI 혼용을 피한다.
- 실행: 센서 기능의 GoogleTest/CTest RED에서 9개 중 8개가 예상대로 실패했다(상수 반환 스텁). 실제 네 입력 조합 해석을 구현한 후 GREEN 결과를 evidence/green-sensors.log에 보존한다. 로그 위치는 artifacts/Implementation/evidence/다.
- 미검증: HW 동작, 웹 시스템 테스트 및 최종 커버리지. 이후 기능별 실행 기록으로 보완한다.

### D-07 — FSM 및 강화 시간 구현

- 근거: Q1–Q7, FSM 전이표, SD §7. 방향 선택과 FSM 상태 갱신/계획 분리를 별도 함수로 유지했다.
- 결정: 회전 미완료는 Evaluation 없이 처리한다. 회전 완료/강화 만료 뒤 같은 센서 묶음의 Normal 평가를 수행한다. 비감소·비래핑 uint64_t Tick 계약에 따라 차이를 계산하여 덧셈 오버플로를 피한다. 재귀와 시간 증가를 추가하지 않는다.
- 실행: `cmake --build build -j 4`, `ctest --test-dir build --output-on-failure`. RED에서 신규 12개 중 11개 실패, GREEN에서 전체 21개 통과. evidence/red-fsm.log와 green-fsm.log에 보존했다.
- 한계: 현재 실행 결과는 단위 기능 증거이며 최종 커버리지 및 시스템 테스트 결과가 아니다. 별도 리팩터 변경은 필요하지 않아 함수 경계·중복 없는 공통 Normal 평가를 검토하고 전체 회귀를 실행했다.

### D-08 — 내부 포트, 출력 순서 및 Controller 실행

- 근거: SD 14개 모듈의 호출 계층·순서 및 내부 회전 계약, Q3/Q4/Q6/Q7/Q8.
- 결정: ReadProgress는 내부 실행 각도가 방향별 목표 이상인지 판단한다. Current Tick은 같은 주기에 한 번만 취득한다. Turning 미완료에는 snapshot을 취득하지 않는다. Off 출력은 청소 중단 후 회전, Normal/Boost는 전진 후 청소 순서다. 내부 실행부의 새 회전 초기화/유지 계약은 테스트 대역에서 검증하고 물리 구현은 R6에 따라 제공하지 않는다.
- Main은 종료 정책 없이 Controller 호출을 반복한다. 단위 테스트에서는 동일 main.c의 심볼만 변경하여 GoogleTest 진입점과 충돌을 피하고, 세 주기 후 내부 대역에서 longjmp로 테스트에 복귀한다. 제품 종료 기능은 추가하지 않는다.
- 실행: RED 통합 테스트 신규 13개 모두 실패 후 GREEN 전체 34개 통과. Main RED 1개 실패 후 GREEN 전체 35개 통과. `cmake --build build -j 4`, `ctest --test-dir build --output-on-failure` 및 evidence/{red,green}-{integration,main}*.log 참조.
- 검토/리팩터: 완료 비교를 명시적 if로 표현하여 목표 도달 여부의 양쪽 결과를 계측하고 미완료 기본값을 유지했다. 전체 회귀를 재실행했다. 생산 C 소스에 테스트용 상태 초기화/완료 주입 API는 없다.
- 한계: 제공 빌드 산출물은 controller 정적 라이브러리와 실제 main 진입점 object다. 실행 가능한 HW 제품에는 내부 backend 구현이 필요하다. 단위 통합 테스트는 웹 기반 시스템 테스트를 대신하지 않는다.

### D-09 — 세 지표의 독립 측정과 검증 도구

- 근거: D-02의 측정 계약, impl-tdd-development/C 구현 스킬, 사용자 각 90% 지시.
- 관찰: GCC는 line/branch/condition outcomes를 제공하지만 line 분모는 Statement 분모가 아니며, Boolean 초기화의 단일 비교는 CFG 조건 의무에 나오지 않는다.
- 결정: Clang AST에서 생산 구문 분모를 별도 구성하고 고유 소스 행을 GCC 실행 횟수와 연결한다. masking MC/DC는 실제 결정/조건 벡터의 독립 실행 쌍을 별도 보존하고 GCC의 기본 MC/DC 결과와 함께 대조한다. 컴파일러 CFG에 나타나지 않은 turning 비교 초기화까지 포함한다. 지원하지 않는 구문·매핑·논리식은 성공으로 추정하지 않고 실패한다. 구체적 정의/제외/도구 옵션은 artifacts/Implementation/test_report.md에 기록한다.
- 도구 보완: 첫 AST 실행은 stdbool.h의 bool 매크로 expansion 위치를 처리하지 못해 실패했다(evidence/coverage-tool-initial-failure.log). expansionLoc을 사용하도록 수정했다. 호출 관계 검사에서는 for(;;)의 빈 AST 슬롯에 kind가 없어 최초 실패했으며 빈 슬롯을 건너뛰도록 수정했다. 해당 실패는 제품 테스트 실패가 아니다. MC/DC 쌍 선택기의 긍정/부정/마스킹 경계를 별도 Python 테스트 8개로 검증했다.
- 실행: coverage.py의 깨끗한 gcda 재측정에서 Statement 61/61, Branch 34/34, MC/DC 18/18을 얻었다. GCC 원시 condition outcomes는 34/34이며 별도 비교 초기화를 포함한 18 조건 의무와 분모를 혼동하지 않는다. 소스 SHA-256 및 실행 원본은 coverage/에 보존한다. 도구 리팩터 후 전체 측정을 재실행한다.
- 추가 검토: 초기 상태가 Boost로 잘못 설정되어도 기존 초기 장애물/먼지 테스트가 통과할 수 있어, 전방·먼지가 없는 첫 주기의 Normal 출력 검증을 추가했다. 이는 기존 Q7 동작의 회귀 증거 보강이며 생산 기능 변경은 없다. 최종 36개 테스트를 원본과 추적 빌드에서 실행한다.
- 범위/한계: 생산 파일 6개 모두 포함. 테스트/검증 도구/GoogleTest는 제외하며 미구현 HW backend와 웹 시스템 테스트에 대한 수치를 주장하지 않는다. 인증된 측정 도구라는 주장도 하지 않는다. 단위 구현 검증 이후의 시스템 테스트 단계는 별도 승인 대상이다.


최종 검증(2026-12-07): `python3 tools/coverage.py`에서 원본 CTest **36/36**, 추적 빌드의 동일 테스트 **36/36**, Statement **61/61**, Branch **34/34**, MC/DC **18/18**을 재확인했다. `python3 tools/test_coverage.py`의 검증 도구 테스트 **8/8**, `python3 tools/validate_implementation.py`의 **14개 모듈 호출 관계 일치**, SA 정적 검사 **137/137**, SD 정적 검사 **102/102**(보고서 링크 2개 추가)가 통과했다. 보고서/README의 상대 파일 링크와 `git -c core.whitespace=blank-at-eol,blank-at-eof,space-before-tab,cr-at-eol diff --check`도 확인했다. 시스템 테스트·물리 HW 검증·Mermaid 렌더링은 미실행이다.
