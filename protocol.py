import json
import struct

MAX_JSON_SIZE = 65536 

# this function ensures that a socket receives  
# the requested number of bytes from TCP stream 

def recv_exact(socket, num_bytes):
    data = bytearray() #create an empty byte buffer(mutable) 

    while len(data) < num_bytes:   # this loop to continue until the buffer holds the target byte count. 
        chunk = socket.recv(num_bytes - len(data))
        
        if not chunk:
            raise ConnectionError("Connection was closed during chunk size validation")
        
        data.extend(chunk)          # append newly arrived chund to the end of the byte array 

    return bytes(data)              #convert the byte array into byte object (immmutable)


# Function serialize the python, prefixes its length and transmits it over the network. 

def send_json(socket, message):
    json_data = json.dumps(message).encode("utf-8") 

    if len(json_data) > MAX_JSON_SIZE:
        raise ValueError("JSON message exceeds maximun size")

    message_length = struct.pack("!I",len(json_data))
    
    socket.sendall(message_length + json_data)


# Funtion ready prefixed length byte , validate and receive the complete message and 
# oarsees JSON

def receive_json(socket):
    bytes_length = recv_exact(socket, 4)
    
    message_length = struct.unpack("!I", bytes_length)[0] # extract the first element in the tuple returned 

    if message_length == 0 or message_length > MAX_JSON_SIZE:
        raise ValueError("Invalid Json message length")

    message = recv_exact(socket, message_length)

    return json.loads(message.decode("utf-8"))
    
