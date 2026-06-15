<!--
SYNC IMPACT REPORT
- Version change: None -> 1.0.0
- List of modified principles:
  - PRINCIPLE_1: [PRINCIPLE_1_NAME] -> I. Architectural Separation & Reusability
  - PRINCIPLE_2: [PRINCIPLE_2_NAME] -> II. 100% Offline & Local-First Connectivity
  - PRINCIPLE_3: [PRINCIPLE_3_NAME] -> III. Native Tooling & MCP Support
  - PRINCIPLE_4: [PRINCIPLE_4_NAME] -> IV. Strong Typing and Schema Validation
  - PRINCIPLE_5: [PRINCIPLE_5_NAME] -> V. Environment Isolation & Modern Python Standards
- Added sections:
  - Tech Stack & Environment Constraints
  - Development & Quality Workflow
- Removed sections: None
- Templates requiring updates:
  - C:/Users/szyme/Documents/Coding/core_libraries/agentic-core-kit/.specify/templates/plan-template.md (✅ updated)
  - C:/Users/szyme/Documents/Coding/core_libraries/agentic-core-kit/.specify/templates/spec-template.md (✅ updated)
  - C:/Users/szyme/Documents/Coding/core_libraries/agentic-core-kit/.specify/templates/tasks-template.md (✅ updated)
- Follow-up TODOs: None
-->

# Agent Core Kit Constitution

## Core Principles

### I. Architectural Separation & Reusability
The project MUST maintain a strict separation between the core library code and the end-user application layer. The library core must reside in a `src-layout` structure (specifically within `src/agent_core_kit/`) and must be fully installable via `pip install -e .` or `uv` in editable mode. This ensures the library can be dynamically reused across multiple independent applications without logic pollution or tight coupling.

### II. 100% Offline & Local-First Connectivity
The library MUST be 100% offline-capable and local-first. It must connect strictly to a local LM Studio instance (or compatible OpenAI-compliant local server API) and route requests dynamically based on agent roles. External API connections to cloud LLM providers are strictly prohibited.

### III. Native Tooling & MCP Support
The library MUST provide native support for standard Python/JSON tool execution as well as Model Context Protocol (MCP) tool discovery and calling. It must allow seamless, dynamic integration with local/external MCP servers, exposing their tools, prompts, and resources to the local models while managing the execution lifecycle.

### IV. Strong Typing and Schema Validation
All core interfaces, configurations, agent states, messages, and tool definitions MUST be defined using Pydantic (v2) models. Schema validation must be strictly enforced at all boundaries to guarantee type safety, clear API contracts, and predictable data structures.

### V. Environment Isolation & Modern Python Standards
The library MUST target Python 3.14+ (or the latest stable Python 3.x supporting our dependencies) and utilize `uv` exclusively for environment isolation, virtual environment management, and dependency resolution. No legacy package managers (e.g., pip/pipenv directly, poetry) or system-level package installations are permitted.

## Tech Stack & Environment Constraints
- **Python**: Version 3.14+ utilizing modern language features.
- **Dependency & Env Management**: `uv` exclusively.
- **MCP Integration**: Official Anthropic `mcp` SDK.
- **LLM Connectivity**: `openai` Python SDK (or compatible local endpoint client) pointing strictly to LM Studio.
- **Data Parsing & Validation**: `pydantic` v2 models.
- **Network Access**: 100% offline-capable, local-first connectivity.

## Development & Quality Workflow
- **Package Layout**: Strict `src-layout` layout with library code in `src/agent_core_kit/` and tests in `tests/`.
- **Testing**: Complete offline support for unit and integration testing. Mock frameworks or local server endpoints must be used to validate model and tool interactions.
- **Formatting/Linting**: Auto-formatted and linted using modern tools (such as Ruff) following PEP 8.

## Governance
- This constitution is the source of truth for "Agent Core Kit" design, architecture, and tech stack.
- Any change to these principles or tech stack requirements requires amending this constitution and incrementing the version.
- Amendments require updating this constitution document, listing the changes in the version history, and ensuring dependent templates and documentation remain in sync.

**Version**: 1.0.0 | **Ratified**: 2026-06-15 | **Last Amended**: 2026-06-15
