import time
import pyotp
import storage
from dialogs import AddEditDialog, ManageDialog

from PyQt5.QtWidgets import (
    QSystemTrayIcon, QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame, QProgressBar, QScrollArea, QMenu, QAction
)
from PyQt5.QtCore import QTimer, Qt, QPoint, QRect, QSize
from PyQt5.QtGui import QIcon, QPixmap, QPainter, QColor, QFont, QBrush, QPen, QCursor


# ── Icon ──────────────────────────────────────────────────────────────────────

def _make_icon():
    size = 64
    pix = QPixmap(size, size)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    # body
    p.setBrush(QBrush(QColor("#6c63ff")))
    p.setPen(Qt.NoPen)
    p.drawRoundedRect(8, 28, 48, 30, 7, 7)
    # shackle
    pen = QPen(QColor("#a8a4ff"), 8)
    pen.setCapStyle(Qt.RoundCap)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)
    p.drawArc(16, 6, 32, 30, 0, 180 * 16)
    # keyhole
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(QColor("#1e1e2e")))
    p.drawEllipse(27, 36, 10, 10)
    p.drawRect(30, 43, 4, 8)
    p.end()
    return QIcon(pix)


# ── Popup window ──────────────────────────────────────────────────────────────

POPUP_STYLE = """
QWidget#popup {
    background-color: #1e1e2e;
    border: 1px solid #3d3f6b;
    border-radius: 10px;
}
QLabel { color: #e8e8ff; }
QScrollArea { border: none; background: transparent; }
QPushButton#copy_btn {
    background: #6c63ff;
    color: white;
    border: none;
    border-radius: 5px;
    padding: 5px 12px;
    font-size: 12px;
    font-weight: bold;
}
QPushButton#copy_btn:hover { background: #7c73ff; }
QPushButton#copy_btn:pressed { background: #5a54cc; }
QPushButton#bottom_btn {
    background: transparent;
    color: #8888aa;
    border: 1px solid #3d3f6b;
    border-radius: 5px;
    padding: 6px 14px;
    font-size: 12px;
}
QPushButton#bottom_btn:hover { color: #e8e8ff; border-color: #6c63ff; }
QPushButton#quit_btn {
    background: transparent;
    color: #ff6b6b;
    border: none;
    padding: 6px 14px;
    font-size: 12px;
}
QPushButton#quit_btn:hover { color: #ff8888; }
QProgressBar {
    background: #2a2a3e;
    border-radius: 3px;
    border: none;
    height: 4px;
}
QProgressBar::chunk { background: #6c63ff; border-radius: 3px; }
"""


class EntryCard(QFrame):
    def __init__(self, account, on_copy, parent=None):
        super().__init__(parent)
        self.account = account
        self.on_copy = on_copy
        self.setStyleSheet("""
            QFrame {
                background: #252640;
                border-radius: 8px;
                border: 1px solid #3d3f6b;
            }
        """)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(6)

        # Row 1: name + copy button
        top = QHBoxLayout()
        name_lbl = QLabel(f"🔐  {self.account['name']}")
        name_lbl.setFont(QFont("", 12, QFont.Bold))
        name_lbl.setStyleSheet("color: #c8c8ff; border: none;")
        top.addWidget(name_lbl, 1)
        self.copy_btn = QPushButton("📋 Copy")
        self.copy_btn.setObjectName("copy_btn")
        self.copy_btn.setFixedHeight(28)
        self.copy_btn.clicked.connect(self._do_copy)
        top.addWidget(self.copy_btn)
        layout.addLayout(top)

        # Row 2: password display
        self.pass_lbl = QLabel("...")
        self.pass_lbl.setFont(QFont("Monospace", 13, QFont.Bold))
        self.pass_lbl.setStyleSheet("color: #6c63ff; border: none; letter-spacing: 1px;")
        self.pass_lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)
        layout.addWidget(self.pass_lbl)

    def update_code(self):
        acc_id = self.account["id"]
        fixed, secret = storage.get_credentials(acc_id)
        if secret:
            try:
                totp = pyotp.TOTP(secret).now()
            except Exception:
                totp = "??????"
        else:
            totp = "??????"
        full = f"{fixed}{totp}"
        self.pass_lbl.setText(full)
        self._full_password = full

    def _do_copy(self):
        clipboard = QApplication.clipboard()
        clipboard.setText(getattr(self, "_full_password", ""))
        self.copy_btn.setText("✅ Copied!")
        QTimer.singleShot(2000, lambda: self.copy_btn.setText("📋 Copy"))


class PopupWidget(QWidget):
    def __init__(self, tray_app):
        super().__init__()
        self.tray_app = tray_app
        self.setObjectName("popup")
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_ShowWithoutActivating, False)
        self.setStyleSheet(POPUP_STYLE)
        self.setMinimumWidth(360)
        self._cards = []
        self._build_ui()
        QApplication.instance().installEventFilter(self)

    def eventFilter(self, obj, event):
        from PyQt5.QtCore import QEvent
        if event.type() == QEvent.MouseButtonPress and self.isVisible():
            if not self.geometry().contains(QCursor.pos()):
                self.hide()
        return False

    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(12, 12, 12, 12)
        outer.setSpacing(8)

        # Header
        header = QHBoxLayout()
        app_lbl = QLabel("🔑  AutoPassword 2FA")
        app_lbl.setFont(QFont("", 12, QFont.Bold))
        app_lbl.setStyleSheet("color: #e8e8ff;")
        header.addWidget(app_lbl, 1)
        self.timer_lbl = QLabel("⏱ 30s")
        self.timer_lbl.setStyleSheet("color: #8888aa; font-size: 12px;")
        header.addWidget(self.timer_lbl)
        outer.addLayout(header)

        # Progress bar for countdown
        self.progress = QProgressBar()
        self.progress.setRange(0, 30)
        self.progress.setValue(30)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(4)
        outer.addWidget(self.progress)

        # Scroll area for cards
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.cards_container = QWidget()
        self.cards_container.setStyleSheet("background: transparent;")
        self.cards_layout = QVBoxLayout(self.cards_container)
        self.cards_layout.setSpacing(8)
        self.cards_layout.setContentsMargins(0, 0, 0, 0)
        self.scroll.setWidget(self.cards_container)
        outer.addWidget(self.scroll, 1)

        # Empty state
        self.empty_lbl = QLabel("Chưa có tài khoản nào.\nNhấn ➕ Thêm VPN để bắt đầu.")
        self.empty_lbl.setAlignment(Qt.AlignCenter)
        self.empty_lbl.setStyleSheet("color: #8888aa; font-size: 13px;")
        outer.addWidget(self.empty_lbl)
        self.empty_lbl.hide()

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet("color: #3d3f6b;")
        outer.addWidget(sep)

        # Bottom buttons
        bottom = QHBoxLayout()
        btn_add = QPushButton("➕ Thêm VPN")
        btn_add.setObjectName("bottom_btn")
        btn_add.clicked.connect(self._add_account)
        btn_manage = QPushButton("⚙️  Quản lý")
        btn_manage.setObjectName("bottom_btn")
        btn_manage.clicked.connect(self._manage_accounts)
        btn_quit = QPushButton("Thoát")
        btn_quit.setObjectName("quit_btn")
        btn_quit.clicked.connect(QApplication.instance().quit)
        bottom.addWidget(btn_add)
        bottom.addWidget(btn_manage)
        bottom.addStretch()
        bottom.addWidget(btn_quit)
        outer.addLayout(bottom)

    def refresh_accounts(self):
        # Clear cards
        for card in self._cards:
            self.cards_layout.removeWidget(card)
            card.deleteLater()
        self._cards.clear()

        accounts = storage.load_accounts()
        if not accounts:
            self.scroll.hide()
            self.empty_lbl.show()
            self.setFixedHeight(180)
        else:
            self.empty_lbl.hide()
            self.scroll.show()
            for acc in accounts:
                card = EntryCard(acc, on_copy=None)
                card.update_code()
                self.cards_layout.addWidget(card)
                self._cards.append(card)
            # Adjust height: up to 5 cards visible
            n = min(len(accounts), 5)
            self.setFixedHeight(140 + n * 100)

    def tick(self):
        remaining = 30 - (int(time.time()) % 30)
        self.timer_lbl.setText(f"⏱ {remaining}s")
        self.progress.setValue(remaining)
        if remaining == 30:
            for card in self._cards:
                card.update_code()

    def show_near_tray(self):
        self.refresh_accounts()
        # Position: bottom-right of screen near tray
        screen = QApplication.primaryScreen().availableGeometry()
        x = screen.right() - self.width() - 10
        y = screen.bottom() - self.height() - 10
        self.move(x, y)
        self.show()
        self.raise_()
        self.activateWindow()

    def _add_account(self):
        self.hide()
        dlg = AddEditDialog()
        dlg.saved.connect(self.refresh_accounts)
        dlg.exec_()

    def _manage_accounts(self):
        self.hide()
        dlg = ManageDialog()
        dlg.changed.connect(self.refresh_accounts)
        dlg.exec_()


# ── Tray App ──────────────────────────────────────────────────────────────────

class TrayApp(QSystemTrayIcon):
    def __init__(self, app):
        super().__init__(_make_icon(), app)
        self.setToolTip("AutoPassword 2FA")
        self.popup = PopupWidget(self)

        # Right-click menu (minimal)
        menu = QMenu()
        menu.setStyleSheet("""
            QMenu { background: #1e1e2e; color: #e8e8ff; border: 1px solid #3d3f6b; padding: 4px; }
            QMenu::item { padding: 6px 20px; border-radius: 4px; }
            QMenu::item:selected { background: #6c63ff; }
        """)
        act_show = QAction("🔑  Mở AutoPassword 2FA", menu)
        act_show.triggered.connect(self._toggle_popup)
        act_quit = QAction("❌  Thoát", menu)
        act_quit.triggered.connect(app.quit)
        menu.addAction(act_show)
        menu.addSeparator()
        menu.addAction(act_quit)
        self.setContextMenu(menu)

        self.activated.connect(self._on_activated)

        # Timer: tick every second
        self._timer = QTimer()
        self._timer.timeout.connect(self._tick)
        self._timer.start(1000)

    def _on_activated(self, reason):
        if reason in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick):
            self._toggle_popup()

    def _toggle_popup(self):
        if self.popup.isVisible():
            self.popup.hide()
        else:
            self.popup.show_near_tray()

    def _tick(self):
        if self.popup.isVisible():
            self.popup.tick()
        # Update tooltip with remaining time
        remaining = 30 - (int(time.time()) % 30)
        self.setToolTip(f"AutoPassword 2FA  —  ⏱ {remaining}s")
