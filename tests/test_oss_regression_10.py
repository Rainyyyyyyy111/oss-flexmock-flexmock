"""Regression coverage for spying on methods forwarded by a cache proxy."""

from typing import Any

from flexmock import flexmock
from flexmock._api import flexmock_teardown
from flexmock.exceptions import FlexmockError


def test_spy_on_forwarded_method() -> None:
    """A spy calls the backend method and removes its local override at teardown."""

    class CacheBackend:
        """Store unique keys."""

        def __init__(self) -> None:
            self.keys: set[str] = set()

        def add(self, key: str) -> bool:
            """Return whether the key was added."""
            if key in self.keys:
                return False
            self.keys.add(key)
            return True

    backend = CacheBackend()

    class CacheProxy:
        """Forward attribute operations to the backend."""

        def __getattr__(self, name: str) -> Any:
            return getattr(backend, name)

        def __setattr__(self, name: str, value: Any) -> None:
            setattr(backend, name, value)

        def __delattr__(self, name: str) -> None:
            delattr(backend, name)

    proxy = CacheProxy()
    failure = None
    try:
        flexmock(proxy).should_call("add").with_args("key").and_return(True).once()
    except FlexmockError as error:
        failure = str(error)
    assert failure is None, failure

    assert proxy.add("key") is True
    assert backend.keys == {"key"}
    flexmock_teardown()
    assert "add" not in vars(proxy)
    assert proxy.add("key") is False
