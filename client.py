from socket import *
import json
import struct
from protocol import send_json, receive_json


#create socket
clientSocket = socket(AF_INET, SOCK_STREAM)

#connect 
clientSocket.connect(("127.0.0.1", 5000))
print("connected to NAS server")

#request format
 
request = {"operation": "LIST"} # left here for testing purposes

send_json(clientSocket, request)

#server response 

response = receive_json(clientSocket)
print("NAS server response: ", response)

#close
clientSocket.close()
