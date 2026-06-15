from contextlib import AsyncExitStack
from typing import List, Optional

from mcp import ClientSession, StdioServerParameters
from mcp.client.sse import sse_client
from mcp.client.stdio import stdio_client

from my_agent_core.schemas import ToolDefinition


class MCPConnector:
    def __init__(self):
        """
        Initialize the MCP connector client wrapper.
        """
        self._exit_stack = AsyncExitStack()
        self.session: Optional[ClientSession] = None

    async def connect_stdio(
        self, command: str, args: List[str], env: Optional[dict] = None
    ) -> None:
        """
        Connect to an MCP server executing as a subprocess.

        :param command: Path to the executable/command (e.g., 'node', 'python').
        :param args: List of command arguments.
        :param env: Optional environment variables dictionary.
        """
        params = StdioServerParameters(command=command, args=args, env=env)
        read, write = await self._exit_stack.enter_async_context(stdio_client(params))
        self.session = await self._exit_stack.enter_async_context(
            ClientSession(read, write)
        )
        await self.session.initialize()

    async def connect_sse(self, url: str) -> None:
        """
        Connect to an SSE-based MCP server endpoint.

        :param url: The SSE URL endpoint.
        """
        read, write = await self._exit_stack.enter_async_context(sse_client(url))
        self.session = await self._exit_stack.enter_async_context(
            ClientSession(read, write)
        )
        await self.session.initialize()

    async def list_tools(self) -> List[ToolDefinition]:
        """
        Query the connected MCP server and retrieve all available tools.

        :return: A list of discovered ToolDefinition objects.
        :raises RuntimeError: If not connected to any server.
        """
        if not self.session:
            raise RuntimeError(
                "Not connected to an MCP server. Call connect_stdio or connect_sse first."
            )

        mcp_tools = await self.session.list_tools()
        tools = []
        for t in mcp_tools.tools:
            tools.append(
                ToolDefinition(
                    name=t.name,
                    description=t.description or "",
                    input_schema=t.inputSchema,
                    is_mcp=True,
                )
            )
        return tools

    async def call_tool(self, tool_name: str, arguments: dict) -> str:
        """
        Invoke a tool on the connected MCP server.

        :param tool_name: Name of the tool to execute.
        :param arguments: Dictionary of input arguments.
        :return: The tool execution result as a string.
        :raises RuntimeError: If tool execution fails or if not connected.
        """
        if not self.session:
            raise RuntimeError(
                "Not connected to an MCP server. Call connect_stdio or connect_sse first."
            )

        try:
            result = await self.session.call_tool(tool_name, arguments)
            text_contents = []
            for content in result.content:
                # Anthropic content blocks can have .text or be dicts with "text"
                if hasattr(content, "text"):
                    text_contents.append(content.text)
                elif isinstance(content, dict) and "text" in content:
                    text_contents.append(content["text"])
            return "\n".join(text_contents)
        except Exception as e:
            raise RuntimeError(f"MCP tool call '{tool_name}' failed: {e}")

    async def disconnect(self) -> None:
        """
        Close all active transports and clean up resources.
        """
        await self._exit_stack.aclose()
        self.session = None
