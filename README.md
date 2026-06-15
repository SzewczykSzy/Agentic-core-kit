# Agent Core Kit

Agent Core Kit is a lightweight, local-first Python library designed as a universal, reusable core for building autonomous AI agents. It integrates seamlessly with local LLM servers (like LM Studio) and supports both native Python tool execution and Model Context Protocol (MCP) tool discovery and calling.

---

## Features

- **100% Offline & Local-First**: Connects strictly to local OpenAI-compatible endpoints (default: http://localhost:1234/v1).
- **Role-Based Model Routing**: Define distinct models or configs for different agent roles (e.g., coder vs. generalist).
- **Native & MCP Tool Support**: Dynamically register standard Python functions or connect to external MCP servers over stdio/SSE.
- **Robust Schema Validation**: Powered by Pydantic (v2) for strictly-typed messaging, configurations, and tool definitions.
- **Modern Standards**: Developed for Python 3.14+ and managed via `uv`.

---

## Installation

Create a virtual environment and install the library in editable mode:

```bash
# Initialize virtual environment
uv venv --python 3.14
.venv\Scripts\activate

# Install package in editable mode
uv pip install -e .
```

---

## LM Studio Setup

1. Open **LM Studio** and load a model (e.g., Llama-3-8B-Instruct).
2. Start the local server under the Server tab (usually port `1234`).
3. Note the exact model name for configuration (e.g., `lmstudio-community/Meta-Llama-3-8B-Instruct-GGUF`).

---

## Quickstart Example

Create a file named `demo.py` to initialize the client, register a calculator tool, and run the ReAct agent:

```python
import asyncio
from my_agent_core import (
    LocalLLMClient,
    BaseAgent,
    ModelConfig,
    LLMClientConfig
)

# 1. Configuration
client_config = LLMClientConfig(
    roles={
        "general": ModelConfig(
            model_name="lmstudio-community/Meta-Llama-3-8B-Instruct-GGUF",
            base_url="http://localhost:1234/v1"
        ),
        "coder": ModelConfig(
            model_name="lmstudio-community/Meta-Llama-3-8B-Instruct-GGUF",
            base_url="http://localhost:1234/v1",
            temperature=0.2
        )
    }
)

# 2. Local native tool definition
def add_numbers(a: float, b: float) -> float:
    """Add two numbers together."""
    return a + b

add_numbers_schema = {
    "type": "object",
    "properties": {
        "a": {"type": "number", "description": "First number"},
        "b": {"type": "number", "description": "Second number"}
    },
    "required": ["a", "b"]
}

async def main():
    client = LocalLLMClient(client_config)
    agent = BaseAgent(client=client, max_iterations=5, default_role="general")
    
    agent.register_native_tool(
        func=add_numbers,
        name="add",
        description="Add two numbers together",
        input_schema=add_numbers_schema
    )
    
    print("Running Agent...")
    result = await agent.run("What is 15.5 + 24.3?")
    print("\n--- Final Answer ---")
    print(result)

if __name__ == "__main__":
    asyncio.run(main())
```

---

## Architecture & API Reference

### 1. `LocalLLMClient(config: LLMClientConfig)`
Manages standard OpenAI AsyncOpenAI connections per role.
- `async def query(role: str, messages: List[ChatMessage]) -> str`: Sends conversation history to the model mapped to the given role.

### 2. `MCPConnector()`
Connects to external Model Context Protocol (MCP) servers.
- `async def connect_stdio(command: str, args: List[str], env: Optional[dict] = None) -> None`: Connects to local MCP servers spawned as subprocesses.
- `async def connect_sse(url: str) -> None`: Connects to remote SSE endpoints.
- `async def list_tools() -> List[ToolDefinition]`: Discovers available tools.
- `async def call_tool(tool_name: str, arguments: dict) -> str`: Executes a tool and returns the response.

### 3. `BaseAgent(client, mcp_connector, max_iterations, default_role)`
Main execution engine running the ReAct reasoning loop.
- `def register_native_tool(func, name, description, input_schema)`: Registers a native Python callable.
- `async def run(prompt: str) -> str`: Executes iterations of reasoning, tool calls, and observations to yield a final answer.
