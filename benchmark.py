import csv
import time 
from pathlib import Path
import client
from concurrent.futures import ThreadPoolExecutor

RESULT_DIR = Path(__file__).resolve().parent / "result"
RESULT_DIR.mkdir(exist_ok=True)

#------------------------------------------- Benchmark data saved unto a file ----------------------------------------#
CSV_PATH = RESULT_DIR / input("save result file as: \n")

'''
    saves result in a formatted csv file that preserve previosly results 
'''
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
#-----------------------------------------Measure a single Download performance ---------------------------------------#
def measure_download(clientSocket, request):
    print("Capturing DOWNLOAD execution time")
    
    # operation status and error message initialization 
    success = False
    error = ""    
    # Record the start time 
    start_time = time.perf_counter()
    
    try:                 
        response = client.execute_request(clientSocket, request)                                    # Execute the download using a established TCP connection 
        success = response is not  None and response.get("status", "").lower() == "success"         # verifies that the server returned a successfull connection
        error = "" if success else "DOWNLOAD_FAILED"                                                # Record an error if message was unsucessfull

    # Mark a connection unsucessful if an Exception Error occes 
    except Exception as e:
        sucess = False
        error = str(e)
    # Record the Stop Time of the measurement 
    end_time = time.perf_counter()
    # Calculate the duration and convert it from seconds to milliseconds
    duration_ms = (end_time - start_time) * 1000
    
    # Return the individual operation measurement
    return {
        "duration_ms": duration_ms,
        "success": success,
        "error": error
        
    }
#--------------------------------------------- Launch a single thread worker ----------------------------------------#
'''
    Function establishes a single Persistent TCP connection and run a 20 downloads 
    and saves the results to file. 
    input client id, request 
    output result 
'''
def client_worker(client_id, request):
    results = []                                                                                # Storing measurement in results
    with client.clientconnect() as clientSocket:                                                # Establish one TCP connection 
    
        # Execute 20 sequential download using the existing connection and save result to results 
        for i in range(20):
            result = measure_download(clientSocket, request)  
            results.append(result)
        return results

#---------------------------------------------------Concurrent Client Benchmark----------------------------------------#

def run_benchmark(num_clients, request):
    results= []

# each client get is own dedicated worker thread (tcp connection)
    with ThreadPoolExecutor(max_workers=num_clients) as executor:
        outputs = []
    # client worker is immediately launched by executor.submit
        for client_id in range(1, num_clients + 1):
            output = executor.submit(client_worker, client_id, request)                             # Schedule a client worker to execute the 20 operation 
            outputs.append(output)                                                                  
    #  Retrieve the result from every submitted client worker 
        for output in outputs: 
            results.extend(output.result())                                                         # waits for child thread to complete so results can be conbined 
    
#--------------------------------------- Calculate Performance Metrics -----------------------------------------------#

    mean_response = sum(r["duration_ms"] for r in results) / len(results)                           #average response time accross all operations
    successful = sum(1 for r in results if r["success"])                                            # Count the total number of successful  Operations
    errors = len(results) - successful                                                              # Extract error coun

#----------------------------------------- Prepare Benchmark summerary ----------------------------------------------#
    summary = {
        "concurrent_clients": num_clients,
        "operation_perClient": 20,
        "mean_response": round(mean_response, 3),
        "successful": successful,
        "error": errors
}
    save_result(summary)
    return summary
    
#--------------------------------------------- Benchmark Program Entry Point ---------------------------------------#
if __name__ == "__main__":

    filename = input("Enter a file to download: ")
    num_clients = int(input("Enter concurrent clients (1, 3, or 5): "))

    if num_clients not in (1, 3, 5):
        raise ValueError("Choose 1, 3, or 5 clients")

    request = {
        "operation": "DOWNLOAD",
         "filename": filename
    }

    summary = run_benchmark(num_clients, request)
    print("Benchmark results:", summary)
