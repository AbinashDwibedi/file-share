import sys
from ui.P2PApp import P2PApp
from PyQt5.QtWidgets import QApplication


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = P2PApp()
    window.show()
    sys.exit(app.exec_())