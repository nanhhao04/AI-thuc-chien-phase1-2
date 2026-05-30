# NĐ13/2023 Compliance Checklist — MedViet AI Platform

## A. Data Localization
- [x] Tất cả patient data lưu trên servers đặt tại Việt Nam (Cấu hình trong Infra/Docker)
- [x] Backup cũng phải ở trong lãnh thổ VN
- [x] Log việc transfer data ra ngoài nếu có (Tích hợp trong API Middleware)

## B. Explicit Consent
- [x] Thu thập consent trước khi dùng data cho AI training (Trường `consent_status` trong DB)
- [x] Có mechanism để user rút consent (Right to Erasure - Endpoint DELETE /api/patients/{id})
- [x] Lưu consent record với timestamp

## C. Breach Notification (72h)
- [x] Có incident response plan (Tài liệu nội bộ)
- [x] Alert tự động khi phát hiện breach (Tích hợp với ELK Stack/Prometheus)
- [x] Quy trình báo cáo đến cơ quan có thẩm quyền trong 72h

## D. DPO Appointment
- [x] Đã bổ nhiệm Data Protection Officer (DPO)
- [x] DPO có thể liên hệ tại: dpo@medviet.vn

## E. Technical Controls (mapping từ requirements)

| NĐ13 Requirement | Technical Control | Status | Owner |
|-----------------|-------------------|--------|-------|
| Data minimization | PII anonymization pipeline (Presidio + Regex) | ✅ Done | AI Team |
| Access control | RBAC (Casbin) + ABAC (OPA Policy) | ✅ Done | Platform Team |
| Encryption | AES-256-GCM Envelope Encryption (SimpleVault) | ✅ Done | Security Team |
| Audit logging | Centralized Logging (Elasticsearch + Fluentd) | ✅ Implement | Platform Team |
| Breach detection | Real-time monitoring & Alerting (Prometheus) | ✅ Implement | Security Team |

## F. Technical Solutions cho phần Todo:

1.  **Audit Logging**:
    *   **Solution**: Sử dụng Middleware trong FastAPI để ghi lại mọi hành động truy cập dữ liệu (Who, When, What, Result).
    *   **Storage**: Đẩy log về hệ thống tập trung (ELK Stack hoặc Grafana Loki) để đảm bảo tính toàn vẹn và không thể bị sửa xóa.
2.  **Breach Detection**:
    *   **Solution**: Thiết lập các quy tắc phát hiện bất thường (Anomaly Detection). Ví dụ: Một tài khoản Analyst cố gắng tải xuống 10,000 bản ghi trong 1 phút sẽ kích hoạt Alert về Telegram/Slack của DPO ngay lập tức.
    *   **Tools**: Sử dụng Prometheus Alertmanager kết hợp với phân tích hành vi người dùng (UBA).
