#!/bin/bash

echo "--- Đang gỡ bỏ AutoPassword2FA ---"

# 1. Tắt app nếu đang chạy
pkill -f main.py

# 2. Xóa file autostart
rm -f "$HOME/.config/autostart/autopassword2fa.desktop"

# 3. Xóa file shortcut trong menu ứng dụng
rm -f "$HOME/.local/share/applications/autopassword2fa.desktop"

# 4. (Tùy chọn) Xóa dữ liệu cấu hình
read -p "Bạn có muốn xóa toàn bộ dữ liệu tài khoản VPN đã lưu không? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]
{
    rm -rf "$HOME/.config/autopassword2fa"
    echo "Đã xóa dữ liệu cấu hình."
}

echo "--- Gỡ bỏ hoàn tất! ---"
