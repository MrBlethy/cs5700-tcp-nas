import json
import struct

MAX_JSON_SIZE = 65536 

'''
    This function ensures that a socket receives  the requested number of bytes from TCP stream 
         input: socket, number of bytes expcted from tcp stream 
         output: inmmutable data byte object 
'''
def recv_exact(socket, num_bytes, allow_eof=False):
    data = bytearray()                                              #create an empty byte buffer  (mutable) 

    while len(data) < num_bytes:                                    # while receiving the request number of bytes . 
        chunk = socket.recv(num_bytes - len(data))                  # add the remaining byte into chunk
        
        # detect that the remote has lost connection during tranfer
        if not chunk:
            if allow_eof and len(data) == 0:
                raise EOFError("Client closed the session\n")         # detection session close due to eof or empty byte. 
            raise ConnectionError("Connection interrupted during reception\n")
        
        data.extend(chunk)                                           # append newly arrived chunk to the end of the byte array 

    return bytes(data)                                               #convert the byte array into byte object (immmutable)

'''
Function converts a python object into a json bytes
        prefix its length and transmit the messade via TCP
            input :  python object 
            output : json byte 
'''

def send_json(socket, message):


    json_data = json.dumps(message).encode("utf-8")                 # serialize the python object and encode it in to UTF-8

    # packet over size validation check 
    if len(json_data) > MAX_JSON_SIZE:
        raise ValueError("JSON message exceeds maximun size\n")

    message_length = struct.pack("!I",len(json_data))               # encode (prefix) the json data  into a 4 unsigned integer (I) byte(struct.pack)
    
    socket.sendall(message_length + json_data)                      # send the mesage size followed by the json byte 


'''
    Function receve the message length , receive the JSon byte and converts it back into a python object.
        input: json byte
        output: python object
'''

def receive_json(socket):
    bytes_length = recv_exact(socket, 4, allow_eof=True)           # Receive the 4 byte message length header but allow norm termination ifno bytes were received 
    
    message_length = struct.unpack("!I", bytes_length)[0]           # Decode the header and extract the message length  

    # message length validation error check 
    if message_length == 0 or message_length > MAX_JSON_SIZE:
        raise ValueError("Invalid Json message length\n")

    
    message = recv_exact(socket, message_length)                    # receive the exact message length specified in head 

    return json.loads(message.decode("utf-8"))                      # decode the UTF-8 json bytes and construct it into a python object 
    
