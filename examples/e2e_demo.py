import asyncio

from my_agent_core import BaseAgent, LLMClientConfig, LocalLLMClient, ModelConfig

# 1. Configuration
# Define local server mapping for agent roles
client_config = LLMClientConfig(
    roles={
        "general": ModelConfig(
            model_name="lmstudio-community/Meta-Llama-3-8B-Instruct-GGUF",
            base_url="http://localhost:1234/v1",
        ),
        "coder": ModelConfig(
            model_name="lmstudio-community/Meta-Llama-3-8B-Instruct-GGUF",
            base_url="http://localhost:1234/v1",
            temperature=0.2,
        ),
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
        "b": {"type": "number", "description": "Second number"},
    },
    "required": ["a", "b"],
}


async def main():
    # Initialize LLM Client
    client = LocalLLMClient(client_config)

    # Initialize ReAct Agent
    agent = BaseAgent(client=client, max_iterations=5, default_role="general")

    # Register native tool
    agent.register_native_tool(
        func=add_numbers,
        name="add",
        description="Add two numbers together",
        input_schema=add_numbers_schema,
    )

    print("Agent Core Kit client and agent initialized successfully!")
    print("Registered native tool: 'add'")
    print(
        "\nNote: To run the agent loop, ensure LM Studio is running on http://localhost:1234/v1."
    )
    print('Example invocation: await agent.run("What is 15.5 + 24.3?")')


if __name__ == "__main__":
    asyncio.run(main())
