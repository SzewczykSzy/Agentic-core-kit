from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from my_agent_core.mcp_client import MCPConnector
from my_agent_core.schemas import ToolDefinition


@pytest.mark.asyncio
async def test_mcp_connector_stdio():
    # Mock return values for list_tools and call_tool
    mock_mcp_tool = MagicMock()
    mock_mcp_tool.name = "get_weather"
    mock_mcp_tool.description = "Get weather for a city"
    mock_mcp_tool.inputSchema = {
        "type": "object",
        "properties": {"city": {"type": "string"}},
    }

    mock_list_result = MagicMock()
    mock_list_result.tools = [mock_mcp_tool]

    # Mock call_tool result
    mock_content = MagicMock()
    mock_content.text = "Rainy, 15°C"
    mock_call_result = MagicMock()
    mock_call_result.content = [mock_content]

    # Mock the ClientSession
    mock_session = MagicMock()
    mock_session.initialize = AsyncMock()
    mock_session.list_tools = AsyncMock(return_value=mock_list_result)
    mock_session.call_tool = AsyncMock(return_value=mock_call_result)

    # Context manager mock setup
    mock_stdio_cm = MagicMock()
    mock_stdio_cm.__aenter__ = AsyncMock(return_value=("mock_read", "mock_write"))
    mock_stdio_cm.__aexit__ = AsyncMock()

    mock_session_cm = MagicMock()
    mock_session_cm.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session_cm.__aexit__ = AsyncMock()

    # Patches
    with (
        patch(
            "my_agent_core.mcp_client.stdio_client", return_value=mock_stdio_cm
        ) as mock_stdio_client,
        patch(
            "my_agent_core.mcp_client.ClientSession", return_value=mock_session_cm
        ) as mock_client_session,
    ):
        connector = MCPConnector()
        await connector.connect_stdio("node", ["server.js"])

        # Check connection parameters
        mock_stdio_client.assert_called_once()
        mock_client_session.assert_called_once_with("mock_read", "mock_write")
        mock_session.initialize.assert_called_once()

        # Check listing tools
        tools = await connector.list_tools()
        assert len(tools) == 1
        assert isinstance(tools[0], ToolDefinition)
        assert tools[0].name == "get_weather"
        assert tools[0].description == "Get weather for a city"
        assert tools[0].input_schema == {
            "type": "object",
            "properties": {"city": {"type": "string"}},
        }
        assert tools[0].is_mcp is True

        # Check calling tool
        result = await connector.call_tool("get_weather", {"city": "London"})
        assert result == "Rainy, 15°C"
        mock_session.call_tool.assert_called_once_with(
            "get_weather", {"city": "London"}
        )

        # Check disconnect
        await connector.disconnect()
        assert connector.session is None
