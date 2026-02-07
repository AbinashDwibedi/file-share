from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton
from PyQt5.QtCore import Qt, pyqtSignal
from core.discover import DiscoveryThread

class DiscoveryUI(QWidget):
    device_selected = pyqtSignal(str, int, str)

    def __init__(self):
        super().__init__()
        self.init_ui()
        self.discovery_thread = None

    def init_ui(self):
        layout = QVBoxLayout()
        self.status_label = QLabel("Scanning for devices...")
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label)
        self.setLayout(layout)

    def start_discovery(self):
        self.status_label.setText("Scanning for devices...")
        self.discovery_thread = DiscoveryThread()
        self.discovery_thread.device_found.connect(self.on_device_found)
        self.discovery_thread.start()

    def stop_discovery(self):
        if self.discovery_thread:
            self.discovery_thread.stop()
            self.discovery_thread = None

    def on_device_found(self, host, port, name):
        self.status_label.setText(f"Found {name} at {host}:{port}")
        self.stop_discovery()
        self.device_selected.emit(host, port, name)