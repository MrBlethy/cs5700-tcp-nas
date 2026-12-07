# Multithreaded TCP Network Attached Storage (NAS)

**Author:** Emmanuel Blethy\
**Course:** CS5700 -- Fundamentals of Computer Networking, Northeastern University

## Overview

A Python-based NAS supporting LIST, DOWNLOAD, and UPLOAD over TCP. The server uses a dedicated thread per connection, length-prefixed JSON control messages, and binary file transfers. The final implementation supports persistent TCP connections.

## Project structure

| File or directory | Purpose |
|---|---|
| `main.py` | Client CLI |
| `client.py`, `server.py` | TCP communication and request handling |
| `protocol.py`, `operations.py` | Message framing and file operations |
| `benchmark.py` | Concurrent DOWNLOAD benchmark |
| `concurrent_client_results.py`, `network_condition_results.py` | Graph generation |
| `storage/`, `downloads/` | Server files and downloaded files |
| `result/`, `captures/` | Benchmark results, graphs and packet captures |

## Setup

Tested on Ubuntu 24.04 with Python 3.12, using `127.0.0.1:5000`. The application uses the Python standard library; Matplotlib is needed for graphs.

``` bash
sudo apt update
sudo apt install python3 python3-venv iproute2 iputils-ping
python3 -m venv .venv
source .venv/bin/activate
pip install matplotlib
mkdir -p storage downloads result captures
```

## Run the application

From the project root, start the server in one terminal:

``` bash
python3 server.py
```

In another terminal, run the client commands from the project root:

``` bash
source .venv/bin/activate
python3 main.py LIST
python3 main.py DOWNLOAD random_file.mp3
python3 main.py UPLOAD upload_test.txt
python3 main.py --help
```

For UPLOAD, use a local file whose name does not already exist in server storage. Open additional terminals for simultaneous clients, or use the benchmark to generate concurrent requests automatically.

## Reproduce the experiments

The representative operation is DOWNLOAD. Use `random_file.mp3` (101,676,480 bytes), three clients and 20 downloads per client. If the original file is absent, generate a substitute of the same size:

``` bash
test -e storage/random_file.mp3 || head -c 101676480 /dev/urandom > storage/random_file.mp3
```

Run the benchmark with the server active:

``` bash
python3 benchmark.py
```

Example interactive inputs:

```text
save result file as: baseline_reproduction.csv
Enter a file to download: random_file.mp3
Enter concurrent clients (1, 3, or 5): 3
```

Each client performs 20 downloads automatically (60 total with three clients). Results are saved in `result/`. Use a unique result filename for each run. The benchmark is interactive and does not support `--help`.

### Network conditions

Run the following in a dedicated Linux test VM. NetEm affects the entire loopback interface. Remove each impairment before starting the next experiment.

``` bash
# Baseline (verify no impairment)
tc qdisc show dev lo
python3 benchmark.py

# 50 ms latency
sudo tc qdisc add dev lo root netem delay 50ms
python3 benchmark.py
sudo tc qdisc del dev lo root

# 5% packet loss
sudo tc qdisc add dev lo root netem loss 5%
python3 benchmark.py
sudo tc qdisc del dev lo root
```

After each run, verify the final downloaded file:

``` bash
sha256sum storage/random_file.mp3 downloads/random_file.mp3
```

If interrupted, remove the NetEm configuration you added before continuing.

### Other experiments

-   **Concurrency:** With no impairment, benchmark a 480-byte file using 1, 3 and 5 clients, with 20 downloads each. If needed, create a separate test file with `head -c 480 /dev/urandom > storage/concurrency_test.txt` (choose an unused filename).
-   **Server failure:** Start a large-file download (5 GiB in the research experiment), terminate the server with Ctrl+C during transfer, observe the client error, and restart the server manually.
-   **System improvement:** Repeat the three network conditions using the original and persistent-connection revisions, if both are available. The final source implements persistent connections.

## Graphs and packet captures

``` bash
python3 concurrent_client_results.py
python3 network_condition_results.py
```

Check the scripts' input paths before plotting new results. Preserve the original research CSVs.

Open the supplied captures in Wireshark: `baseline_control.pcapng`, `Latency_50ms_sample.pcapng`, and `packet_loss_5percent_sample.pcapng`. To collect new captures, select interface `lo` and use capture filter `tcp port 5000`.

## Technical report

See the accompanying final technical report for experimental results, protocol diagrams, Wireshark analysis, the persistent TCP improvement, and research limitations.

This is an educational prototype. Automatic reconnection and interrupted-transfer resumption are not implemented.

