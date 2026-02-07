import socket
import os
import json
import time
from PyQt5.QtCore import QThread, pyqtSignal

class ServerThread(QThread):
    transfer_request = pyqtSignal(str, str, int)
    progress_update = pyqtSignal(int)
    transfer_complete = pyqtSignal(str)
    
    def __init__(self, port=5001, save_dir="Downloads"):
        super().__init__()
        self.port = port
        self.save_dir = save_dir
        if not os.path.exists(self.save_dir):
            os.makedirs(self.save_dir)
        self.running = True
        self.active_socket = None
        self.user_response = None 
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            self.server_socket.bind(('0.0.0.0', self.port))
            self.server_socket.listen(1)
        except Exception as e:
            print(f"Bind error: {e}")

    def run(self):
        while self.running:
            try:
                client_socket, addr = self.server_socket.accept()
                self.handle_client(client_socket, addr)
            except Exception as e:
                print(f"Server error: {e}")

    def handle_client(self, client_socket, addr):
        try:
            data = client_socket.recv(4096).decode('utf-8')
            metadata = json.loads(data)
            
            filename = metadata['filename']
            file_size = metadata['size']
            
            self.user_response = None
            self.transfer_request.emit(filename, addr[0], file_size)
            
            while self.user_response is None and self.running:
                time.sleep(0.1)
                
            if self.user_response == "ACCEPT":
                client_socket.send("ACK".encode('utf-8'))
                
                filepath = os.path.join(self.save_dir, filename)
                received_bytes = 0
                with open(filepath, 'wb') as f:
                    while received_bytes < file_size:
                        chunk = client_socket.recv(4096)
                        if not chunk:
                            break
                        f.write(chunk)
                        received_bytes += len(chunk)
                        progress = int((received_bytes / file_size) * 100)
                        self.progress_update.emit(progress)
                
                self.transfer_complete.emit(filename)
            else:
                client_socket.send("NACK".encode('utf-8'))
                
            client_socket.close()
        except Exception as e:
            print(f"Handler error: {e}")
            if client_socket:
                client_socket.close()

    def set_response(self, response):
        self.user_response = response

    def stop(self):
        self.running = False
        try:
            self.server_socket.close()
        except:
            pass
        self.quit()

class ClientThread(QThread):
    progress_update = pyqtSignal(int)
    transfer_complete = pyqtSignal()
    transfer_error = pyqtSignal(str)

    def __init__(self, host, port, filepath):
        super().__init__()
        self.host = host
        self.port = port
        self.filepath = filepath

    def run(self):
        try:
            filename = os.path.basename(self.filepath)
            filesize = os.path.getsize(self.filepath)
            
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((self.host, self.port))
            
            metadata = json.dumps({"filename": filename, "size": filesize})
            sock.send(metadata.encode('utf-8'))
            
            response = sock.recv(1024).decode('utf-8')
            if response != "ACK":
                self.transfer_error.emit("Transfer declined by user")
                sock.close()
                return

            sent_bytes = 0
            with open(self.filepath, 'rb') as f:
                while sent_bytes < filesize:
                    chunk = f.read(4096)
                    if not chunk:
                        break
                    sock.send(chunk)
                    sent_bytes += len(chunk)
                    progress = int((sent_bytes / filesize) * 100)
                    self.progress_update.emit(progress)
            
            sock.close()
            self.transfer_complete.emit()
            
        except Exception as e:
            self.transfer_error.emit(str(e))

