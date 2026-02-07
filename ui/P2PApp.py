from PyQt5.QtWidgets import QMainWindow, QApplication, QMessageBox, QStackedWidget
from utils.state import get_state, check_online, save_state, delete_state
from ui.DiscoveryUI import DiscoveryUI
from core.discover import BroadcastListener

class P2PApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("P2P File Share")
        self.resize(800, 600)
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        # Start listening for others trying to discover us
        self.broadcast_listener = BroadcastListener()
        self.broadcast_listener.start()

        self.discovery_ui = DiscoveryUI()
        self.discovery_ui.device_selected.connect(self.handle_discovery_success)
        self.stack.addWidget(self.discovery_ui)

        self.launch_logic()

    def launch_logic(self):
        state = get_state()
        if state:
            # For now simple check, might need better logic later
            is_online = check_online(state["host"], state["port"], 3) # check_online(state["host"], state["port"], 3)
            if is_online:
                self.show_main_ui(state)
            else:
                reply = QMessageBox.question(self, "Device offline", f"saved device {state['host']}:{state['port']} is offline", QMessageBox.Yes | QMessageBox.No)
                if reply == QMessageBox.Yes:
                    self.show_discovery_ui()
                else:
                    self.show_main_ui(state)
        else:
            self.show_discovery_ui()

    def handle_discovery_success(self, host, port, name):
        save_state(host, port, name)
        # Reload logic to pick up the new state and show main UI
        self.launch_logic()

    def handle_logout(self):
        delete_state()
        self.show_discovery_ui()

    def show_main_ui(self, state):
        from ui.MainUI import MainUI
        self.main_ui = MainUI(state, self)
        self.stack.addWidget(self.main_ui)
        self.stack.setCurrentWidget(self.main_ui)
        self.setWindowTitle(f"P2P File Share - Connected to {state['device_name']}")

    def show_discovery_ui(self):
        self.stack.setCurrentWidget(self.discovery_ui)
        self.discovery_ui.start_discovery()