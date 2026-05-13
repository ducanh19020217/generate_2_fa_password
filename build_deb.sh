#!/bin/bash

APP_NAME="autopassword2fa"
VERSION="1.0.0"
BUILD_DIR="deb_build"
PKG_DIR="$BUILD_DIR/$APP_NAME"

echo "--- Đang chuẩn bị cấu trúc gói .deb ---"
rm -rf $BUILD_DIR
mkdir -p $PKG_DIR/DEBIAN
mkdir -p $PKG_DIR/opt/$APP_NAME
mkdir -p $PKG_DIR/usr/bin
mkdir -p $PKG_DIR/usr/share/applications

# 1. Copy source code vào /opt
cp main.py storage.py dialogs.py tray_app.py requirements.txt $PKG_DIR/opt/$APP_NAME/

# 2. Tạo file thực thi trong /usr/bin
cat > $PKG_DIR/usr/bin/$APP_NAME <<EOF
#!/bin/bash
python3 /opt/$APP_NAME/main.py "\$@"
EOF
chmod +x $PKG_DIR/usr/bin/$APP_NAME

# 3. Tạo file .desktop
cat > $PKG_DIR/usr/share/applications/$APP_NAME.desktop <<EOF
[Desktop Entry]
Type=Application
Name=AutoPassword2FA
Comment=Automatic VPN Password + TOTP Generator
Exec=$APP_NAME
Icon=security-high
Terminal=false
Categories=Utility;Security;
EOF

# 4. Tạo file control (Thông tin gói)
cat > $PKG_DIR/DEBIAN/control <<EOF
Package: $APP_NAME
Version: $VERSION
Section: utils
Priority: optional
Architecture: amd64
Maintainer: DucAnh <ducanh@example.com>
Depends: python3, python3-pyqt5, xclip, libsecret-1-0, libzbar0, python3-pip
Description: Automatic VPN Password and TOTP Generator for Ubuntu.
EOF

# 5. Tạo file postinst (Lệnh chạy sau khi cài đặt - để cài pip deps)
cat > $PKG_DIR/DEBIAN/postinst <<EOF
#!/bin/bash
echo "--- Đang cài đặt thư viện Python cần thiết ---"
pip3 install pyotp keyring SecretStorage pyzbar Pillow
chmod +x /usr/bin/$APP_NAME
EOF
chmod 755 $PKG_DIR/DEBIAN/postinst

# 6. Đóng gói thành .deb
echo "--- Đang đóng gói thành file .deb ---"
dpkg-deb --build $PKG_DIR
mv $BUILD_DIR/$APP_NAME.deb .

echo "--- XONG! ---"
echo "File của bạn đã sẵn sàng: $APP_NAME.deb"
echo "Cài đặt bằng lệnh: sudo dpkg -i $APP_NAME.deb"
