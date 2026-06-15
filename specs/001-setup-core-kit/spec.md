# Feature Specification: Agent Core Kit

**Feature Branch**: `001-setup-core-kit`

**Created**: 2026-06-15

**Status**: Draft

**Input**: User description: "Create a complete technical specification (SDD) and implementation plan for the "Agent Core Kit" project..."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Local LLM Client with Role-Based Routing (Priority: P1)

Users want to initialize an LLM client that communicates with a local server and routes requests to specific local models depending on the agent's role (e.g., coding vs. general tasks).

**Why this priority**: Core foundation for all local LLM capabilities and dynamic agent interactions.

**Independent Test**: Verify that the client correctly formats and routes requests to the designated model endpoint based on the requested agent role.

**Acceptance Scenarios**:

1. **Given** a local LM Studio server running at http://localhost:1234/v1, **When** the library client is initialized with a 'coder' role mapping to a specific model, **Then** LLM requests made under the 'coder' role must target that model.
2. **Given** a local LM Studio server, **When** the library client is initialized with a 'general' role mapping to another model, **Then** general LLM requests must target the general model.

---

### User Story 2 - MCP and Native Tool Execution (Priority: P1)

Users want to discover and invoke tools, both native Python functions and dynamic tools exposed via external Model Context Protocol (MCP) servers.

**Why this priority**: Required for agent tool-use capabilities.

**Independent Test**: Connect to a dummy MCP server, discover its tools, call an MCP tool, and call a registered native tool, verifying that the correct results are returned.

**Acceptance Scenarios**:

1. **Given** an external MCP server running, **When** the library connects to it, **Then** all available tools must be discovered and accessible.
2. **Given** a registered native Python function, **When** the function is invoked as a tool, **Then** the function must execute and return the result.

---

### User Story 3 - ReAct Agent Execution Loop (Priority: P1)

Users want to run an autonomous agent that follows the ReAct (Reasoning and Acting) loop, dynamically selecting and calling native or MCP tools to answer prompts.

**Why this priority**: Standard interaction flow for autonomous agent usage.

**Independent Test**: Run the agent with a prompt that requires tool use and check if the agent executes the correct sequence of thoughts and tool calls to produce a final answer.

**Acceptance Scenarios**:

1. **Given** a prompt requiring calculations, **When** the agent runs the ReAct loop, **Then** it must call a calculator tool and output the correct final response.

---

### Edge Cases

- What happens when the local LM Studio server is unreachable or offline? The client must return a clear connection error without crashing the application.
- What happens when an MCP server fails to connect or crashes? The library must gracefully handle the failure and report the error back to the agent.
- What happens when a tool execution fails? The agent must receive the error content as observation and be able to decide the next action.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The library MUST support a local LLM client wrapper configured with dynamic model routing based on agent roles.
- **FR-002**: All LLM queries MUST route to the local LM Studio instance (default http://localhost:1234/v1).
- **FR-003**: The library MUST support connecting to external MCP servers via stdio or SSE transports.
- **FR-004**: The library MUST support execution of registered native Python functions as tools.
- **FR-005**: The library MUST implement a base ReAct (Reasoning and Acting) execution loop.
- **FR-006**: The library MUST run entirely offline (100% offline-capable, local-first).
- **FR-007**: The library MUST expose a clean public API containing key classes (`LocalLLMClient`, `BaseAgent`, `MCPConnector` or equivalents).

### Key Entities

- **LocalLLMClient**: Wrapper client managing connection to LM Studio and routing requests by role.
- **MCPConnector**: Client managing connections to external MCP servers and handling tool discovery/invocation.
- **BaseAgent**: ReAct execution engine querying LLM, executing native/MCP tools, and tracking prompt history.
- **ToolDefinition**: Pydantic model defining standard parameters and schemas for native and MCP tools.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All client and agent operations must execute 100% offline without attempting any external network calls.
- **SC-002**: The ReAct loop must run successfully and resolve a prompt requiring a tool in fewer than 5 iterations.
- **SC-003**: The library must be fully installable in editable mode using `pip` or `uv`.

## Assumptions

- A local server (LM Studio or compatible) is active on http://localhost:1234/v1.
- Development and runtime environments support Python 3.14+.
- The official Anthropic `mcp` SDK, `openai`, and `pydantic` are available as library dependencies.
