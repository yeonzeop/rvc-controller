# RVC Controller

SD 기반 자동 청소 제어기(C11/GCC). [설계](SD/structure_chart.md), [구현 추적성](artifacts/Implementation/module_traceability.md), [테스트·커버리지 보고서](artifacts/Implementation/test_report.md).

```sh
cmake -S . -B build \
  -DCMAKE_C_COMPILER=/opt/homebrew/bin/gcc-16 \
  -DCMAKE_CXX_COMPILER=/opt/homebrew/bin/g++-16 \
  -DRVC_GTEST_ROOT=/opt/homebrew/opt/googletest
cmake --build build -j 4
ctest --test-dir build --output-on-failure
python3 tools/coverage.py --gcov /opt/homebrew/bin/gcov-16
python3 tools/validate_implementation.py
```

위 경로는 검증한 macOS 환경이다. GCC/G++와 대응 gcov, CMake, Python 3, AST 검사용 Clang, 소스를 포함한 GoogleTest 설치가 필요하다. CMake는 GoogleTest 소스를 G++로 직접 빌드한다.

생산 산출물은 `build/librvc.a`와 `rvc_entry`의 main object다. 실제 실행에는 `src/platform_internal.h` 계약을 만족하는 HW backend를 연결해야 한다. 테스트 대역은 제품에 포함하지 않는다. 외부 완료 입력·고정 회전 시간은 없으며 실제 회전 진행 각도와 목표로 내부 완료를 판정한다.

Statement/Branch/MC/DC 각각 90%가 독립 통과 기준이다. 전체 생산 코드 6개 파일을 측정하며 MC/DC 조건별 실행 쌍을 보존한다. 실제 HW 동작과 웹 시스템 테스트는 아직 검증하지 않았다.
