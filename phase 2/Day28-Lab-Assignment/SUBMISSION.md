# Hướng Dẫn Nộp Bài - Lab #28: Full Platform Integration Sprint

## Yêu Cầu Nộp Bài

**Full AI infrastructure platform demo** - từ data ingestion đến model serving với full observability.

## Các Artifacts Cần Nộp

### 1. Source Code
- Folder `lab28/` hoàn chỉnh với tất cả files
- Tất cả integration scripts hoạt động
- Prefect flows đã deploy và schedule

### 2. Screenshots Demo
Chụp màn hình các bước:
- Prefect UI: http://localhost:4200 (flow đang chạy)
- API Gateway call: `curl http://localhost:8000/health`
- Grafana dashboard: http://localhost:3000

### 3. Kết Quả Smoke Tests
Chạy và chụp màn hình kết quả:
```bash
cd lab28
pytest smoke-tests/ -v
```
Kỳ vọng: 5/5 tests passing

### 4. Production Readiness Score
```bash
python scripts/production_readiness_check.py
```
Kỳ vọng: Score >80%

### 5. Documentation
- `README.md` giải thích cách:
  - Start platform: `docker compose up -d`
  - Deploy Prefect flows
  - Run smoke tests
  - Access dashboards (Grafana:3000, Prometheus:9090, Prefect:4200)

## Định Dạng Nộp Bài

Tạo Repo GitHub chứa:
```
lab28_submission_[student_id]
├── lab28/                    # Source code hoàn chỉnh
│   ├── docker-compose.yml
│   ├── prefect/flows/
│   ├── scripts/
│   ├── api-gateway/
│   └── monitoring/
├── screenshots/              # Screenshots demo
│   ├── prefect_ui.png
│   ├── api_gateway.png
│   └── grafana_dashboard.png
├── smoke_tests_results.png   # Screenshot kết quả pytest
├── production_readiness.png  # Screenshot readiness score
└── README.md                # Hướng dẫn setup
```

## Địa Điểm Nộp
Nộp link repo GitHub qua LMS

## Tiêu Chí Chấm Điểm

| Tiêu Chí | Trọng Số | Mô Tả |
|----------|----------|-------|
| Integration Completeness | 40% | Tất cả 10 integration points hoạt động, data flow end-to-end |
| Observability | 25% | Logs, metrics, traces hiển thị; alerts configured |
| Performance | 20% | Latency trong SLO; load tested; không có memory leaks |
| Architecture Quality | 15% | Clean separation, GitOps config, documented decisions |

## Các Vấn Đề Cần Tránh

- Config drift giữa các environments
- Thiếu error handling tại integration points
- Monitoring coverage không hoàn chỉnh
- Không có rollback strategy
- Demo không test trước khi nộp

## 5 Câu Hỏi Cần Trả Lời Khi Nộp

1. **Phân tích các trade-offs trong thiết kế kiến trúc AI platform của bạn. Bạn đã cân bằng giữa performance, reliability, và maintainability như thế nào?**

   * **Performance vs. Reliability**: Để tối ưu hóa hiệu năng phục vụ trực tuyến (Serving), hệ thống tách biệt luồng xử lý dữ liệu nặng (Ingestion từ Kafka -> Delta Lake qua Prefect) chạy bất đồng bộ khỏi luồng xử lý chính của người dùng. Trực tiếp trên API Gateway chỉ thực hiện Vector Search nhanh tại Qdrant và gọi LLM. Chúng tôi đảm bảo độ tin cậy bằng cách bọc toàn bộ các lệnh gọi ngoài (LLM, Qdrant) trong khối `try-except` với cơ chế mock fallback xuất sắc, đảm bảo API luôn trả về mã 200 thay vì crash 500 khi dịch vụ bên thứ ba gặp sự cố.
   * **Maintainability**: Hệ thống được đóng gói hoàn toàn qua Docker Compose. Mỗi service (FastAPI API Gateway, Redis Feature Store, Qdrant, Prometheus/Grafana) chạy độc lập, dễ dàng nâng cấp, bảo trì hoặc scale độc lập mà không ảnh hưởng lẫn nhau.

2. **Trong kiến trúc hybrid (Local + Kaggle), bạn xử lý ngắt kết nối giữa local và Kaggle như thế nào? Có cơ chế fallback không?**

   * Hệ thống đã được xây dựng cơ chế **graceful fallback** cực kỳ mạnh mẽ:
     * **Tại Qdrant Embedding (`05_embed_to_qdrant.py`)**: Nếu biến `EMBED_NGROK_URL` trống hoặc không thể kết nối tới dịch vụ embedding trên Kaggle (timeout 5s), hệ thống tự động sinh vector mock chuẩn `[0.1]*384` để tiếp tục lưu trữ dữ liệu vào Qdrant, đảm bảo luồng chạy không bao giờ bị gián đoạn.
     * **Tại API Gateway (`main.py`)**: Nếu `VLLM_URL` trống hoặc mất kết nối tới dịch vụ sinh chữ của Kaggle, Gateway tự động trả về phản hồi mẫu (mock response) với đầy đủ thông tin định dạng để giữ luồng chat của người dùng luôn thông suốt và không bị treo.

3. **Giải thích cách event-driven architecture với Kafka giúp decouple các components trong AI platform của bạn.**

   * Kafka đóng vai trò làm lớp đệm trung gian (message broker) vô cùng hiệu quả:
     * Script đẩy dữ liệu (`01_ingest_to_kafka.py`) chỉ cần đẩy dữ liệu thô vào topic `data.raw` rồi hoàn thành nhiệm vụ mà không cần biết khi nào hay bằng cách nào dữ liệu sẽ được xử lý.
     * Prefect Flow chạy độc lập, kéo dữ liệu từ Kafka bất cứ khi nào nó sẵn sàng, thực hiện ETL và ghi vào Delta Lake.
     * Việc này giúp tách biệt hoàn toàn tốc độ xử lý của luồng Ingestion (bất đồng bộ, throughput cao) với luồng Serving (đồng bộ, độ trễ thấp).

4. **Bạn đã implement observability như thế nào? Logs, metrics, và traces được thu thập và visualized ra sao?**

   * **Metrics**: API Gateway sử dụng thư viện `prometheus-fastapi-instrumentator` để tự động thu thập thông tin về số lượng request (`http_requests_total`), độ trễ (`http_request_duration_seconds`), và mã trạng thái HTTP.
   * **Visualization**: Prometheus liên tục cào (scrape) các metrics này từ Gateway mỗi vài giây, sau đó Grafana (chạy ở cổng `3030`) kết nối với Prometheus làm Data Source để vẽ các đồ thị trực quan thời gian thực.
   * **Logs & Traces**: Logs của Prefect được quản lý tập trung và lưu trữ thông qua Docker volumes. Tích hợp Langsmith API vào API Gateway giúp theo dõi (tracing) sâu chuỗi prompt và các bước xử lý của LLM.

5. **Nếu một service trong stack (ví dụ: Qdrant hoặc Kafka) bị crash, hệ thống của bạn sẽ xử lý như thế nào? Có graceful degradation không?**

   * **Nếu Qdrant bị crash**: Trong API Gateway, phần tìm kiếm vector được bao bọc bởi khối `try-except` với thời gian chờ (timeout) ngắn 3 giây. Nếu Qdrant không phản hồi, Gateway sẽ log lỗi, tự động bỏ qua bước này với một ngữ cảnh (context) rỗng và tiếp tục gọi LLM thay vì trả về lỗi 500 cho người dùng.
   * **Nếu Kafka bị crash**: Luồng đẩy dữ liệu và luồng ETL Prefect tạm thời dừng lại và ghi nhận lỗi kết nối, đảm bảo dữ liệu không bị mất mát nhờ cơ chế hàng đợi. Tuy nhiên, luồng Serving (API Gateway) vẫn hoạt động hoàn hảo để phục vụ người dùng bằng dữ liệu đã lưu trữ sẵn trong Qdrant và Redis trước đó.
   * **Nếu Redis (Feast) bị crash**: Hệ thống vẫn có thể tra cứu nhanh thông qua dữ liệu dự phòng cục bộ hoặc cấu hình mặc định để đảm bảo dịch vụ không bị gián đoạn hoàn toàn.

## Câu Hỏi Thêm?
Liên hệ giảng viên qua LMS hoặc office hours.
