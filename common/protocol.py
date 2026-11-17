"""Shared wire-protocol helpers used by both server and client.

See PROTOCOL.md for the message formats and exchange sequences.
"""

import socket

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 5700

LENGTH_PREFIX_BYTES = 4
MAX_CONTROL_MSG_BYTES = 64 * 1024
CHUNK_SIZE = 64 * 1024


class ProtocolError(Exception):
    """Raised when a peer sends malformed or out-of-spec data."""


def recv_exact(sock: socket.socket, n: int) -> bytes:
    """Read exactly n bytes from sock, or raise if the connection closes early."""
    # TODO: implement
    raise NotImplementedError


def send_msg(sock: socket.socket, msg: dict) -> None:
    """Send a JSON control message with a 4-byte big-endian length prefix."""
    # TODO: implement
    raise NotImplementedError


def recv_msg(sock: socket.socket) -> dict:
    """Receive one length-prefixed JSON control message."""
    # TODO: implement
    raise NotImplementedError
