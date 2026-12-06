---
name: impl-tdd-development
description: Perform requirement-driven TDD for RVC.
---

# TDD Development

## Inputs
- premilinary_requirements.md
- artifacts/SA/event_list.md
- artifacts/SA/dfd_level_4_fsm.md

## Test Environment
- Use GoogleTest as the unit testing framework.
- Write unit tests in C++ using GoogleTest.
- Keep production code in C11.
- Use CMake to configure and build the project.
- Use GCC for C code and G++ for GoogleTest.
- Use CTest to execute the test suite.
- Enable coverage instrumentation for C code.

## Test Design
1. Identify testable requirements.
2. Extract events and expected responses
   from the Event List.
3. Derive state transition tests from FSM.
4. Derive functional tests from
   Process Specifications.
5. Define expected outputs for each test.
6. Maintain requirement-to-test traceability.


## Testing Constraints
- Use GoogleTest for unit testing.
- Use CMake for build configuration.
- Keep production code in C11.
- Write GoogleTest code in C++.
- Use CTest for test execution.

## TDD Workflow
1. Write a failing test using GoogleTest (RED).
2. Build the test using CMake.
3. Run the test using CTest and verify
   that it fails for the expected reason.
4. Implement minimal C11 code (GREEN).
5. Rebuild using CMake and run CTest.
6. Verify that the test passes.
7. Refactor the implementation.
8. Rerun all affected tests.
9. Repeat until required behavior is implemented.

## Test Coverage
- Require Statement coverage >= 90%, Branch coverage >= 90%, and MC/DC coverage >= 90%, each independently.
- Line coverage is supplementary and does not establish Statement coverage. Branch coverage does not establish MC/DC.
- Record the measured production-code scope, exclusions, numerator/denominator, tool versions/options, and raw evidence for each metric. If a metric cannot be measured, report it as unverified and do not claim the coverage gate passed.
- For MC/DC, retain condition independence pairs and decision outcomes linked to tests.
- Identify uncovered code.
- Add tests for missing behaviors.
- Generate a coverage report.

## Completion Criteria
- All required tests pass.
- Statement, Branch, and MC/DC coverage are each >= 90%, with measurement evidence.
- Every requirement has corresponding
  verification evidence.
- Human approval is obtained.

## Reimplementation Preparation

- Read `docs/reimplementation_preparation.md` and the current requirements clarifications before designing tests. Documentation-only requests do not authorize starting the TDD workflow.
- Keep TurnComplete internal. Test seams must not turn it into a public input; resolve the internal completion mechanism through reviewed design first.
- Record important decisions with sources, observations, reasons, and executed verification results/limitations in the preparation record.
