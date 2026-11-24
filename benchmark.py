import csv
import time 
from pathlib import Path
import client
from concurrent.futures import ThreadPoolExecutor

RESULT_DIR = Path(__file__).resolve().parent / "result"
RESULT_DIR.mkdir(exist_ok=True)

CSV_PATH = RESULT_DIR / "concurrency.csv"

#saves result in a formatted csv file that preserve previosly results 
def save_result(result): 
    file_exists = CSV_PATH.exists()

    with open(CSV_PATH, "a", newline="") as file:
        writer = csv.DictWriter(
            file, 
            fieldnames=[
                "concurrent_clients",
                "operation_perClient",
                "mean_response",
                "successful",
                "error"
            ]
        )
        if not file_exists:
            writer.writeheader()
        writer.writerow(result)

# function execute a single complete measurement of DOWNLOAD to be later used 
def measure_download(request):
    print("Capturing DOWNLOAD execution time")
    
    success = False
    error = ""    
    start_time = time.perf_counter()
    
    try:                 
        response = client.execute_request(request)
        success = response is not  None and response.get("status", "").lower() == "success"
        error = "" if success else "DOWNLOAD_FAILED"

    except Exception as e:
        sucess = False
        error = str(e)
    
    end_time = time.perf_counter()
    duration_ms = (end_time - start_time) * 1000
    
    return {
        "duration_ms": duration_ms,
        "success": success,
        "error": error
        
    }

def client_worker(client_id, request):
    results = []
    
    for i in range(20):
        result = measure_download(request)  
        results.append(result)
    return results

def run_benchmark(num_clients, request):
    results= []

# each client get is own dedicated worker thread (tcp connection)
    with ThreadPoolExecutor(max_workers=num_clients) as executor:
        outputs = []
    # client worker is immediately launched by executed.sub
        for client_id in range(1, num_clients + 1):
            output = executor.submit(client_worker, client_id, request)
            outputs.append(output)
    # wait for the children thread to finish so their results can be aggregated 
        for output in outputs: 
            results.extend(output.result())
    
    mean_response = sum(r["duration_ms"] for r in results) / len(results)
    successful = sum(1 for r in results if r["success"])
    errors = len(results) - successful

    summary = {
        "concurrent_clients": num_clients,
        "operation_perClient": 20,
        "mean_response": round(mean_response, 3),
        "successful": successful,
        "error": errors
}
    save_result(summary)
    return summary
    

if __name__ == "__main__":
    num_clients = int(input("Enter concurrent clients (1, 3, or 5): "))

    if num_clients not in (1, 3, 5):
        raise ValueError("Choose 1, 3, or 5 clients")

    request = {
        "operation": "DOWNLOAD",
        "filename": "test.txt"
    }

    summary = run_benchmark(num_clients, request)
    print("Benchmark results:", summary)
