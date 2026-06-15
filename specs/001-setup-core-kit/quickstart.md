# Quickstart: Agent Core Kit

This guide shows you how to install `my_agent_core` locally and run a ReAct agent using native tools and a local LM Studio server.

## 1. Prerequisites and Installation

Ensure you have `uv` installed. If not, follow instructions at [astral.sh/uv](https://astral.sh/uv).

Create your project directory and virtual environment:
```bash
# Create environment
uv venv --python 3.14

# Activate environment (Windows)
.venv\Scripts\activate

# Install the library in editable mode
uv pip install -e .
```

---

## 2. LM Studio Configuration

1. Launch **LM Studio**.
2. Download and load a model (e.g., Llama-3-8B-Instruct or similar).
3. Start the **Local Server** (typically running on `http://localhost:1234`).
4. Note down the model name from the top header or Server tab (e.g. `lmstudio-community/Meta-Llama-3-8B-Instruct-GGUF`).

---

## 3. End-to-End Example

Create a file named `demo.py` with the following content:

```python
import asyncio
from my_agent_core import (
    LocalLLMClient,
    BaseAgent,
    ModelConfig,
    LLMClientConfig
)

# 1. Configuration
# Define local server mapping for agent roles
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
    # Initialize LLM Client
    client = LocalLLMClient(client_config)
    
    # Initialize ReAct Agent
    agent = BaseAgent(client=client, max_iterations=5, default_role="general")
    
    # Register native tool
    agent.register_native_tool(
        func=add_numbers,
        name="add",
        description="Add two numbers together",
        input_schema=add_numbers_schema
    )
    
    # Run agent loop
    print("Running Agent...")
    result = await agent.run("What is 15.5 + 24.3?")
    print("\n--- Final Answer ---")
    print(result)

if __name__ == "__main__":
    asyncio.run(main())
```

Run the demo:
```bash
python demo.py
```
