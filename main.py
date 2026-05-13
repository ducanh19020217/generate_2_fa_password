import sys
import signal
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QTimer
from PyQt5.QtNetwork import QLocalServer, QLocalSocket
from tray_app import TrayApp

LOCK_KEY = "autopassword2fa_lock"


def main():
    # --- Single instance guard ---
    test_socket = QLocalSocket()
    test_socket.connectToServer(LOCK_KEY)
    if test_socket.waitForConnected(300):
        print("[AutoPassword2FA] Already running. Exiting.")
        sys.exit(0)
    test_socket.close()

    lock_server = QLocalServer()
    QLocalServer.removeServer(LOCK_KEY)
    lock_server.listen(LOCK_KEY)

    # --- App ---
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setApplicationName("AutoPassword2FA")

    # Allow Ctrl+C to work instantly
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    timer = QTimer()
    timer.start(500)
    timer.timeout.connect(lambda: None)

    tray = TrayApp(app)
    tray.show()

    # Show welcome notification on first run
    from storage import load_accounts
    if not load_accounts():
        tray.showMessage(
            "AutoPassword 2FA",
            "Click vào icon 🔑 để thêm tài khoản VPN đầu tiên!",
            tray.Information, 4000
        )

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
