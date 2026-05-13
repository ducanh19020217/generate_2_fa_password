#!/bin/bash

# --- 1. Install System Dependencies ---
echo "--- Installing system dependencies (sudo password may be required) ---"
sudo apt update
sudo apt install -y python3-pip python3-pyqt5 xclip libsecret-1-0 libzbar0

# --- 2. Install Python Packages ---
echo "--- Installing python requirements ---"
pip3 install -r requirements.txt

# --- 3. Create Autostart Entry ---
echo "--- Setting up autostart ---"
AUTOSTART_DIR="$HOME/.config/autostart"
mkdir -p "$AUTOSTART_DIR"

APP_PATH=$(pwd)/main.py

cat > "$AUTOSTART_DIR/autopassword2fa.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=AutoPassword2FA
Comment=Automatic VPN Password + TOTP Generator
Exec=python3 $APP_PATH
Icon=security-high
Terminal=false
Categories=Utility;Security;
X-GNOME-Autostart-enabled=true
EOF

chmod +x "$AUTOSTART_DIR/autopassword2fa.desktop"
mkdir -p "$HOME/.local/share/applications"
cp "$AUTOSTART_DIR/autopassword2fa.desktop" "$HOME/.local/share/applications/"


# --- 4. Final instructions ---
echo ""
echo "--------------------------------------------------------"
echo "✅ Cài đặt hoàn tất!"
echo "1. Để chạy app ngay bây giờ: python3 main.py"
echo "2. App sẽ tự động chạy mỗi khi bạn đăng nhập Ubuntu."
echo "3. Kiểm tra icon 🔑 trên thanh Taskbar (System Tray)."
echo "--------------------------------------------------------"
