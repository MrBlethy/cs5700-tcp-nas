"""Concurrent TCP file-storage server (one handler thread per client).

Usage:
    python -m server.server --host 0.0.0.0 --port 5700 --storage-dir storage
"""

import argparse
import socket

from common.protocol import DEFAULT_HOST, DEFAULT_PORT


def handle_client(conn: socket.socket, addr, storage_dir: str) -> None:
    """Process requests from one connected client until it disconnects."""
    # TODO: implement UPLOAD / DOWNLOAD / LIST handling
    raise NotImplementedError


def serve(host: str, port: int, storage_dir: str) -> None:
    """Accept connections and spawn a handler thread for each client."""
    # TODO: implement
    raise NotImplementedError


def main() -> None:
    parser = argparse.ArgumentParser(description="TCP file-storage server")
    parser.add_argument("--host", default=DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--storage-dir", default="storage")
    args = parser.parse_args()
    serve(args.host, args.port, args.storage_dir)


if __name__ == "__main__":
    main()
