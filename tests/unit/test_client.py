from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from my_agent_core.client import LocalLLMClient
from my_agent_core.schemas import ChatMessage, LLMClientConfig, ModelConfig


@pytest.mark.asyncio
async def test_client_init_and_routing():
    # Configure configurations for two distinct roles
    config = LLMClientConfig(
        roles={
            "coder": ModelConfig(
                model_name="coder-model",
                base_url="http://localhost:1111/v1",
                temperature=0.1,
            ),
            "general": ModelConfig(
                model_name="general-model",
                base_url="http://localhost:2222/v1",
                temperature=0.7,
            ),
        }
    )

    # Mock the AsyncOpenAI completion creation call
    mock_response = MagicMock()
    mock_choice = MagicMock()
    mock_message = MagicMock()
    mock_message.content = "Hello from local model!"
    mock_choice.message = mock_message
    mock_response.choices = [mock_choice]

    mock_create = AsyncMock(return_value=mock_response)

    # Patch the AsyncOpenAI initialization or internal client
    with patch("my_agent_core.client.AsyncOpenAI") as mock_openai_class:
        # We need mock_openai_class() to return an instance which has chat.completions.create
        mock_instance = mock_openai_class.return_value
        mock_instance.chat.completions.create = mock_create

        # Initialize client inside patch context
        client = LocalLLMClient(config)

        # Verify both client configurations were initialized
        mock_openai_class.assert_any_call(
            base_url="http://localhost:1111/v1", api_key="not-needed"
        )
        mock_openai_class.assert_any_call(
            base_url="http://localhost:2222/v1", api_key="not-needed"
        )

        # Query coder role
        messages = [ChatMessage(role="user", content="Write code")]
        result = await client.query("coder", messages)

        assert result == "Hello from local model!"
        mock_create.assert_called_with(
            model="coder-model",
            messages=[{"role": "user", "content": "Write code"}],
            temperature=0.1,
            max_tokens=None,
        )

        # Clear query mock history
        mock_create.reset_mock()

        # Query general role
        messages_general = [ChatMessage(role="user", content="Hello")]
        result_general = await client.query("general", messages_general)

        assert result_general == "Hello from local model!"
        mock_create.assert_called_with(
            model="general-model",
            messages=[{"role": "user", "content": "Hello"}],
            temperature=0.7,
            max_tokens=None,
        )


@pytest.mark.asyncio
async def test_client_invalid_role():
    config = LLMClientConfig(
        roles={
            "general": ModelConfig(
                model_name="general-model", base_url="http://localhost:1234/v1"
            )
        }
    )
    client = LocalLLMClient(config)

    # Query an unconfigured role
    with pytest.raises(KeyError):
        await client.query("coder", [ChatMessage(role="user", content="Hi")])
