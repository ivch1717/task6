"""References for Vulture's static analysis."""

from unittest.mock import Mock

from ru.hse.client.Client import Client
from tests.ru.hse.client.TestServerClientSystem import TestServerClientSystem

Client  # Instantiated by tests and by callers outside src.
TestServerClientSystem.server_for_tests  # An autouse pytest fixture.
Mock.return_value  # Read by Mock when a configured replacement is called.
Mock.side_effect  # Read by Mock to raise errors or produce a sequence of values.
