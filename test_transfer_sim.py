import socket
import json
import time
import os
import threading

DEFAULT_PORT = 5001

def create_dummy_file(filename="test_file.txt", size_mb=1):
    with open(filename, "wb") as f:
        f.write(os.urandom(1024 * 1024 * size_mb))
    return filename

def simulate_sending_to_app(host='127.0.0.1', port=5001):
    print(f"\n--- Sending File to App ({host}:{port}) ---")
    filename = "test_send_to_app.txt"
    content = b'This is a test file sent FROM the simulation script TO the App.'
    
    with open(filename, 'wb') as f:
        f.write(content)
        
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect((host, port))
        print(f"Connected to {host}:{port}")
        
        metadata = json.dumps({"filename": filename, "size": len(content)})
        sock.send(metadata.encode('utf-8'))
        print("Sent metadata, waiting for App user to Accept...")
        
        sock.settimeout(None) # Wait indefinitely for user action
        response = sock.recv(1024).decode('utf-8')
        if response == "ACK":
            print("App Accepted! Sending file...")
            sock.send(content)
            print("File sent successfully.")
        else:
            print(f"App declined transfer (Response: {response})")
            
        sock.close()
    except ConnectionRefusedError:
        print("Error: Could not connect. Is the App running and Server started?")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if os.path.exists(filename):
            os.remove(filename)

def simulate_receiving_from_app(port=5001):
    print(f"\n--- Receiving File from App (Listening on port {port}) ---")
    print("Go to your App, click 'Send File', and enter 127.0.0.1 manually if needed (or rely on discovery).")
    
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server_sock.bind(('0.0.0.0', port))
        server_sock.listen(1)
        print("Waiting for connection...")
        
        client_sock, addr = server_sock.accept()
        print(f"Connection from {addr}")
        
        metadata_json = client_sock.recv(1024).decode('utf-8')
        try:
            metadata = json.loads(metadata_json)
            filename = metadata['filename']
            size = metadata['size']
            print(f"Incoming file: {filename} ({size} bytes)")
            
            # Auto-accept
            client_sock.send("ACK".encode('utf-8'))
            
            received = 0
            while received < size:
                chunk = client_sock.recv(4096)
                if not chunk: break
                received += len(chunk)
                # print(f"\rDownloading: {int(received/size*100)}%", end="")
            
            print("\nFile received successfully (simulated download).")
            
        except json.JSONDecodeError:
            print("Invalid metadata received.")
            client_sock.close()
            
        client_sock.close()
        
    except Exception as e:
        print(f"Server Error: {e}")
    finally:
        server_sock.close()

if __name__ == "__main__":
    while True:
        print("\n--- Simulation Menu ---")
        print("1. Simulate SENDING a file TO the App")
        print("2. Simulate RECEIVING a file FROM the App")
        print("3. Exit")
        choice = input("Select option: ")
        
        if choice == '1':
            simulate_sending_to_app()
        elif choice == '2':
            simulate_receiving_from_app()
        elif choice == '3':
            break
        else:
            print("Invalid option")

