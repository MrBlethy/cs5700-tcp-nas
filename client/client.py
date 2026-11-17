"""Command-line client for the TCP file-storage service.

Usage:
    python -m client.client list
    python -m client.client upload path/to/file
    python -m client.client download <filename> [--out-dir downloads]
"""

import argparse
import socket

from common.protocol import DEFAULT_HOST, DEFAULT_PORT


def do_list(sock: socket.socket) -> None:
    # TODO: implement
    raise NotImplementedError


def do_upload(sock: socket.socket, path: str) -> None:
    # TODO: implement
    raise NotImplementedError


def do_download(sock: socket.socket, filename: str, out_dir: str) -> None:
    # TODO: implement
    raise NotImplementedError


def main() -> None:
    parser = argparse.ArgumentParser(description="TCP file-storage client")
    parser.add_argument("--host", default=DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="List files stored on the server")

    up = sub.add_parser("upload", help="Upload a local file")
    up.add_argument("path")

    down = sub.add_parser("download", help="Download a stored file")
    down.add_argument("filename")
    down.add_argument("--out-dir", default="downloads")

    args = parser.parse_args()

    with socket.create_connection((args.host, args.port)) as sock:
        if args.command == "list":
            do_list(sock)
        elif args.command == "upload":
            do_upload(sock, args.path)
        elif args.command == "download":
            do_download(sock, args.filename, args.out_dir)


if __name__ == "__main__":
    main()
