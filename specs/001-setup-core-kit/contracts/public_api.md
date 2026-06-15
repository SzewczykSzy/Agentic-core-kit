# Public API Contract: Agent Core Kit

This document specifies the public API contract exposed by the `my_agent_core` library. All consumer applications must interact with the library using these classes and methods.

## 1. Class: `LocalLLMClient`

Wraps the OpenAI API client, enabling role-based endpoint routing to a local LM Studio instance.

### Class Definition

```python
class LocalLLMClient:
    def __init__(self, config: LLMClientConfig):
        """
        Initialize the local LLM client mapping.
        
        :param config: An LLMClientConfig instance specifying role-to-model configuration.
        """
        pass

    async def query(self, role: str, messages: List[ChatMessage]) -> str:
        """
        Query the model designated for a specific role.
        
        :param role: The role identifier (e.g., 'coder', 'general').
        :param messages: List of ChatMessage objects representing chat history.
        :return: The generated text response from the model.
        :raises KeyError: If the role is not configured.
        :raises ConnectionError: If the local LM Studio server is unreachable.
        """
        pass
```

---

## 2. Class: `MCPConnector`

Handles connection to external MCP servers via stdio or SSE transport protocols, manages tool discovery, and routes execution calls.

### Class Definition

```python
class MCPConnector:
    def __init__(self):
        """
        Initialize the MCP connector.
        """
        pass

    async def connect_stdio(self, command: str, args: List[str], env: Optional[dict] = None) -> None:
        """
        Connect to an MCP server executing as a subprocess.
        
        :param command: Path to the executable/command (e.g., 'node', 'python').
        :param args: List of command arguments.
        :param env: Optional environment variables dictionary.
        """
        pass

    async def connect_sse(self, url: str) -> None:
        """
        Connect to an SSE-based MCP server endpoint.
        
        :param url: The SSE URL endpoint.
        """
        pass

    async def list_tools(self) -> List[ToolDefinition]:
        """
        Query the connected MCP server and retrieve all available tools.
        
        :return: A list of discovered ToolDefinition objects.
        """
        pass

    async def call_tool(self, tool_name: str, arguments: dict) -> str:
        """
        Invoke a tool on the connected MCP server.
        
        :param tool_name: Name of the tool to execute.
        :param arguments: Dictionary of input arguments.
        :return: The tool execution result as a string.
        :raises RuntimeError: If tool execution fails.
        """
        pass

    async def disconnect(self) -> None:
        """
        Close all active transports and clean up resources.
        """
        pass
```

---

## 3. Class: `BaseAgent`

Implements the ReAct (Reasoning and Acting) execution loop. Integrates both native Python functions and MCP tools.

### Class Definition

```python
class BaseAgent:
    def __init__(
        self,
        client: LocalLLMClient,
        mcp_connector: Optional[MCPConnector] = None,
        max_iterations: int = 5,
        default_role: str = "general"
    ):
        """
        Initialize the ReAct agent.
        
        :param client: The LocalLLMClient instance.
        :param mcp_connector: Optional MCPConnector instance for remote tools.
        :param max_iterations: Maximum ReAct steps before terminating (default: 5).
        :param default_role: The default routing role for the agent (default: 'general').
        """
        pass

    def register_native_tool(
        self,
        func: Callable,
        name: str,
        description: str,
        input_schema: dict
    ) -> None:
        """
        Register a local Python function as an executable tool.
        
        :param func: The callable Python function.
        :param name: Name identifier for the tool.
        :param description: Description of what the tool does.
        :param input_schema: JSON Schema dictionary of expected function arguments.
        """
        pass

    async def run(self, prompt: str) -> str:
        """
        Run the ReAct loop to respond to the prompt.
        
        :param prompt: The input request from the user.
        :return: The final resolved response text.
        """
        pass
```
