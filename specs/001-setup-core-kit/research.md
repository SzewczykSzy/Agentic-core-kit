# Research: Agent Core Kit

This document outlines the core architectural and design decisions for the Agent Core Kit.

## 1. Asynchronous Architecture vs. Synchronous Wrapper

- **Decision**: Implement the core library (`LocalLLMClient`, `MCPConnector`, and `BaseAgent`) as natively asynchronous using Python's `asyncio`.
- **Rationale**: The official Anthropic `mcp` SDK is built entirely on asynchronous paradigms (`anyio`/`asyncio`) for handling stdio and SSE transport communication. Attempting to wrap these in synchronous helper functions would require managing nested event loops (e.g., using `asyncio.run`), which leads to runtime errors and deadlocks when run in environments like Jupyter Notebooks or standard async application frameworks (like FastAPI).
- **Alternatives considered**: Synchronous wrapper using thread/process pools or running an event loop in a background thread. Rejected due to high complexity and risk of thread-safety violations during model/tool invocations.

## 2. ReAct Loop Parsing and Prompting Strategy

- **Decision**: Standardize on an XML-like tag format for the ReAct loop reasoning and tool execution blocks:
  ```text
  Thought: [reasoning steps]
  Action: <call name="tool_name">{"arg": "value"}</call>
  ```
  The prompt will explicitly instruct the model to think first, then emit the `<call>` block if it needs a tool, or output the final answer directly if it has enough info.
- **Rationale**: Local models run via LM Studio (which frequently include smaller 7B/8B models like Llama-3 or Mistral) often struggle to reliably output valid native OpenAI tool-calling JSON schemas, especially under offline conditions. An XML-style wrapper is extremely easy to parse using regular expressions or standard parsing libraries and is highly robust against model formatting deviations.
- **Alternatives considered**:
  - *Native OpenAI function-calling*: Rejected as the default because many local models hosted via LM Studio do not support it or fail to parse parameters correctly.
  - *Strict JSON-only response schemas*: Rejected because local models often omit required fields or produce invalid JSON when combined with reasoning chains.

## 3. MCP Client Transports

- **Decision**: Implement support for both `stdio` (sub-process spawn) and `SSE` (HTTP server) transports within `MCPConnector` using the official `mcp` client SDK wrapper.
- **Rationale**: The Model Context Protocol specifies these two primary transports. Supporting both allows the core kit to cover both local CLI-based tools (like SQLite compilers, filesystem tools) and remote or distributed web-based tools (SSE endpoints).
- **Alternatives considered**: Only supporting stdio. Rejected because SSE is essential for linking to existing enterprise or web-hosted MCP servers.

## 4. Modern Packaging and Dependency Setup

- **Decision**: Define a modern `pyproject.toml` specifying Hatchling as the build system, and declare support for Python 3.14+ utilizing `uv` for package installation and virtual environment creation.
- **Rationale**: Aligns with the project constitution, ensuring high performance, isolation, and future-proof Python standards.
- **Alternatives considered**: Standard `setup.py` or `poetry`. Rejected in favor of the lightweight and fast `uv` and standard `pyproject.toml` metadata.
