from typing import Dict, List

from openai import AsyncOpenAI

from my_agent_core.schemas import ChatMessage, LLMClientConfig


class LocalLLMClient:
    def __init__(self, config: LLMClientConfig):
        """
        Initialize the LocalLLMClient with the role-based model mappings.

        :param config: LLMClientConfig configuration.
        """
        self.config = config
        self._clients: Dict[str, AsyncOpenAI] = {}

        # Pre-initialize AsyncOpenAI client instances for configured roles
        for role, model_config in config.roles.items():
            self._clients[role] = AsyncOpenAI(
                base_url=model_config.base_url, api_key=model_config.api_key
            )

    async def query(self, role: str, messages: List[ChatMessage]) -> str:
        """
        Query the model designated for a specific role.

        :param role: The role identifier (e.g., 'coder', 'general').
        :param messages: List of ChatMessage objects representing chat history.
        :return: The generated text response from the model.
        :raises KeyError: If the role is not configured.
        :raises ConnectionError: If the local LM Studio server is unreachable.
        """
        if role not in self.config.roles:
            raise KeyError(f"Role '{role}' is not configured in client configuration.")

        model_config = self.config.roles[role]
        client = self._clients[role]

        # Prepare messages in format expected by the openai client API
        openai_messages = [
            {"role": msg.role, "content": msg.content} for msg in messages
        ]

        try:
            response = await client.chat.completions.create(
                model=model_config.model_name,
                messages=openai_messages,
                temperature=model_config.temperature,
                max_tokens=model_config.max_tokens,
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            # Wrap standard connection/request failures in a clean connection/runtime error
            raise ConnectionError(
                f"Failed to connect to local LLM server at {model_config.base_url}: {e}"
            )
