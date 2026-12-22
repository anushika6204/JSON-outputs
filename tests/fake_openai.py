"""Small deterministic client for testing the OpenAI SDK call boundary."""

from types import SimpleNamespace
from typing import Any


class FakeChatCompletions:
    def __init__(self, responses: list[Any]) -> None:
        self.responses = list(responses)
        self.calls: list[dict[str, Any]] = []

    def create(self, **kwargs: Any) -> Any:
        self.calls.append(kwargs)
        result = self.responses.pop(0)
        if isinstance(result, BaseException):
            raise result
        message = SimpleNamespace(content=result)
        return SimpleNamespace(
            choices=[SimpleNamespace(message=message)]
        )


class FakeClient:
    def __init__(self, responses: list[Any]) -> None:
        self.completions = FakeChatCompletions(responses)
        self.chat = SimpleNamespace(completions=self.completions)
