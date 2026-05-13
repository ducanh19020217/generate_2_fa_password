# AutoPassword 2FA - VPN Auto Password Generator

Ứng dụng giúp tự động tạo và copy mật khẩu VPN kết hợp với mã 2FA (TOTP) ngay trên khay hệ thống (System Tray) của Ubuntu.

## 🚀 Tính năng
- **1-Click Copy**: Tự động ghép `Mật khẩu cố định + Mã 6 số` và copy vào clipboard.
- **Quét mã QR**: Hỗ trợ đọc mã QR từ file ảnh để thêm tài khoản nhanh chóng.
- **Bảo mật**: Mật khẩu và Secret Key được lưu an toàn trong GNOME Keyring của hệ thống.
- **Tự khởi động**: Tự động chạy khi đăng nhập Ubuntu.
- **Giao diện tối (Dark mode)**: Nhẹ nhàng, hiện đại, tiêu tốn cực ít tài nguyên.

## 🛠 Yêu cầu hệ thống
- Hệ điều hành: Ubuntu 20.04 trở lên (hoặc các distro Linux dùng GNOME/Debian).
- Python 3.8+ (đã có sẵn trên Ubuntu).

## 📦 Hướng dẫn cài đặt (Chỉ 1 dòng lệnh)

Chỉ cần gửi file `autopassword2fa.deb` cho người nhận. Họ chỉ cần mở Terminal tại thư mục chứa file và chạy:

```bash
sudo apt install ./autopassword2fa.deb
```
*(Hệ thống sẽ tự động cài đặt mọi thư viện cần thiết và thiết lập ứng dụng)*

## 💡 Cách sử dụng
1. Sau khi cài đặt, bạn có thể tìm thấy ứng dụng trong menu Ubuntu với tên **"AutoPassword2FA"**.
2. Click vào icon chìa khóa 🔑 trên thanh Taskbar.
3. Chuột phải chọn **Quản lý** -> **Thêm mới** để cấu hình VPN của bạn.
4. Bạn có thể chọn **"Quét mã QR từ ảnh"** để app tự điền thông tin từ ảnh chụp mã QR setup.

## 🗑 Gỡ bỏ ứng dụng

### Nếu cài bằng script (`install.sh`):
Chạy lệnh sau trong thư mục code:
```bash
chmod +x uninstall.sh
./uninstall.sh
```

### Nếu cài bằng file `.deb`:
Chạy đúng 1 dòng lệnh này:
```bash
sudo apt remove autopassword2fa
```

---
*Dữ liệu tài khoản VPN được lưu trong GNOME Keyring và thư mục `~/.config/autopassword2fa`. Khi gỡ bằng lệnh `apt`, dữ liệu này vẫn được giữ lại để bảo mật và tránh mất mát, trừ khi bạn xóa thủ công.*
