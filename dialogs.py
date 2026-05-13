import pyotp
import storage
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QFrame, QScrollArea, QWidget, QMessageBox, QSizePolicy
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont

DIALOG_STYLE = """
QDialog, QWidget {
    background-color: #1e1e2e;
    color: #e8e8ff;
    font-family: 'Segoe UI', sans-serif;
}
QLabel { color: #e8e8ff; font-size: 13px; }
QLineEdit {
    background-color: #2a2a3e;
    border: 1px solid #3d3f6b;
    border-radius: 6px;
    padding: 8px 12px;
    color: #e8e8ff;
    font-size: 13px;
}
QLineEdit:focus { border: 1px solid #6c63ff; }
QPushButton {
    border-radius: 6px;
    padding: 8px 16px;
    font-size: 13px;
    font-weight: 600;
}
QPushButton#primary {
    background-color: #6c63ff;
    color: white;
    border: none;
}
QPushButton#primary:hover { background-color: #7c73ff; }
QPushButton#secondary {
    background-color: transparent;
    color: #8888aa;
    border: 1px solid #3d3f6b;
}
QPushButton#secondary:hover { color: #e8e8ff; border-color: #6c63ff; }
QPushButton#danger {
    background-color: transparent;
    color: #ff6b6b;
    border: 1px solid #ff6b6b;
}
QPushButton#danger:hover { background-color: #ff6b6b; color: white; }
QPushButton#small {
    background-color: transparent;
    color: #8888aa;
    border: 1px solid #3d3f6b;
    padding: 4px 10px;
    font-size: 12px;
}
QPushButton#small:hover { color: #e8e8ff; }
QScrollArea { border: none; background: transparent; }
"""


class AddEditDialog(QDialog):
    saved = pyqtSignal()

    def __init__(self, parent=None, account_id=None):
        super().__init__(parent)
        self.account_id = account_id
        self.setWindowTitle("Sửa VPN" if account_id else "Thêm VPN")
        self.setModal(True)
        self.setMinimumWidth(440)
        self.setStyleSheet(DIALOG_STYLE)
        self._build_ui()
        if account_id:
            self._load_data()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(14)
        layout.setContentsMargins(24, 24, 24, 24)

        title = QLabel("✏️ Sửa tài khoản" if self.account_id else "➕ Thêm tài khoản VPN")
        title.setFont(QFont("", 14, QFont.Bold))
        layout.addWidget(title)

        # Name
        layout.addWidget(QLabel("Tên gợi nhớ"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("VPN Office, VPN Cloud...")
        layout.addWidget(self.name_input)

        # Fixed password
        layout.addWidget(QLabel("Mật khẩu cố định"))
        row1 = QHBoxLayout()
        self.fixed_input = QLineEdit()
        self.fixed_input.setPlaceholderText("Phần mật khẩu không đổi")
        self.fixed_input.setEchoMode(QLineEdit.Password)
        self.fixed_input.textChanged.connect(self._update_preview)
        row1.addWidget(self.fixed_input)
        btn_eye1 = QPushButton("👁")
        btn_eye1.setFixedWidth(38)
        btn_eye1.setObjectName("small")
        btn_eye1.setCheckable(True)
        btn_eye1.toggled.connect(lambda on: self.fixed_input.setEchoMode(
            QLineEdit.Normal if on else QLineEdit.Password))
        row1.addWidget(btn_eye1)
        layout.addLayout(row1)

        # TOTP secret
        layout.addWidget(QLabel("TOTP Secret Key  (chuỗi base32 từ Google Auth)"))
        row2 = QHBoxLayout()
        self.secret_input = QLineEdit()
        self.secret_input.setPlaceholderText("JBSWY3DPEHPK3PXP...")
        self.secret_input.setEchoMode(QLineEdit.Password)
        self.secret_input.textChanged.connect(self._update_preview)
        row2.addWidget(self.secret_input)
        btn_eye2 = QPushButton("👁")
        btn_eye2.setFixedWidth(38)
        btn_eye2.setObjectName("small")
        btn_eye2.setCheckable(True)
        btn_eye2.toggled.connect(lambda on: self.secret_input.setEchoMode(
            QLineEdit.Normal if on else QLineEdit.Password))
        row2.addWidget(btn_eye2)
        layout.addLayout(row2)

        # Scan QR Button
        self.btn_scan = QPushButton("📷  Quét mã QR từ ảnh")
        self.btn_scan.setObjectName("secondary")
        self.btn_scan.clicked.connect(self._scan_qr)
        layout.addWidget(self.btn_scan)

        # Preview
        preview_frame = QFrame()
        preview_frame.setStyleSheet("""
            QFrame { background: #252640; border-radius: 6px; border: 1px solid #3d3f6b; }
        """)
        prow = QHBoxLayout(preview_frame)
        prow.setContentsMargins(12, 10, 12, 10)
        pl = QLabel("Xem trước:")
        pl.setStyleSheet("color:#8888aa; font-size:12px; border:none;")
        prow.addWidget(pl)
        self.preview_lbl = QLabel("—")
        self.preview_lbl.setStyleSheet(
            "color:#6c63ff; font-weight:bold; font-size:14px; font-family:monospace; border:none;")
        prow.addWidget(self.preview_lbl, 1)
        layout.addWidget(preview_frame)

        # Buttons
        btn_row = QHBoxLayout()
        btn_cancel = QPushButton("Hủy")
        btn_cancel.setObjectName("secondary")
        btn_cancel.clicked.connect(self.reject)
        btn_save = QPushButton("💾  Lưu")
        btn_save.setObjectName("primary")
        btn_save.clicked.connect(self._save)
        btn_row.addWidget(btn_cancel)
        btn_row.addWidget(btn_save)
        layout.addLayout(btn_row)

    def _update_preview(self):
        fixed = self.fixed_input.text()
        secret = self.secret_input.text().strip().upper()
        if fixed or secret:
            totp_code = "??????"
            if secret:
                try:
                    totp_code = pyotp.TOTP(secret).now()
                except Exception:
                    totp_code = "?invalid?"
            self.preview_lbl.setText(f"{fixed}{totp_code}")
        else:
            self.preview_lbl.setText("—")

    def _scan_qr(self):
        from PyQt5.QtWidgets import QFileDialog
        from PIL import Image
        from pyzbar.pyzbar import decode
        from urllib.parse import urlparse, parse_qs, unquote

        path, _ = QFileDialog.getOpenFileName(self, "Chọn ảnh chứa mã QR", "", "Images (*.png *.jpg *.jpeg *.bmp)")
        if not path:
            return

        try:
            img = Image.open(path)
            decoded_objs = decode(img)
            if not decoded_objs:
                QMessageBox.warning(self, "Lỗi", "Không tìm thấy mã QR trong ảnh này.")
                return

            qr_data = decoded_objs[0].data.decode("utf-8")
            if not qr_data.startswith("otpauth://"):
                QMessageBox.warning(self, "Lỗi", "Mã QR không đúng định dạng OTP (otpauth://).")
                return

            # otpauth://totp/Label?secret=SECRET&issuer=Issuer
            parsed = urlparse(qr_data)
            params = parse_qs(parsed.query)

            secret = params.get("secret", [None])[0]
            if secret:
                self.secret_input.setText(secret.upper())
            
            # Try to get name from path (Label)
            label = parsed.path.lstrip("/")
            if ":" in label:
                label = label.split(":", 1)[1]
            if label:
                self.name_input.setText(unquote(label))

            QMessageBox.information(self, "Thành công", "Đã trích xuất thông tin từ mã QR!")
            self._update_preview()

        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Có lỗi xảy ra khi quét QR: {str(e)}")

    def _load_data(self):
        accounts = storage.load_accounts()
        for acc in accounts:
            if acc["id"] == self.account_id:
                self.name_input.setText(acc["name"])
                break
        fixed, secret = storage.get_credentials(self.account_id)
        self.fixed_input.setText(fixed)
        self.secret_input.setText(secret)
        self._update_preview()

    def _save(self):
        name = self.name_input.text().strip()
        fixed = self.fixed_input.text()
        secret = self.secret_input.text().strip().upper()
        if not name:
            QMessageBox.warning(self, "Thiếu thông tin", "Vui lòng nhập tên gợi nhớ.")
            return
        if not secret:
            QMessageBox.warning(self, "Thiếu thông tin", "Vui lòng nhập TOTP Secret Key.")
            return
        try:
            pyotp.TOTP(secret).now()  # validate secret
        except Exception:
            QMessageBox.critical(self, "Lỗi", "TOTP Secret Key không hợp lệ.\nKiểm tra lại chuỗi base32.")
            return
        storage.save_account(name, fixed, secret, self.account_id)
        self.saved.emit()
        self.accept()


class ManageDialog(QDialog):
    changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Quản lý tài khoản VPN")
        self.setModal(True)
        self.setMinimumWidth(480)
        self.setMinimumHeight(400)
        self.setStyleSheet(DIALOG_STYLE)
        self._build_ui()
        self._refresh()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(24, 24, 24, 24)

        header = QHBoxLayout()
        title = QLabel("⚙️  Quản lý tài khoản")
        title.setFont(QFont("", 14, QFont.Bold))
        header.addWidget(title)
        header.addStretch()
        btn_add = QPushButton("➕ Thêm mới")
        btn_add.setObjectName("primary")
        btn_add.clicked.connect(self._add)
        header.addWidget(btn_add)
        layout.addLayout(header)

        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet("color: #3d3f6b;")
        layout.addWidget(sep)

        # Scroll area for account list
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self.list_widget = QWidget()
        self.list_layout = QVBoxLayout(self.list_widget)
        self.list_layout.setSpacing(8)
        self.list_layout.setContentsMargins(0, 0, 0, 0)
        self.list_layout.addStretch()
        scroll.setWidget(self.list_widget)
        layout.addWidget(scroll, 1)

        btn_close = QPushButton("✅  Đóng")
        btn_close.setObjectName("secondary")
        btn_close.clicked.connect(self.accept)
        layout.addWidget(btn_close, alignment=Qt.AlignRight)

    def _refresh(self):
        # Clear existing items (except stretch)
        while self.list_layout.count() > 1:
            item = self.list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        accounts = storage.load_accounts()
        if not accounts:
            empty = QLabel("Chưa có tài khoản nào.\nNhấn ➕ Thêm mới để bắt đầu.")
            empty.setAlignment(Qt.AlignCenter)
            empty.setStyleSheet("color: #8888aa; font-size: 13px;")
            self.list_layout.insertWidget(0, empty)
        else:
            for i, acc in enumerate(accounts):
                self.list_layout.insertWidget(i, self._make_row(acc))

    def _make_row(self, acc):
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame { background:#252640; border-radius:8px; border:1px solid #3d3f6b; }
        """)
        row = QHBoxLayout(frame)
        row.setContentsMargins(14, 10, 10, 10)
        lbl = QLabel(f"🔐  {acc['name']}")
        lbl.setFont(QFont("", 13))
        row.addWidget(lbl, 1)
        btn_edit = QPushButton("✏️ Sửa")
        btn_edit.setObjectName("small")
        btn_edit.clicked.connect(lambda _, aid=acc["id"]: self._edit(aid))
        btn_del = QPushButton("🗑 Xóa")
        btn_del.setObjectName("danger")
        btn_del.clicked.connect(lambda _, aid=acc["id"], name=acc["name"]: self._delete(aid, name))
        row.addWidget(btn_edit)
        row.addWidget(btn_del)
        return frame

    def _add(self):
        dlg = AddEditDialog(self)
        dlg.saved.connect(self._on_change)
        dlg.exec_()

    def _edit(self, account_id):
        dlg = AddEditDialog(self, account_id=account_id)
        dlg.saved.connect(self._on_change)
        dlg.exec_()

    def _delete(self, account_id, name):
        reply = QMessageBox.question(
            self, "Xác nhận xóa",
            f"Bạn có chắc muốn xóa tài khoản\n\"{name}\"?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            storage.delete_account(account_id)
            self._on_change()

    def _on_change(self):
        self._refresh()
        self.changed.emit()
