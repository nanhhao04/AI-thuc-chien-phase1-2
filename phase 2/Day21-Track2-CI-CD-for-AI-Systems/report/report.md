# Báo cáo Lab MLOps - Day 21

- **Họ và tên:** Nguyễn Anh Hào
- **Cohort:** A20K2

## 1. Lựa chọn siêu tham số (Bước 1)
Dựa trên các thí nghiệm với MLflow UI, bộ siêu tham số tốt nhất đã được chọn để đưa vào `params.yaml` là:
- `n_estimators`: 500
- `max_depth`: 5
- `min_samples_split`: 2

**Lý do:** Bộ tham số này đạt được sự cân bằng giữa Accuracy (~0.63) và F1-score (~0.62), cao nhất trong số các tổ hợp đã thử nghiệm mà không gây ra hiện tượng quá khớp (overfitting) rõ rệt.

## 2. Khó khăn và Cách giải quyết
- **Lỗi Encoding trên Windows:** Khi in các thông báo có tiếng Việt ra console, script gặp lỗi `UnicodeEncodeError`. Tôi đã giải quyết bằng cách thêm đoạn mã cấu hình `sys.stdout.reconfigure(encoding='utf-8')`.
- **Lỗi thiếu module `pkg_resources`:** Phiên bản `setuptools` mới nhất đã loại bỏ module này, gây lỗi cho `mlflow`. Tôi đã xử lý bằng cách cài đặt phiên bản `setuptools < 70`.
- **Cấu hình CI/CD:** Việc thiết lập xác thực Cloud Storage trong GitHub Actions đòi hỏi phải quản lý Secret cẩn thận. Tôi đã sử dụng biến môi trường `GOOGLE_APPLICATION_CREDENTIALS` trỏ đến file JSON tạm thời được tạo từ Secret.


