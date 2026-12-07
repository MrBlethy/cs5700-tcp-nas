from socket import *
import threading
import json
import struct
from pathlib import Path
from protocol import send_json, receive_json
import operations
STORAGE_DIR = Path(__file__).resolve().parent / "storage"

MAX_JSON_SIZE = 65536
#------------------------------Socket Connection---------------------------------------#
def serverconnect():
    #create socket 
    with socket(AF_INET, SOCK_STREAM) as serverSocket:
    #BIND 
        serverSocket.bind(("127.0.0.1", 5000))
    #listen 
        serverSocket.listen(5)
    #------------------------------Server persistence-------------------------------------#
        try:
            while True: 
                print("NAS server is now listening on port 5000.")
                print("waiting for incomming connection.....")
                clientSocket, clientAddress = serverSocket.accept()
                print("NAS server is now connected to :", clientAddress)
                thread = threading.Thread(target=handleClientRequest,
                    args=(clientSocket, ), 
                    daemon=True,
                    )
                thread.start()
        except KeyboardInterrupt:  
            print("\n[SHUTDOWN] NAS server stopped")
    

#----------------------------Server handles client Request----------------------------#  

def handleClientRequest(clientSocket):
    with clientSocket:
        print(
            f"[WORKER {threading.get_ident()}] "                    # returs the thread ID
            f"Handling client {clientSocket.getpeername()}"         # returns the connect client's IP address
            )
#------------------- Recieves Json request ( the deserialized python object from client-----------#
        while True:
            try:
                request = receive_json(clientSocket)
                print("message received", request )
            except EOFError:
                break
#---------------------------Process Client Operations Requests ----------------------#
            try:
                if request.get("operation") == "LIST" : 
                    response = operations.list_files(STORAGE_DIR)

                elif request.get("operation") == "DOWNLOAD":
                    filename = request.get("filename")
                    response = operations.download_file(STORAGE_DIR, filename)
        
                elif request.get("operation") == "UPLOAD":
                    filename = request.get("filename")
                    file_size = request.get("size")
                    response = operations.upload_file(
                        STORAGE_DIR, filename, file_size, clientSocket)
                else:
                    response = {
                        "status": "ERROR",
                        "code": "UNKNOWN_OPERATION"
                     }

                send_json(clientSocket, response)

#----------------- Server download logic for larger file download----------------------#  
                if request.get("operation") == "DOWNLOAD" and response.get("status") == "SUCCESS":
                    file_path = STORAGE_DIR / filename
                    with open(file_path, "rb") as file: 
                        while True:
                            chunk = file.read(4096)
        
                            if not chunk: 
                                break
                            clientSocket.sendall(chunk)
            except ConnectionError as e:
                print("COnnection interrupted\n")    
                break
        print(f"[DISCONNECTED]{clientSocket} disconnected\n")

if __name__ == "__main__":
    serverconnect()
