import csv
from pathlib import Path
import matplotlib.pyplot as plt

RESULT_DIR = Path(__file__).resolve().parent / "result"

GRAPH_PATHS = {
    "Baseline": RESULT_DIR / "Baseline_result_20Downloads_3Clients",
    "50 ms Latency": RESULT_DIR / "Latency_50ms_20Downloads_3Clients",
    "5% Packet Loss": RESULT_DIR / "Packetloss_5percent_20Downloads_3Clients"
}

conditions = []
response_times = []

# Read each dataset
for condition, path in GRAPH_PATHS.items():
    with open(path, "r", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            conditions.append(condition)
            response_times.append(float(row["mean_response"]))

# Generate comparative bar graph
plt.figure(figsize=(8, 5))

plt.bar(conditions, response_times)

plt.xlabel("Network Conditions")
plt.ylabel("Mean Response Time (ms)")
plt.title("TCP NAS: Impact of Network Conditions\n"
          "3 Concurrent Clients - 20 Downloads per Client")

plt.grid(axis="y", alpha=0.3)

# Annotate each bar with its measured response time
for x, y in zip(conditions, response_times):
    plt.annotate(
        f"{y:.3f} ms",
        (x, y),
        xytext=(0, 10),
        textcoords="offset points",
        ha="center"
    )

plt.ylim(0, max(response_times) * 1.15)

plt.tight_layout()

# Save graph for the technical report
plt.savefig(RESULT_DIR / "network_conditions.pdf")
plt.savefig(RESULT_DIR / "network_conditions.png", dpi=300)

plt.show()
