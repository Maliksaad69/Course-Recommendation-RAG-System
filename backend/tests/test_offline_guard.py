import socket

import pytest


@pytest.fixture(autouse=True)
def block_network():
    """Ensure tests run 100% offline without external network sockets."""

    def guarded_connect(*args, **kwargs):
        raise RuntimeError(
            "External network connection attempted during offline unit test execution!"
        )

    original_connect = socket.socket.connect
    socket.socket.connect = guarded_connect
    yield
    socket.socket.connect = original_connect
