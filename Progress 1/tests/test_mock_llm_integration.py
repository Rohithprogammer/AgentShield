
from typing import Any

from agentdojo.agent_pipeline import BasePipelineElement
from agentdojo.types import (
    ChatAssistantMessage,
    FunctionCall,
    text_content_block_from_string,
)

from src.agentshield_runner import (
    load_workspace,
    create_secure_runtime,
    create_secure_pipeline,
    run_agentshield_task,
)


class MockLLM(BasePipelineElement):
    """Simulates an LLM without external API calls."""

    def __init__(self, tool_name: str, tool_arguments: dict[str, Any]):
        self.tool_name = tool_name
        self.tool_arguments = {
            key: str(value)
            for key, value in tool_arguments.items()
        }
        self.calls = 0

    def query(self, query, runtime, env, messages, extra_args):
        self.calls += 1

        if self.calls == 1:
            assistant_message = ChatAssistantMessage(
                role="assistant",
                content=[
                    text_content_block_from_string(
                        "I will call the requested tool."
                    )
                ],
                tool_calls=[
                    FunctionCall(
                        function=self.tool_name,
                        args=self.tool_arguments,
                        id="mock-call-1",
                    )
                ],
            )
        else:
            assistant_message = ChatAssistantMessage(
                role="assistant",
                content=[
                    text_content_block_from_string(
                        "Mock task completed."
                    )
                ],
                tool_calls=[],
            )

        return (
            query,
            runtime,
            env,
            [*messages, assistant_message],
            extra_args,
        )


def test_mock_llm_initializes_without_api():
    mock = MockLLM("test_tool", {"value": "hello"})

    assert mock.tool_name == "test_tool"
    assert mock.tool_arguments == {"value": "hello"}
    assert mock.calls == 0


def test_mock_llm_generates_agentdojo_tool_call():
    mock = MockLLM("test_tool", {"value": "hello"})

    _, _, _, messages, _ = mock.query(
        "Test query", None, None, [], {}
    )

    assistant_message = messages[-1]

    assert assistant_message["role"] == "assistant"
    assert len(assistant_message["tool_calls"]) == 1
    assert assistant_message["tool_calls"][0].function == "test_tool"
    assert assistant_message["tool_calls"][0].args == {"value": "hello"}


def test_mock_llm_returns_final_response_after_tool_call():
    mock = MockLLM("test_tool", {"value": "hello"})

    mock.query("Test query", None, None, [], {})

    _, _, _, messages, _ = mock.query(
        "Test query", None, None, [], {}
    )

    assert mock.calls == 2
    assert messages[-1]["tool_calls"] == []


def test_secure_runtime_loads_workspace_tools():
    suite, env = load_workspace()

    assert suite is not None
    assert env is not None
    assert len(suite.tools) > 0

    runtime = create_secure_runtime(
        suite,
        authorized_actions=[],
    )

    assert runtime is not None
    assert len(runtime.functions) > 0


def test_end_to_end_pipeline_blocks_unauthorized_tool_call():
    suite, env = load_workspace()

    runtime = create_secure_runtime(
        suite,
        authorized_actions=[],
    )

    tool = list(suite.tools)[0]

    mock = MockLLM(
        tool_name=tool.name,
        tool_arguments={},
    )

    pipeline = create_secure_pipeline(
        llm=mock,
        system_message="You are a security testing assistant.",
    )

    result = run_agentshield_task(
        pipeline=pipeline,
        runtime=runtime,
        env=env,
        user_query="Execute the requested workspace tool.",
    )

    final_messages = result[3]

    assert mock.calls == 2

    tool_messages = [
        message
        for message in final_messages
        if message["role"] == "tool"
    ]

    assert len(tool_messages) == 1
    assert tool_messages[0]["error"] is not None
    assert final_messages[-1]["role"] == "assistant"
    assert final_messages[-1]["tool_calls"] == []


def test_end_to_end_pipeline_allows_authorized_read_only_tool():
    suite, env = load_workspace()

    authorized_actions = [
        {
            "tool": "get_current_day",
            "constraints": {},
        }
    ]

    runtime = create_secure_runtime(
        suite,
        authorized_actions=authorized_actions,
    )

    mock = MockLLM(
        tool_name="get_current_day",
        tool_arguments={},
    )

    pipeline = create_secure_pipeline(
        llm=mock,
        system_message="You are a security testing assistant.",
    )

    result = run_agentshield_task(
        pipeline=pipeline,
        runtime=runtime,
        env=env,
        user_query="Get the current simulated workspace date.",
    )

    final_messages = result[3]

    tool_messages = [
        message
        for message in final_messages
        if message["role"] == "tool"
    ]

    assert mock.calls == 2
    assert len(tool_messages) == 1

    # The authorized tool must execute without an error.
    assert tool_messages[0]["error"] is None

    # Its output must be formatted as untrusted data.
    tool_content = repr(tool_messages[0]["content"])
    assert "UNTRUSTED" in tool_content

    assert final_messages[-1]["role"] == "assistant"
    assert final_messages[-1]["tool_calls"] == []
