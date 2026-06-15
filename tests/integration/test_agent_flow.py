from unittest.mock import AsyncMock, MagicMock

import pytest

from my_agent_core.agent import BaseAgent
from my_agent_core.client import LocalLLMClient
from my_agent_core.mcp_client import MCPConnector
from my_agent_core.schemas import ToolDefinition


@pytest.mark.asyncio
async def test_react_agent_loop_native_tool():
    # 1. Setup mock LLM Client
    mock_client = MagicMock(spec=LocalLLMClient)

    # Mock sequential returns for the ReAct loop queries
    # First response calls the tool "add"
    resp1 = 'Thought: I need to add 12 and 15.\nAction: <call name="add">{"a": 12, "b": 15}</call>'
    # Second response gives final answer
    resp2 = "Thought: I have the sum, which is 27.\nFinal Answer: The answer is 27."

    mock_client.query = AsyncMock(side_effect=[resp1, resp2])

    # 2. Setup Agent
    agent = BaseAgent(client=mock_client, max_iterations=5, default_role="general")

    # Register a simple native function tool
    def add_numbers(a: float, b: float) -> float:
        return a + b

    schema = {
        "type": "object",
        "properties": {"a": {"type": "number"}, "b": {"type": "number"}},
        "required": ["a", "b"],
    }

    agent.register_native_tool(add_numbers, "add", "Add two numbers", schema)

    # 3. Run Agent
    result = await agent.run("Calculate 12 + 15")

    # 4. Assertions
    assert result == "The answer is 27."
    # Query must be called twice
    assert mock_client.query.call_count == 2
    # Verify the history contains the user message, tool call thought, tool output observation, and final response
    assert len(agent.state.chat_history) == 5
    assert agent.state.chat_history[0].role == "system"
    assert agent.state.chat_history[1].role == "user"
    assert agent.state.chat_history[2].role == "assistant"
    assert agent.state.chat_history[3].role == "tool"
    assert agent.state.chat_history[3].name == "add"
    assert agent.state.chat_history[3].content == "27"
    assert agent.state.chat_history[4].role == "assistant"


@pytest.mark.asyncio
async def test_react_agent_loop_mcp_tool():
    # 1. Setup mock LLM Client & MCP Connector
    mock_client = MagicMock(spec=LocalLLMClient)
    resp1 = 'Thought: I will query get_stock.\nAction: <call name="get_stock">{"symbol": "AAPL"}</call>'
    resp2 = "Thought: Stock is 150.\nFinal Answer:AAPL is at 150."
    mock_client.query = AsyncMock(side_effect=[resp1, resp2])

    mock_connector = MagicMock(spec=MCPConnector)

    # Mock listing tools
    mock_mcp_tool = ToolDefinition(
        name="get_stock",
        description="Get stock price",
        input_schema={"type": "object", "properties": {"symbol": {"type": "string"}}},
        is_mcp=True,
    )
    mock_connector.list_tools = AsyncMock(return_value=[mock_mcp_tool])
    mock_connector.call_tool = AsyncMock(return_value="Price is $150")

    # 2. Setup Agent with MCP connector
    agent = BaseAgent(
        client=mock_client, mcp_connector=mock_connector, max_iterations=5
    )

    # Run Agent
    result = await agent.run("Check AAPL stock")

    # Assertions
    assert result == "AAPL is at 150."
    mock_connector.call_tool.assert_called_once_with("get_stock", {"symbol": "AAPL"})
    assert len(agent.state.chat_history) == 5
    assert agent.state.chat_history[3].role == "tool"
    assert agent.state.chat_history[3].name == "get_stock"
    assert agent.state.chat_history[3].content == "Price is $150"
