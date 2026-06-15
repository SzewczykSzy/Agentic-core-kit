from typing import Callable, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


class ModelConfig(BaseModel):
    model_name: str = Field(
        ..., description="Name of the model registered in LM Studio"
    )
    temperature: float = Field(
        default=0.7, description="Sampling temperature (0.0 to 2.0)"
    )
    max_tokens: Optional[int] = Field(
        default=None, description="Optional maximum tokens for generation"
    )
    api_key: str = Field(
        default="not-needed", description="Optional API key for standard OpenAI routing"
    )
    base_url: str = Field(
        default="http://localhost:1234/v1",
        description="OpenAI-compatible local server endpoint URL",
    )

    @field_validator("temperature")
    @classmethod
    def validate_temperature(cls, v: float) -> float:
        if not (0.0 <= v <= 2.0):
            raise ValueError("Temperature must be between 0.0 and 2.0")
        return v


class LLMClientConfig(BaseModel):
    roles: Dict[str, ModelConfig] = Field(
        ..., description="Mapping of agent roles to model configurations"
    )


class ToolDefinition(BaseModel):
    name: str = Field(
        ..., description="Name of the tool (alphanumeric and underscores only)"
    )
    description: str = Field(..., description="Description of the tool's capabilities")
    input_schema: dict = Field(
        ..., description="JSON Schema dictionary of expected tool parameters"
    )
    is_mcp: bool = Field(
        default=False, description="True if remote MCP tool, False if native function"
    )
    callable_func: Optional[Callable] = Field(
        default=None,
        exclude=True,
        description="Local function callable for native tools",
    )

    @field_validator("name")
    @classmethod
    def validate_tool_name(cls, v: str) -> str:
        if not v.isidentifier():
            raise ValueError(
                "Tool name must be a valid Python identifier (alphanumeric and underscores only)"
            )
        return v


class ChatMessage(BaseModel):
    role: str = Field(..., description="One of 'system', 'user', 'assistant', 'tool'")
    content: str = Field(..., description="Message content")
    name: Optional[str] = Field(
        default=None, description="Optional name identifier for tool calls/responses"
    )

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: str) -> str:
        valid_roles = {"system", "user", "assistant", "tool"}
        if v not in valid_roles:
            raise ValueError(f"Role must be one of {valid_roles}")
        return v


class AgentState(BaseModel):
    chat_history: List[ChatMessage] = Field(
        default_factory=list, description="Ordered conversation history"
    )
    max_iterations: int = Field(
        default=5, description="Safety limit on ReAct loop steps"
    )
    current_iteration: int = Field(default=0, description="Current iteration step")
    tools: Dict[str, ToolDefinition] = Field(
        default_factory=dict, description="Dictionary of registered tools"
    )


class AgentStepResult(BaseModel):
    thought: str = Field(..., description="Agent reasoning thought process")
    tool_call_name: Optional[str] = Field(
        default=None, description="Tool name if decided to call one"
    )
    tool_input: Optional[dict] = Field(
        default=None, description="Arguments passed to tool"
    )
    observation: Optional[str] = Field(
        default=None, description="Observation from tool run"
    )
    final_answer: Optional[str] = Field(
        default=None, description="Final answer response if loop finished"
    )
