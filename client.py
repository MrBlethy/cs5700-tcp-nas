from socket import *
import json
import struct
import protocol
from pathlib import Path

DOWNLOAD_DIR = Path(__file__).resolve().parent / "downloads"
DOWNLOAD_DIR.mkdir(exist_ok=True)

#-----------------------------------Execute Client Request ----------------------------------------#
'''
This function handles the preliminary file preparation required for a file upload. 
It initiates a new Tcp connection for every request (Subject to improvment!)
'''
def execute_request(clientSocket, request):
    
    if (request.get("operation") == "UPLOAD"):                                  # Prepare file metadata before initating the Request. 
        file_path = Path(request["filename"]).expanduser().resolve()
                                        
        if not file_path.is_file():                                             # Validate that the file exists
            raise FileNotFoundError(f"File not found: {file_path}")

        request["filename"] = file_path.name                                    # include the file name metadata to the request 
        request["size"] = file_path.stat().st_size                              # include the file size to the metadata of the request
        
    protocol.send_json(clientSocket, request)                                   # transmit application layer request to the NAS server 

#----------------------------------- receive and Decode server's response  ---------------------------#   
     #server response 
    response = protocol.receive_json(clientSocket)
    print("NAS server response: ", response)

#----------------------------- Process the requested operations based on server status ---------------# 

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

    
    clientSocket.close()

#----------------------------------- Client's Socket Connection -----------------------------------#
def clientconnect():
 
        #create socket
        clientSocket = socket(AF_INET, SOCK_STREAM)

        #connect with server
        clientSocket.connect(("127.0.0.1", 5000))
        print("connected to NAS server")
        return clientSocket
#------------------------------------------ Downloading a file Operation logic ---------------------#
def download_file(clientSocket, response):

    filename = response["filename"]                                             # Extract filename from server response 
    file_size = response["size"]                                                # Extract size from server's response

    file_path = DOWNLOAD_DIR / filename                                         # Establish the destination file path

    with open(file_path, "wb") as file:                                         # Open destination file as byte stream in write mode 
        remaining = file_size                                                   # keep track the remaining byte left during transfer

        while remaining > 0:                                                    # enures a every chunk is 4096 or what ever is left if left than 4096
            chunk = protocol.recv_exact(clientSocket, min(4096, remaining))
            file.write(chunk)                                                   #write received byte chuck to destination filepath 
            remaining -= len(chunk)

    print("Download completed:", file_path)

#--------------------------------------- Uploading a file operation logic -------------------------#
def upload_file(clientSocket, file_path):

        with open(file_path, "rb") as file:                                 # Open src file as byte stream in write mode
            while True:
                chunk = file.read(4096)                                     # establish the size of each chuck of the data sent during transfer

                if not chunk:                                               # stop reading when the end of the file is reached 
                    break

                clientSocket.sendall(chunk)                                 # send the entire chuck through TCP

        # Receive serve final upload status 
        response = protocol.receive_json(clientSocket)
        print("Upload completed:", response)

