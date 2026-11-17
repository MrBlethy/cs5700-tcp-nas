# Simple Networked File-Storage Service
Project Title: Design and Implementation of a Concurrent TCP-Based Network Attached Storage System

Concurrent TCP-based network-attached storage service (CS 5700 individual project).
Multiple clients can upload, download, and list files on a central server over TCP.

## Layout

```
common/       shared protocol helpers (framing, constants)
server/       multithreaded server (one handler thread per client)
client/       command-line client
tests/        pytest suite
experiments/  measurement plan, scripts, and results
storage/      server-side file storage (contents git-ignored)
PROTOCOL.md   application-layer protocol spec
```

## Setup

Requires Python 3.10+.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
```

## Usage

```bash
# Terminal 1
python -m server.server --host 0.0.0.0 --port 5700 --storage-dir storage

# Terminal 2
python -m client.client list
python -m client.client upload path/to/file
python -m client.client download file.txt --out-dir downloads
```

## Development

```bash
ruff check .
pytest -v
```

CI runs both on every push and pull request.

## Architecture

TODO: diagram and description of the threading model.

## Results

TODO: experiment results and graphs.
