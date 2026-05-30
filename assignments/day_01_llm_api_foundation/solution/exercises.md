# Ngày 1 — Bài Tập & Phản Ánh
## Nền Tảng LLM API | Phiếu Thực Hành

**Thời lượng:** 1:30 giờ  
**Cấu trúc:** Lập trình cốt lõi (60 phút) → Bài tập mở rộng (30 phút)

---

## Phần 1 — Lập Trình Cốt Lõi (0:00–1:00)

Chạy các ví dụ trong Google Colab tại: https://colab.research.google.com/drive/172zCiXpLr1FEXMRCAbmZoqTrKiSkUERm?usp=sharing

Triển khai tất cả TODO trong `template.py`. Chạy `pytest tests/` để kiểm tra tiến độ.

**Điểm kiểm tra:** Sau khi hoàn thành 4 nhiệm vụ, chạy:
```bash
python template.py
```
Bạn sẽ thấy output so sánh phản hồi của GPT-4o và GPT-4o-mini.

---

## Phần 2 — Bài Tập Mở Rộng (1:00–1:30)

### Bài tập 2.1 — Độ Nhạy Của Temperature
Gọi `call_openai` với các giá trị temperature 0.0, 0.5, 1.0 và 1.5 sử dụng prompt **"Hãy kể cho tôi một sự thật thú vị về Việt Nam."**

**Bạn nhận thấy quy luật gì qua bốn phản hồi?** (2–3 câu)
> *Temp 0.0 cho kết quả rập khuôn, chính xác tuyệt đối. Temp 0.5 - 1.0 mang lại câu trả lời đa dạng và tự nhiên hơn. Temp 1.5 tạo ra sự sáng tạo cao nhưng dễ sinh ra thông tin sai lệch (hallucination) hoặc mất logic*

**Bạn sẽ đặt temperature bao nhiêu cho chatbot hỗ trợ khách hàng, và tại sao?**
> *Đặt ở mức 0.2. Mức này đảm bảo tính nhất quán và chính xác cao cho các thông tin quan trọng*

---

### Bài tập 2.2 — Đánh Đổi Chi Phí
Xem xét kịch bản: 10.000 người dùng hoạt động mỗi ngày, mỗi người thực hiện 3 lần gọi API, mỗi lần trung bình ~350 token.

**Ước tính xem GPT-4o đắt hơn GPT-4o-mini bao nhiêu lần cho workload này:**
> *Với 10.5 triệu token/ngày, GPT-4o tiêu tốn $105/ngày, trong khi GPT-4o-mini chỉ tốn $6.30/ngày. Do đó, GPT-4o đắt hơn khoảng 16.7 lần*

**Mô tả một trường hợp mà chi phí cao hơn của GPT-4o là xứng đáng, và một trường hợp GPT-4o-mini là lựa chọn tốt hơn:**
> *GPT-4o xứng đáng: Phân tích hợp đồng pháp lý hoặc tài chính (đòi hỏi khả năng suy luận phức tạp và độ chính xác tuyệt đối). GPT-4o-mini tốt hơn: Phân loại email spam hoặc chatbot FAQ (tác vụ đơn giản, lặp lại nhiều, lượng truy vấn lớn cần tối ưu chi phí)*

---

### Bài tập 2.3 — Trải Nghiệm Người Dùng với Streaming
**Streaming quan trọng nhất trong trường hợp nào, và khi nào thì non-streaming lại phù hợp hơn?** (1 đoạn văn)
> *Streaming quan trọng nhất ở các ứng dụng tương tác trực tiếp (chatbot, trợ lý code) vì nó hiển thị chữ ngay lập tức, giúp người dùng không có cảm giác phải chờ đợi lâu (giảm perceived latency). Ngược lại, non-streaming phù hợp cho các luồng xử lý chạy ngầm (batch processing, phân tích sentiment) — nơi hệ thống cần gom đủ toàn bộ kết quả để xử lý logic tiếp theo mà không cần cập nhật giao diện trực quan.*


## Danh Sách Kiểm Tra Nộp Bài
- [ ] Tất cả tests pass: `pytest tests/ -v`
- [ ] `call_openai` đã triển khai và kiểm thử
- [ ] `call_openai_mini` đã triển khai và kiểm thử
- [ ] `compare_models` đã triển khai và kiểm thử
- [ ] `streaming_chatbot` đã triển khai và kiểm thử
- [ ] `retry_with_backoff` đã triển khai và kiểm thử
- [ ] `batch_compare` đã triển khai và kiểm thử
- [ ] `format_comparison_table` đã triển khai và kiểm thử
- [ ] `exercises.md` đã điền đầy đủ
- [ ] Sao chép bài làm vào folder `solution` và đặt tên theo quy định 
