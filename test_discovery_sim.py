import socket
import json
import time
import threading

def listen_and_respond():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(('', 5000))
    print("Test listener started on port 5000 (Ctrl+C to stop)")
    
    try:
        while True:
            data, addr = sock.recvfrom(1024)
            message = json.loads(data.decode('utf-8'))
            
            if message.get("type") == "discovery":
                print(f"Received discovery from {addr[0]}")
                response = json.dumps({
                    "type": "response",
                    "host": socket.gethostbyname(socket.gethostname()), 
                    "port": 5001,
                    "device_name": "Test Device (Sim)"
                }).encode('utf-8')
                sock.sendto(response, addr)
                print(f"Sent response to {addr[0]}")
    except KeyboardInterrupt:
        print("\nStopping listener...")
    finally:
        sock.close()

if __name__ == "__main__":
    listen_and_respond()

