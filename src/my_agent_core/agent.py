import inspect
import json
import re
from typing import Callable, Dict, Optional

from my_agent_core.client import LocalLLMClient
from my_agent_core.mcp_client import MCPConnector
from my_agent_core.schemas import AgentState, ChatMessage, ToolDefinition


class BaseAgent:
    def __init__(
        self,
        client: LocalLLMClient,
        mcp_connector: Optional[MCPConnector] = None,
        max_iterations: int = 5,
        default_role: str = "general",
    ):
        """
        Initialize the ReAct agent.

        :param client: The LocalLLMClient instance.
        :param mcp_connector: Optional MCPConnector instance for remote tools.
        :param max_iterations: Maximum ReAct steps before terminating (default: 5).
        :param default_role: The default routing role for the agent (default: 'general').
        """
        self.client = client
        self.mcp_connector = mcp_connector
        self.state = AgentState(max_iterations=max_iterations)
        self.default_role = default_role
        self._action_regex = re.compile(
            r"Action:\s*<call name=\"([^\"]+)\">(.*?)</call>", re.DOTALL
        )
        self._final_answer_regex = re.compile(r"Final Answer:\s*(.*)", re.DOTALL)

    def register_native_tool(
        self, func: Callable, name: str, description: str, input_schema: dict
    ) -> None:
        """
        Register a local Python function as an executable tool.

        :param func: The callable Python function.
        :param name: Name identifier for the tool.
        :param description: Description of what the tool does.
        :param input_schema: JSON Schema dictionary of expected function arguments.
        """
        self.state.tools[name] = ToolDefinition(
            name=name,
            description=description,
            input_schema=input_schema,
            is_mcp=False,
            callable_func=func,
        )

    async def _get_available_tools(self) -> Dict[str, ToolDefinition]:
        """
        Gather all available native and MCP tools.
        """
        all_tools = {}
        for name, tool in self.state.tools.items():
            all_tools[name] = tool

        if self.mcp_connector:
            try:
                mcp_tools = await self.mcp_connector.list_tools()
                for tool in mcp_tools:
                    all_tools[tool.name] = tool
            except Exception:
                # Suppress connection errors during dynamic listing
                pass
        return all_tools

    async def run(self, prompt: str) -> str:
        """
        Run the ReAct loop to respond to the prompt.

        :param prompt: The input request from the user.
        :return: The final resolved response text.
        """
        self.state.current_iteration = 0
        self.state.chat_history = []

        available_tools = await self._get_available_tools()

        # Format tools list for system prompt
        tools_list_str = ""
        for name, tool in available_tools.items():
            tools_list_str += (
                f"- {name}: {tool.description}. Schema: {tool.input_schema}\n"
            )

        system_prompt = (
            "You are an autonomous agent executing in a Reasoning and Acting (ReAct) loop.\n"
            "You have access to the following tools:\n"
            f"{tools_list_str}\n"
            "To answer the user's prompt, you must follow the ReAct loop structure:\n"
            "Thought: [your reasoning process]\n"
            'Action: <call name="tool_name">{"arg_name": arg_value}</call>\n'
            "Observation: [result of tool execution]\n\n"
            "When you have enough information to resolve the prompt, output the final answer exactly as:\n"
            "Thought: [your reasoning process]\n"
            "Final Answer: [your final answer response]\n\n"
            "Strictly follow this structure. Always think first, then make an action call or output a final answer."
        )

        self.state.chat_history.append(
            ChatMessage(role="system", content=system_prompt)
        )
        self.state.chat_history.append(ChatMessage(role="user", content=prompt))

        while self.state.current_iteration < self.state.max_iterations:
            self.state.current_iteration += 1

            response_text = await self.client.query(
                self.default_role, self.state.chat_history
            )
            self.state.chat_history.append(
                ChatMessage(role="assistant", content=response_text)
            )

            # Check for action block call
            action_match = self._action_regex.search(response_text)
            if action_match:
                tool_name = action_match.group(1).strip()
                arguments_str = action_match.group(2).strip()

                try:
                    arguments = json.loads(arguments_str) if arguments_str else {}
                except json.JSONDecodeError as je:
                    observation = f"Error parsing tool arguments as JSON: {je}"
                else:
                    if tool_name in available_tools:
                        tool = available_tools[tool_name]
                        if tool.is_mcp:
                            if self.mcp_connector:
                                try:
                                    observation = await self.mcp_connector.call_tool(
                                        tool_name, arguments
                                    )
                                except Exception as e:
                                    observation = f"Error executing MCP tool: {e}"
                            else:
                                observation = (
                                    "Error: MCPConnector not configured on agent."
                                )
                        else:
                            func = tool.callable_func
                            if func:
                                try:
                                    if inspect.iscoroutinefunction(func):
                                        res = await func(**arguments)
                                    else:
                                        res = func(**arguments)
                                    observation = str(res)
                                except Exception as e:
                                    observation = f"Error executing tool: {e}"
                            else:
                                observation = "Error: Native tool callable not found."
                    else:
                        observation = f"Error: Tool '{tool_name}' is not registered."

                self.state.chat_history.append(
                    ChatMessage(role="tool", name=tool_name, content=observation)
                )
                continue

            # Check for final answer
            final_match = self._final_answer_regex.search(response_text)
            if final_match:
                return final_match.group(1).strip()
            else:
                # Fallback to returning raw assistant response if no patterns matched
                return response_text.strip()

        return "Error: ReAct loop exceeded maximum iteration threshold without finding final answer."
