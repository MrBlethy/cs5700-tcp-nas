from socket import *
import json
import struct
from pathlib import Path
from protocol import send_json, receive_json
STORAGE_DIR = Path(__file__).resolve().parent / "storage"
MAX_JSON_SIZE = 65536

#create socket 
serverSocket = socket(AF_INET, SOCK_STREAM)

#BIND 
serverSocket.bind(("127.0.0.1", 5000))

#listen 
serverSocket.listen(5)
print("NAS server is listening on port 5000....")
 
#accept 
clientSocket, clientAddress = serverSocket.accept()
print("NAS server is now connected to :", clientAddress)

# client request format at server side 

request = receive_json(clientSocket)           # convert UTF bytes into python disctionary "string" : "string" 
print("message received", request ) 

if request.get("operation") == "LIST" : 
    files = [
        path.name
        for path in STORAGE_DIR.iterdir()
        if path.is_file()
    ]
    response = {
        "status": "SUCCESS", 
        "files" : files
    }
else :
    response = {
        "status": "ERROR",
        "code": "UNKNOWN_OPERATION"
    }
send_json(clientSocket, response)
#close
clientSocket.close()
serverSocket.close()
