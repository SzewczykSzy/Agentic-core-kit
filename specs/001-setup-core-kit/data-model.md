# Data Model: Agent Core Kit

This document defines the core data schemas, entities, and validation rules used across the Agent Core Kit. All schemas are designed using Pydantic (v2) models to ensure type safety and clear contracts.

## 1. LLM Configuration Schemas

### `ModelConfig`
Configuration parameters for connecting to a local/remote OpenAI-compatible server.
- **Fields**:
  - `model_name` (str): Name of the model as registered in LM Studio.
  - `temperature` (float, default `0.7`): Sampling temperature (must be between `0.0` and `2.0`).
  - `max_tokens` (int, Optional): Token limit for responses.
  - `api_key` (str, default `"not-needed"`): API key for headers.
  - `base_url` (str, default `"http://localhost:1234/v1"`): Endpoint URL of the local server.

### `LLMClientConfig`
Contains mapping of agent roles to model configurations.
- **Fields**:
  - `roles` (Dict[str, ModelConfig]): A map from role identifiers (e.g., `"coder"`, `"general"`) to their designated model configuration.

---

## 2. Tool Definition Schemas

### `ToolDefinition`
A unified schema representing both native Python functions and MCP tools.
- **Fields**:
  - `name` (str): Name of the tool (alphanumeric and underscores only).
  - `description` (str): Detailed text description of the tool's purpose and usage.
  - `input_schema` (dict): JSON Schema describing the expected parameters of the tool.
  - `is_mcp` (bool): `True` if this is a remote MCP tool; `False` if it is a local native Python tool.

---

## 3. Agent Execution Schemas

### `ChatMessage`
Represents an individual message in the agent conversation history.
- **Fields**:
  - `role` (str): One of `"system"`, `"user"`, `"assistant"`, or `"tool"`.
  - `content` (str): Text payload of the message.
  - `name` (str, Optional): Identifier if the message belongs to a tool execution result.

### `AgentState`
Encapsulates the current runtime state of the ReAct agent.
- **Fields**:
  - `chat_history` (List[ChatMessage]): Ordered list of all conversation steps.
  - `max_iterations` (int, default `5`): Safety limit on execution loops to prevent infinite cycles.
  - `current_iteration` (int, default `0`): Current execution step counter.
  - `tools` (Dict[str, ToolDefinition]): Dictionary of currently registered and accessible tools.

### `AgentStepResult`
Represents the result of a single ReAct loop iteration.
- **Fields**:
  - `thought` (str): The agent's reasoning step.
  - `tool_call_name` (str, Optional): The tool name if the agent decided to call one.
  - `tool_input` (dict, Optional): The parameters passed to the tool.
  - `observation` (str, Optional): The output returned by the executed tool.
  - `final_answer` (str, Optional): The final response to the user if no more tools are needed.
