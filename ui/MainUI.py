from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QFileDialog, QProgressBar, QMessageBox
from PyQt5.QtCore import Qt
from core.transfer import ServerThread, ClientThread
from utils.state import delete_state

class MainUI(QWidget):
    def __init__(self, state, parent_app=None):
        super().__init__()
        self.state = state
        self.parent_app = parent_app
        self.server_thread = None
        self.client_thread = None
        self.init_ui()
        self.start_server()

    def init_ui(self):
        layout = QVBoxLayout()
        
        self.info_label = QLabel(f"Connected to: {self.state.get('device_name', 'Unknown Device')} ({self.state['host']})")
        layout.addWidget(self.info_label)
        
        self.send_btn = QPushButton("Send File")
        self.send_btn.clicked.connect(self.select_file)
        layout.addWidget(self.send_btn)
        
        self.logout_btn = QPushButton("Disconnect")
        self.logout_btn.clicked.connect(self.handle_logout)
        layout.addWidget(self.logout_btn)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)
        
        self.status_label = QLabel("Ready")
        layout.addWidget(self.status_label)
        
        self.setLayout(layout)

    def start_server(self):
        self.server_thread = ServerThread()
        self.server_thread.transfer_request.connect(self.handle_transfer_request)
        self.server_thread.progress_update.connect(self.update_progress)
        self.server_thread.transfer_complete.connect(self.on_transfer_complete)
        self.server_thread.start()

    def handle_transfer_request(self, filename, sender, size):
        reply = QMessageBox.question(self, "Incoming File", f"Accept '{filename}' ({size} bytes) from {sender}?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.server_thread.set_response("ACCEPT")
            self.status_label.setText(f"Receiving {filename}...")
        else:
            self.server_thread.set_response("DECLINE")

    def update_progress(self, value):
        self.progress_bar.setValue(value)

    def on_transfer_complete(self, filename):
        self.status_label.setText(f"Received {filename} successfully!")
        QMessageBox.information(self, "Success", f"File '{filename}' received.")
        self.progress_bar.setValue(0)

    def select_file(self):
        filepath, _ = QFileDialog.getOpenFileName(self, "Select File")
        if filepath:
            self.send_file(filepath)

    def send_file(self, filepath):
        self.status_label.setText(f"Sending {filepath}...")
        host = self.state['host']
        # Assuming Data Transfer uses port 5001 as hardcoded in ServerThread default
        port = 5001 
        self.client_thread = ClientThread(host, port, filepath)
        self.client_thread.progress_update.connect(self.update_progress)
        self.client_thread.transfer_complete.connect(self.on_send_complete)
        self.client_thread.transfer_error.connect(self.on_error)
        self.client_thread.start()

    def on_send_complete(self):
        self.status_label.setText("File sent successfully!")
        QMessageBox.information(self, "Success", "File sent successfully.")
        self.progress_bar.setValue(0)

    def on_error(self, err):
        self.status_label.setText(f"Error: {err}")
        QMessageBox.critical(self, "Error", f"Transfer failed: {err}")

    def handle_logout(self):
        if self.server_thread:
            self.server_thread.stop()
        if self.parent_app:
            self.parent_app.handle_logout()
