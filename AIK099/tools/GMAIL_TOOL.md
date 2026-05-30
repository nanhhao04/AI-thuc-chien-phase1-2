# Gmail Management Tool

Bộ công cụ này cho phép AI Agent tương tác trực tiếp với hộp thư Gmail của bạn thông qua Google API.

## Các tính năng chính

### 1. Đọc Email (`read_emails`)
- **Mô tả**: Lấy danh sách các email chưa đọc mới nhất.
- **Tham số**:
  - `max_results` (int): Số lượng email tối đa cần lấy (mặc định: 5).
- **Kết quả**: Danh sách email kèm người gửi, tiêu đề và trích đoạn nội dung.

### 2. Tìm kiếm Email (`search_emails`)
- **Mô tả**: Tìm kiếm email theo từ khóa hoặc cú pháp nâng cao của Gmail.
- **Tham số**:
  - `query` (str): Từ khóa hoặc cú pháp (VD: `from:google`, `subject:warning`).
  - `max_results` (int): Số lượng kết quả tối đa.

### 3. Tóm tắt Hộp thư (`summarize_inbox`)
- **Mô tả**: Thống kê nhanh số lượng email chưa đọc và danh sách người gửi gần đây.
- **Tham số**: Không có.
- **Kết quả**: Một bản tóm tắt gọn gàng về tình trạng inbox.

### 4. Gửi Email (`send_email`)
- **Mô tả**: Soạn và gửi email mới ngay lập tức.
- **Tham số**:
  - `to` (str): Email người nhận.
  - `subject` (str): Tiêu đề.
  - `body` (str): Nội dung văn bản.

### 5. Trả lời Email (`reply_email`)
- **Mô tả**: Phản hồi một email cụ thể, giữ nguyên luồng hội thoại (thread).
- **Tham số**:
  - `message_id` (str): ID của email cần trả lời.
  - `reply_body` (str): Nội dung phản hồi.

### 6. Soạn Nháp (`draft_email`)
- **Mô tả**: Tạo một bản nháp trong Gmail để bạn kiểm tra kỹ trước khi gửi.
- **Tham số**: Tương tự như `send_email`.

### 7. Quản lý trạng thái (`mark_email_read`)
- **Mô tả**: Đánh dấu email là đã đọc hoặc chưa đọc.
- **Tham số**:
  - `message_id` (str): ID của email.
  - `mark_as` (str): `'read'` hoặc `'unread'`.

### 8. Kiểm tra File đính kèm (`get_attachment_info`)
- **Mô tả**: Xem danh sách các file đính kèm trong email (tên và kích thước).
- **Tham số**: `message_id` (str).

## Cấu hình
- **File Credentials**: `credentials/client_secret_local.json`
- **File Token**: `credentials/gmail_token.json` (tự động tạo sau khi đăng nhập lần đầu)
