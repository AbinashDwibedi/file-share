import socket
import json
import time
from PyQt5.QtCore import QThread, pyqtSignal

class DiscoveryThread(QThread):
    device_found = pyqtSignal(str, int, str)

    def __init__(self, broadcast_port=5000):
        super().__init__()
        self.broadcast_port = broadcast_port
        self.running = True
        # here we are using udp socket.sock_dgram
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # at socket level we are setting the broadcast option
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        self.sock.settimeout(0.2)

    def run(self):
        # socket.gethostbyname() gives ip of a specific computer name
        # socket.gethostname() gives computer name
        message = json.dumps({"type": "discovery", "host": socket.gethostbyname(socket.gethostname())}).encode('utf-8')
        while self.running:
            try:
                # <broadcast is a special keyward which allows us to send broadcast to every computer on the local network
                self.sock.sendto(message, ('<broadcast>', self.broadcast_port))
                
                try:
                    data, addr = self.sock.recvfrom(1024)
                    response = json.loads(data.decode('utf-8'))
                    
                    if response.get("type") == "response":
                        self.device_found.emit(response['host'], response['port'], response.get('device_name', 'Unknown'))
                        self.running = False 
                except socket.timeout:
                    pass
                
                time.sleep(1)
            except Exception as e:
                print(f"Discovery error: {e}")
                time.sleep(1)

    def stop(self):
        self.running = False
        try:
            self.sock.close()
        except:
            pass
        self.quit()
        self.wait()

class BroadcastListener(QThread):
    def __init__(self, listen_port=5000):
        super().__init__()
        self.listen_port = listen_port
        self.running = True
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # Bind efficiently
        # Linux might need SO_REUSEADDR to allow multiple bindings if we run multiple instances or tests
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) 
        try:
            # this bind allows every listening request from every interface present in the laptop
            self.sock.bind(('', self.listen_port))
        except Exception as e:
            print(f"Listener Bind Error: {e}")
            self.running = False

    def run(self):
        while self.running:
            try:
                data, addr = self.sock.recvfrom(1024)
                message = json.loads(data.decode('utf-8'))
                
                if message.get("type") == "discovery":
                    # Respond with our details
                    my_ip = socket.gethostbyname(socket.gethostname())
                    # Skip if it's our own broadcast (optional, but good)
                    if message.get("host") == my_ip:
                         continue
                         
                    response = json.dumps({
                        "type": "response",
                        "host": my_ip, 
                        "port": 5001, # Default transfer server port
                        "device_name": socket.gethostname() # Or configured name
                    }).encode('utf-8')
                    self.sock.sendto(response, addr)
            except Exception as e:
                # print(f"Listener Error: {e}")
                pass
    
    def stop(self):
        self.running = False
        try:
            self.sock.close()
        except:
            pass
        self.quit()
        self.wait()