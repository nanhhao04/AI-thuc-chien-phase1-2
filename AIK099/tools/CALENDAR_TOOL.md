# Google Calendar Management Tool

Công cụ này giúp AI trợ lý quản lý lịch trình cá nhân của bạn thông qua Google Calendar API.

## Các tính năng chính

### 1. Xem lịch trình (`list_events`)
- **Mô tả**: Liệt kê các sự kiện sắp tới trong một khoảng thời gian.
- **Tham số**:
  - `days_ahead` (int): Số ngày muốn xem (mặc định: 7).

### 2. Lịch trình hôm nay (`get_today_schedule`)
- **Mô tả**: Lấy nhanh toàn bộ lịch trình chỉ riêng ngày hôm nay.
- **Tham số**: Không có.

### 3. Tìm giờ rảnh (`find_free_slot`)
- **Mô tả**: Tự động tìm các khoảng thời gian trống để sắp xếp cuộc họp.
- **Tham số**:
  - `date` (str): Ngày cần kiểm tra (`YYYY-MM-DD`).
  - `duration_minutes` (int): Độ dài cuộc họp.

### 4. Tạo sự kiện mới (`create_event`)
- **Mô tả**: Thêm một lịch hẹn mới vào Calendar.
- **Tham số**:
  - `title` (str): Tên sự kiện.
  - `start_datetime` (str): Thời gian bắt đầu (`YYYY-MM-DD HH:MM`).
  - `duration_minutes` (int): Thời gian diễn ra.
  - `description` (str): Mô tả chi tiết.
  - `location` (str): Địa điểm.

### 5. Cập nhật sự kiện (`update_event`)
- **Mô tả**: Chỉnh sửa thông tin của một sự kiện đã tồn tại.
- **Tham số**:
  - `event_id` (str): ID của sự kiện cần sửa.
  - Các tham số mới (`new_title`, `new_start_datetime`, v.v.)

### 6. Xoá sự kiện (`delete_event`)
- **Mô tả**: Loại bỏ một sự kiện khỏi lịch.
- **Tham số**:
  - `event_id` (str): ID của sự kiện cần xoá.

### 7. Gợi ý lịch học (`suggest_study_slot`)
- **Mô tả**: Dựa vào ngày thi trên Canvas để tìm và gợi ý các khung giờ ôn thi hợp lý nhất (tránh các lịch bận có sẵn).
- **Tham số**:
  - `exam_date` (str): Ngày thi.
  - `subject` (str): Môn học.
  - `hours_needed` (int): Số giờ cần ôn.

## Thông tin múi giờ
- Hệ thống được cấu hình mặc định theo múi giờ **Asia/Ho_Chi_Minh (UTC+7)**.
