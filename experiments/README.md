# Experiments

Planned measurements for the representative operation (downloading a fixed file):

| Variable | Values |
|---|---|
| Added latency | 0 / 50 / 100 / 200 ms |
| Packet loss | 0 / 1 / 5 % |
| Concurrent clients | 1 / 5 / 10 |

Each configuration: at least 10 trials; report mean and spread of transfer completion time.

Raw results go in `experiments/results/` (git-ignored). Scripts and plots TBD.
