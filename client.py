from socket import *
import json
import struct
import protocol
from pathlib import Path

DOWNLOAD_DIR = Path(__file__).resolve().parent / "downloads"
DOWNLOAD_DIR.mkdir(exist_ok=True)

#create socket
clientSocket = socket(AF_INET, SOCK_STREAM)

#connect 
clientSocket.connect(("127.0.0.1", 5000))
print("connected to NAS server")

#request format
 
request = {"operation": "LIST"} # left here for testing purposes
#request = {"operation": "DOWNLOAD", "filename": "test.txt"}

# for testing
#file_path = DOWNLOAD_DIR / "test.txt"
#request = {"operation": "UPLOAD", "filename": "uploaded_test.txt", "size": file_path.stat().st_size}

protocol.send_json(clientSocket, request)

#server response 

response = protocol.receive_json(clientSocket)
print("NAS server response: ", response)

# Downloads
if request.get("operation") == "DOWNLOAD" and response.get("status") == "SUCCESS":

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
if request.get("operation") == "UPLOAD" and response.get("status") == "READY":

    with open(file_path, "rb") as file:
        while True:
            chunk = file.read(4096)

            if not chunk:
                break

            clientSocket.sendall(chunk)

    response = protocol.receive_json(clientSocket)
    print("Upload completed:", response)

#close
clientSocket.close()
