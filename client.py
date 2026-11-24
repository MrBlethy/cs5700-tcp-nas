from socket import *
import json
import struct
import protocol
from pathlib import Path

DOWNLOAD_DIR = Path(__file__).resolve().parent / "downloads"
DOWNLOAD_DIR.mkdir(exist_ok=True)

def execute_request(request):
    
    if (request.get("operation") == "UPLOAD"):
        file_path = Path(request["filename"]).expanduser().resolve()
        
        if not file_path.is_file():
            raise FileNotFoundError(f"File not found: {file_path}")
        request["filename"] = file_path.name
        request["size"] = file_path.stat().st_size
    
    clientSocket = None

    try: 
        #create socket
        clientSocket = socket(AF_INET, SOCK_STREAM)

        #connect 
        clientSocket.connect(("127.0.0.1", 5000))
        print("connected to NAS server")
 
        protocol.send_json(clientSocket, request)
        #server response 

        response = protocol.receive_json(clientSocket)
        print("NAS server response: ", response)
    
        #Request processing
        if request.get("operation") == "LIST":
            if response.get("status", "").lower() == "success":
                print("Files available:", response.get("files", []))

        elif request.get("operation") == "DOWNLOAD":
            if response.get("status", "").lower() == "success":
                download_file(clientSocket, response)
        elif request.get("operation") == "UPLOAD":
            if response.get("status", "").lower() == "ready":
                upload_file(clientSocket, file_path)
       
        return response
 
    finally:
        #close
        clientSocket.close()

# Download
def download_file(clientSocket, response):

    filename = response["filename"]
    file_size = response["size"]

    file_path = DOWNLOAD_DIR / filename

    with open(file_path, "wb") as file:
        remaining = file_size

        while remaining > 0:
            chunk = protocol.recv_exact(clientSocket, min(4096, remaining))
            file.write(chunk)
            remaining -= len(chunk)

    print("Download completed:", file_path)

# Uploads
def upload_file(clientSocket, file_path):

        with open(file_path, "rb") as file:
            while True:
                chunk = file.read(4096)

                if not chunk:
                    break

                clientSocket.sendall(chunk)

        response = protocol.receive_json(clientSocket)
        print("Upload completed:", response)


