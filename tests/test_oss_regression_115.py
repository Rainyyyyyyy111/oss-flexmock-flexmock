"""Exercise coroutine mocks and spies through their public call sites."""

import asyncio
import inspect
from types import ModuleType

import pytest

from flexmock import flexmock


async def echo(value):
    """Return the argument when awaited."""
    return value


class Reader:
    """Provide each method binding that can be mocked on a class."""

    async def read(self, value):
        """Read a value from this instance."""
        return value

    @classmethod
    async def from_class(cls, value):
        """Read a value from the class."""
        return value

    from_static = staticmethod(echo)


module = ModuleType("async_example")
module.echo = echo
reader = Reader()
stub = flexmock(echo=echo)


@pytest.mark.parametrize(
    ("target", "receiver", "name"),
    [
        (Reader, reader, "read"),
        (reader, reader, "read"),
        (Reader, Reader, "from_class"),
        (Reader, reader, "from_static"),
        (module, module, "echo"),
        (stub, stub, "echo"),
    ],
)
def test_mock_and_spy_async_calls_by_argument(target, receiver, name):
    """Both expectations produce coroutines and check the resolved values."""
    mock = flexmock(target)
    mock.should_receive(name).with_args("one").and_return("mocked")
    mock.should_call(name).with_args("two").and_return("two")

    method = getattr(receiver, name)
    assert inspect.iscoroutinefunction(method)
    assert asyncio.run(method("one")) == "mocked"
    assert asyncio.run(method("two")) == "two"
