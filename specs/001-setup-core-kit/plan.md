# Implementation Plan: Agent Core Kit

**Branch**: `001-setup-core-kit` | **Date**: 2026-06-15 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/001-setup-core-kit/spec.md`

## Summary

The "Agent Core Kit" is a lightweight, local Python library designed as a universal, reusable core for building autonomous AI agents. It implements a strict `src-layout` structure (`src/my_agent_core/`), is installable in editable mode via `uv` or `pip`, connects 100% offline to a local LM Studio instance, and natively supports both local standard Python tool execution and external Model Context Protocol (MCP) tool calling via stdio/SSE.

## Technical Context

**Language/Version**: Python 3.14+

**Primary Dependencies**: `openai`, `mcp` (official SDK), `pydantic` (v2)

**Storage**: N/A (Memory-based agent chat history and state)

**Testing**: `pytest` running entirely offline

**Target Platform**: Local PC / Developer Workstations

**Project Type**: Reusable Python Library

**Performance Goals**: N/A (Local millisecond execution latency for tool wrapping and ReAct steps)

**Constraints**: 100% offline-capable, local-first connectivity (LM Studio on `http://localhost:1234/v1`)

**Scale/Scope**: Reusable library with 4 main modules (`client.py`, `mcp_client.py`, `agent.py`, `__init__.py`) and an example script.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Principle | Status | Check Detail |
|---|---|---|---|
| 1 | Architectural Separation | PASS | Core library is structured under `src/my_agent_core/` (src-layout) and installable via `pip install -e .` or `uv`. |
| 2 | Offline/Local-first | PASS | Connection strictly to local LM Studio endpoint (`http://localhost:1234/v1`). No cloud APIs. |
| 3 | Tooling & MCP Support | PASS | Integrates Anthropic `mcp` SDK for stdio/SSE MCP server connections and executes native Python functions. |
| 4 | Strong Typing | PASS | All schemas, messages, and configurations validated using Pydantic (v2). |
| 5 | Modern Python & uv | PASS | Target Python 3.14+ and manage virtual environments and dependencies using `uv`. |

## Project Structure

### Documentation (this feature)

```text
specs/001-setup-core-kit/
├── plan.md              # This file (/speckit-plan command output)
├── research.md          # Phase 0 output (/speckit-plan command)
├── data-model.md        # Phase 1 output (/speckit-plan command)
├── quickstart.md        # Phase 1 output (/speckit-plan command)
└── tasks.md             # Phase 2 output (/speckit-tasks command - NOT created by /speckit-plan)
```

### Source Code (repository root)

```text
src/my_agent_core/
├── __init__.py          # Public API: LocalLLMClient, BaseAgent, MCPConnector
├── agent.py             # BaseAgent class with ReAct execution loop
├── client.py            # LocalLLMClient wrapping openai client with role-based routing
└── mcp_client.py        # MCPConnector wrapping Anthropic mcp client

tests/
├── integration/
│   └── test_agent_flow.py # End-to-end local tool and ReAct execution test
└── unit/
    ├── test_client.py
    └── test_mcp_client.py

examples/
└── e2e_demo.py          # End-to-end example of initializing client, registering tools, and running agent
```

**Structure Decision**: Option 1: Single project (src-layout) inside `src/my_agent_core/` as defined in the Project Structure.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No constitution violations detected.
