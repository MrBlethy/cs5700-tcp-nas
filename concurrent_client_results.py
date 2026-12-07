import csv
from pathlib import Path
import matplotlib.pyplot as plt

RESULT_DIR = Path(__file__).resolve().parent / "result"
CSV_PATH = RESULT_DIR / "concurrency.csv"

clients = []
response_times = []

with open(CSV_PATH, "r", newline="") as file:
    reader = csv.DictReader(file)
    print("CSV headers:", reader.fieldnames)
    for row in reader:
        num_clients = int(row["concurrent_clients"])
        successful = int(row["successful"])
        errors = int(row["error"])

        if (
            num_clients in (1, 3, 5)
            and successful == num_clients * 20
            and errors == 0
            and num_clients not in clients
        ):
            clients.append(num_clients)
            response_times.append(float(row["mean_response"]))

results = sorted(zip(clients, response_times))
clients, response_times = map(list, zip(*results))

plt.figure(figsize=(8, 5))
plt.plot(clients, response_times, marker="o", linewidth=2)

plt.xlabel("Concurrent Clients")
plt.ylabel("Mean Response Time (ms)")
plt.title("TCP NAS: Response Time vs. Concurrency")
plt.xticks([1, 3, 5])
plt.grid(True, alpha=0.3)

for x, y in zip(clients, response_times):
    plt.annotate(f"{y:.3f} ms", (x, y),
                 xytext=(0, 10),
                 textcoords="offset points",
                 ha="center")

plt.tight_layout()
plt.xlim(0.5, 5.5)
plt.ylim(0, 3.0)
plt.xlim(plt.savefig(RESULT_DIR / "concurrency_graph.pdf"))
plt.xlim(plt.savefig(RESULT_DIR / "concurrency_graph.png", dpi=300))
plt.show()
