# Tasks: PDF to Markdown CLI

**Input**: Design documents from `/specs/001-pdf-to-markdown-cli/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: TDD方式 - テストを先に書き、失敗を確認してから実装

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3, US4)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/pdf_to_markdown/`, `tests/` at repository root

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create project structure per implementation plan in src/pdf_to_markdown/
- [x] T002 Initialize Python project with pyproject.toml (google-genai, pypdfium2, Pillow, click, pytest)
- [x] T003 [P] Create src/pdf_to_markdown/__init__.py with version info
- [x] T004 [P] Create tests/conftest.py with pytest fixtures
- [x] T005 [P] Configure .gitignore for Python project

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T006 [P] Create data models (InputSource, SourceType, Page, PageResult, PageStatus, ConversionResult, ConversionConfig) in src/pdf_to_markdown/models.py
- [x] T007 [P] Create Gemini client wrapper with API key validation in src/pdf_to_markdown/gemini_client.py
- [x] T008 Create PDF handler (pypdfium2) for page extraction in src/pdf_to_markdown/pdf_handler.py
- [x] T009 [P] Create image handler for directory processing in src/pdf_to_markdown/image_handler.py

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Single PDF Conversion (Priority: P1) 🎯 MVP

**Goal**: ユーザーが単一のPDFファイルを指定し、Markdown形式に変換して出力ファイルを取得できる

**Independent Test**: `pdf2md document.pdf` を実行し、`document.md` が生成されることを確認

### Tests for User Story 1 ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [x] T010 [P] [US1] Unit test for PDF page extraction in tests/unit/test_pdf_handler.py
- [x] T011 [P] [US1] Unit test for Gemini API markdown conversion in tests/unit/test_gemini_client.py
- [x] T012 [P] [US1] Unit test for markdown output with page markers in tests/unit/test_output.py
- [x] T013 [P] [US1] Unit test for converter orchestration in tests/unit/test_converter.py
- [x] T014 [US1] Integration test for full PDF to Markdown flow in tests/integration/test_cli.py

### Implementation for User Story 1

- [x] T015 [US1] Implement PDF page extraction (pypdfium2) in src/pdf_to_markdown/pdf_handler.py
- [x] T016 [US1] Implement Gemini API call with markdown prompt in src/pdf_to_markdown/gemini_client.py
- [x] T017 [US1] Implement markdown output writer with page markers (`<!-- Page N -->`) in src/pdf_to_markdown/output.py
- [x] T018 [US1] Implement converter orchestrating PDF→Image→Gemini→Markdown in src/pdf_to_markdown/converter.py
- [x] T019 [US1] Implement basic CLI entry point (INPUT argument only) in src/pdf_to_markdown/cli.py
- [x] T020 [US1] Add CLI entry point `pdf2md` in pyproject.toml

**Checkpoint**: MVP complete - `pdf2md document.pdf` produces `document.md`

---

## Phase 4: User Story 2 - Progress Feedback (Priority: P2)

**Goal**: ユーザーが変換処理中に進捗状況を確認できる

**Independent Test**: 複数ページのPDFを変換中に `[1/10] Processing page 1... done` 形式の進捗が表示される

### Tests for User Story 2 ⚠️

- [x] T021 [P] [US2] Unit test for progress callback in tests/unit/test_converter.py
- [x] T022 [US2] Integration test for progress output format in tests/integration/test_cli.py

### Implementation for User Story 2

- [x] T023 [US2] Add progress callback to converter in src/pdf_to_markdown/converter.py
- [x] T024 [US2] Implement progress display (`[N/Total] Processing page N...`) in src/pdf_to_markdown/cli.py
- [x] T025 [US2] Add completion summary (total pages, successful, failed) in src/pdf_to_markdown/cli.py

**Checkpoint**: Progress feedback works - users see page-by-page progress

---

## Phase 5: User Story 3 - Error Handling (Priority: P2)

**Goal**: ユーザーが問題発生時に何が問題かを理解し、対処方法を知ることができる

**Independent Test**: 存在しないファイルを指定すると `Error: File not found: xxx.pdf` が表示される

### Tests for User Story 3 ⚠️

- [x] T026 [P] [US3] Unit test for file validation errors in tests/unit/test_pdf_handler.py
- [x] T027 [P] [US3] Unit test for API error handling with retry in tests/unit/test_gemini_client.py
- [x] T028 [US3] Integration test for error messages in tests/integration/test_cli.py

### Implementation for User Story 3

- [x] T029 [US3] Implement input validation (file exists, valid PDF, API key set) in src/pdf_to_markdown/pdf_handler.py
- [x] T030 [US3] Implement 3-retry with exponential backoff (1s, 2s, 4s) in src/pdf_to_markdown/converter.py
- [x] T031 [US3] Implement partial output on page failures (`<!-- Page N: Conversion failed -->`) in src/pdf_to_markdown/output.py
- [x] T032 [US3] Add user-friendly error messages to stderr in src/pdf_to_markdown/cli.py

**Checkpoint**: Error handling works - users get actionable error messages

---

## Phase 6: User Story 4 - Output Customization (Priority: P3)

**Goal**: ユーザーが出力ファイルの保存先やファイル名を指定できる

**Independent Test**: `pdf2md document.pdf -o output/result.md` で指定パスに出力される

### Tests for User Story 4 ⚠️

- [x] T033 [P] [US4] Unit test for output path resolution in tests/unit/test_output.py
- [x] T034 [US4] Integration test for CLI output option in tests/integration/test_cli.py

### Implementation for User Story 4

- [x] T035 [US4] Implement output path resolution (default: same dir, .md extension) in src/pdf_to_markdown/output.py
- [x] T036 [US4] Add --output/-o option to CLI in src/pdf_to_markdown/cli.py
- [x] T037 [US4] Add --dpi option to CLI (default 300) in src/pdf_to_markdown/cli.py
- [x] T038 [US4] Add --retries/-r option to CLI (default 3) in src/pdf_to_markdown/cli.py
- [x] T039 [US4] Add --verbose/-v option to CLI in src/pdf_to_markdown/cli.py
- [x] T040 [US4] Add --help and --version options in src/pdf_to_markdown/cli.py

**Checkpoint**: Full CLI options available as per contracts/cli-interface.md

---

## Phase 7: User Story 5 - Image Directory Input (Priority: P3)

**Goal**: ユーザーがディレクトリパスを指定し、中の全画像ファイルをMarkdownに変換できる

**Independent Test**: `pdf2md ./scanned_pages/` で `scanned_pages.md` が生成される

### Tests for User Story 5 ⚠️

- [x] T041 [P] [US5] Unit test for image directory scanning in tests/unit/test_image_handler.py
- [x] T042 [US5] Integration test for directory input in tests/integration/test_cli.py

### Implementation for User Story 5

- [x] T043 [US5] Implement directory scanning (PNG/JPG/JPEG, sorted by filename) in src/pdf_to_markdown/image_handler.py
- [x] T044 [US5] Implement input type detection (PDF vs directory) in src/pdf_to_markdown/converter.py
- [x] T045 [US5] Update CLI to handle both PDF and directory inputs in src/pdf_to_markdown/cli.py

**Checkpoint**: Both PDF and image directory inputs work

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T046 [P] Remove code block wrappers (```markdown) from Gemini output in src/pdf_to_markdown/gemini_client.py (handled via prompt)
- [x] T047 [P] Add type hints to all modules
- [x] T048 Run all tests and ensure passing (52 tests passing)
- [ ] T049 Run quickstart.md validation manually
- [x] T050 Verify CLI help matches contracts/cli-interface.md

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational phase completion
- **Polish (Phase 8)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational - MVP, no dependencies
- **User Story 2 (P2)**: Depends on US1 converter structure
- **User Story 3 (P2)**: Depends on US1 converter structure
- **User Story 4 (P3)**: Depends on US1 CLI structure
- **User Story 5 (P3)**: Depends on US1 converter structure

### Within Each User Story

- Tests MUST be written and FAIL before implementation (TDD)
- Models before services
- Services before CLI integration
- Core implementation before integration

### Parallel Opportunities

- T003, T004, T005 can run in parallel (Setup)
- T006, T007, T009 can run in parallel (Foundational)
- T010, T011, T012, T013 can run in parallel (US1 tests)
- T021, T026, T027, T033, T041 can run in parallel (different story tests)

---

## Parallel Example: User Story 1 Tests

```bash
# Launch all tests for User Story 1 together:
Task: "Unit test for PDF page extraction in tests/unit/test_pdf_handler.py"
Task: "Unit test for Gemini API markdown conversion in tests/unit/test_gemini_client.py"
Task: "Unit test for markdown output with page markers in tests/unit/test_output.py"
Task: "Unit test for converter orchestration in tests/unit/test_converter.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: `pdf2md document.pdf` produces `document.md`
5. Deploy/demo if ready

### Incremental Delivery

1. Setup + Foundational → Foundation ready
2. User Story 1 → Test independently → MVP!
3. User Story 2 → Progress feedback added
4. User Story 3 → Error handling added
5. User Story 4 → CLI options added
6. User Story 5 → Directory input added
7. Each story adds value without breaking previous stories

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- TDD: Write tests first, ensure they fail, then implement
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
