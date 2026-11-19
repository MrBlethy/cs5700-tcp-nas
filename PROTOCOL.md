# Application-Layer Protocol

Draft spec for the TCP-based network-attached storage service.

## Framing

TCP is a byte stream, so every message boundary is made explicit.

- **Control messages**: a 4-byte unsigned length in network byte order (big-endian,
  `struct.pack("!I", n)`), followed by `n` bytes of UTF-8 JSON.
- Control messages larger than `MAX_CONTROL_MSG_BYTES` (64 KiB) are rejected with
  `ERROR{code: "TOO_LARGE"}` and the connection is closed.
- **File payloads**: raw bytes sent immediately after the control message that declares
  their `size`. The receiver reads exactly `size` bytes.

## Messages

| Type | Direction | Fields | Meaning |
|---|---|---|---|
| `UPLOAD` | C → S | `filename`, `size` | Request to store a file |
| `DOWNLOAD` | C → S | `filename` | Request to retrieve a file |
| `LIST` | C → S | — | Request list of stored files |
| `READY` | S → C | — | Server is ready to receive upload bytes |
| `FILE_DATA` | S → C | `filename`, `size` | Followed by `size` raw file bytes |
| `SUCCESS` | S → C | optional: `files` | Operation completed |
| `ERROR` | S → C | `code`, `message` | Request failed |

Every JSON message has a `type` field, e.g. `{"type": "DOWNLOAD", "filename": "a.txt"}`.

### Error codes

| Code | When |
|---|---|
| `BAD_REQUEST` | Malformed JSON, unknown `type`, missing fields |
| `INVALID_FILENAME` | Filename contains `/`, `\`, `..`, or is empty |
| `NOT_FOUND` | Requested file does not exist |
| `TOO_LARGE` | Control message or upload exceeds server limits |
| `INTERNAL` | Server-side I/O failure |

## Exchanges

### UPLOAD

```
C → S  UPLOAD {filename, size}
S → C  READY                      (or ERROR, and the exchange ends)
C → S  <size raw bytes>
S → C  SUCCESS                    (or ERROR)
```

### DOWNLOAD

```
C → S  DOWNLOAD {filename}
S → C  FILE_DATA {filename, size} (or ERROR, and the exchange ends)
S → C  <size raw bytes>
```

### LIST

```
C → S  LIST
S → C  SUCCESS {files: [{name, size}, ...]}
```

## Connection lifetime

TODO: decide whether a connection carries one request or many (persistent).

## Open questions

- Integrity check: include a SHA-256 `checksum` field in `UPLOAD` / `FILE_DATA`?
- Overwrite policy when uploading an existing filename.
