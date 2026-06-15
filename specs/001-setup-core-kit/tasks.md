# Tasks: Agent Core Kit

**Input**: Design documents from `specs/001-setup-core-kit/`

**Prerequisites**: [plan.md](plan.md) (required), [spec.md](spec.md) (required for user stories), [research.md](research.md), [data-model.md](data-model.md), [contracts/public_api.md](contracts/public_api.md)

**Tests**: Included as unit and integration testing gates to verify connectivity and ReAct loop correctness.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Includes exact file paths in descriptions

## Path Conventions

- **Single project (src-layout)**: `src/my_agent_core/`, `tests/` at repository root

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization, dependency declaration, and linter setup

- [ ] T001 Create `pyproject.toml` file at repository root with Python 3.14+ target, uv metadata, and Hatchling build backend
- [ ] T002 Initialize `uv` project virtual environment and install dependencies (`openai`, `mcp`, `pydantic`)
- [ ] T003 [P] Configure Ruff linting and formatting parameters in `pyproject.toml` at repository root

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core directory setup and shared Pydantic data schemas

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T004 Create `src/my_agent_core/__init__.py` file to initialize package root
- [ ] T005 Implement Pydantic (v2) data models (`ModelConfig`, `LLMClientConfig`, `ToolDefinition`, `ChatMessage`, `AgentState`, `AgentStepResult`) in `src/my_agent_core/schemas.py`

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Local LLM Client with Role-Based Routing (Priority: P1) 🎯 MVP

**Goal**: Implement LocalLLMClient pointing to local LM Studio (http://localhost:1234/v1) with role-based routing

**Independent Test**: Initialize client with mapping for "coder" and "general" roles, verify requests are routed to correct models on local port.

### Tests for User Story 1

- [ ] T006 [P] [US1] Create unit test suite for LocalLLMClient in `tests/unit/test_client.py` using mock OpenAI responses

### Implementation for User Story 1

- [ ] T007 [US1] Implement LocalLLMClient wrapping openai.AsyncOpenAI client with role routing in `src/my_agent_core/client.py`
- [ ] T008 [US1] Run client unit tests in `tests/unit/test_client.py` and verify all tests pass

**Checkpoint**: User Story 1 is fully functional and testable independently.

---

## Phase 4: User Story 2 - MCP and Native Tool Execution (Priority: P1)

**Goal**: Implement MCPConnector wrapping Anthropic mcp client and handling tool discovery/execution

**Independent Test**: Connect to a dummy stdio MCP server, list its tools, and invoke a tool.

### Tests for User Story 2

- [ ] T009 [P] [US2] Create unit test suite for MCP client in `tests/unit/test_mcp_client.py` using mock stdio transports

### Implementation for User Story 2

- [ ] T010 [US2] Implement MCPConnector class supporting stdio and SSE transport protocols in `src/my_agent_core/mcp_client.py`
- [ ] T011 [US2] Run MCP client unit tests in `tests/unit/test_mcp_client.py` and verify all tests pass

**Checkpoint**: User Story 2 is fully functional and testable independently.

---

## Phase 5: User Story 3 - ReAct Agent Execution Loop (Priority: P1)

**Goal**: Implement BaseAgent running the ReAct execution loop using native and MCP tools

**Independent Test**: Initialize agent, register a native calculator tool, send a prompt requiring calculation, and verify final answer.

### Tests for User Story 3

- [ ] T012 [P] [US3] Create integration test suite for the ReAct loop and tool execution in `tests/integration/test_agent_flow.py`

### Implementation for User Story 3

- [ ] T013 [US3] Implement BaseAgent with ReAct loop, XML action block parsing, and tool execution dispatch in `src/my_agent_core/agent.py`
- [ ] T014 [US3] Export key public API classes in package file `src/my_agent_core/__init__.py`
- [ ] T015 [US3] Run agent integration tests in `tests/integration/test_agent_flow.py` and verify all tests pass

**Checkpoint**: All user stories are independently functional and integrated.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Provide usage examples, packaging checks, and final verification

- [ ] T016 [P] Create an end-to-end demo script in `examples/e2e_demo.py` demonstrating client setup, tool registration, and running agent ReAct loop
- [ ] T017 Verify package installation in editable mode using `uv pip install -e .` at repository root
- [ ] T018 [P] Add developer guides, install instructions, and API references to `README.md` at repository root
- [ ] T019 Run complete test suite and code linting/formatting checks at repository root

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: Can start immediately.
- **Foundational (Phase 2)**: Depends on Setup completion. Blocks all user stories.
- **User Stories (Phases 3-5)**: Depend on Foundational completion.
  - User Story 1 (P1) and User Story 2 (P1) are independent of each other and can be worked on in parallel.
  - User Story 3 (P1) integrates the client and tool execution systems, thus it depends on User Story 1 and User Story 2 completion.
- **Polish (Phase 6)**: Depends on all user stories being completed.

```mermaid
graph TD
    T001-T003[Phase 1: Setup] --> T004-T005[Phase 2: Foundational]
    T004-T005 --> T006-T008[Phase 3: User Story 1]
    T004-T005 --> T009-T011[Phase 4: User Story 2]
    T006-T008 --> T012-T015[Phase 5: User Story 3]
    T009-T011 --> T012-T015
    T012-T015 --> T016-T019[Phase 6: Polish]
```

### Parallel Opportunities

- Phase 1 Setup tasks (`T001`, `T002`, `T003`) can run in parallel.
- Test suites (`T006` for US1, `T009` for US2) can be written in parallel.
- Phase 3 (User Story 1) and Phase 4 (User Story 2) can be implemented completely in parallel.
- Verification and documentation tasks (`T016`, `T018`) in the Polish phase can run in parallel.

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1 (Local Client)
4. Validate LLM Client connectivity and role-based routing offline
5. Move to Phase 4 & Phase 5 once LLM foundation is robust
