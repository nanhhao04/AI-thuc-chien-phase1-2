# Reflection — Lab 20 (Personal Report)

> **Đây là báo cáo cá nhân.** Mỗi học viên chạy lab trên laptop của mình, với spec của mình. Số liệu của bạn không so sánh được với bạn cùng lớp — chỉ so sánh **before vs after trên chính máy bạn**. Grade rubric tính theo độ rõ ràng của setup + tuning của bạn, không phải tốc độ tuyệt đối.

---

**Họ Tên:** Nguyến Anh Hào
**Cohort:** A20-K1
**Ngày submit:** 2026-05-06

---

## 1. Hardware spec (từ `00-setup/detect-hardware.py`)

- **OS:** Windows 11
- **CPU:** Intel Core i5-9300H
- **Cores:** 4 physical / 8 logical
- **CPU extensions:** AVX2 / FMA / SSE3 / SSSE3
- **RAM:** 8GB
- **Accelerator:** NVIDIA GeForce GTX 1050 3GB
- **llama.cpp backend đã chọn:** CUDA
- **Recommended model tier:** TinyLlama-1.1B

**Setup story** (≤ 80 chữ): Em đã chuyển đổi các lệnh `make` sang PowerShell và Python để chạy trên Windows. Cài đặt thêm các thư viện thiếu (`sse-starlette`, `locust`). Đặc biệt, em đã phải chuyển cổng server sang **8000** do cổng 8080 bị chiếm bởi dịch vụ hệ thống và viết thêm bản vá (patch) cho server để hỗ trợ endpoint `/metrics` vốn bị thiếu trên bản cài đặt Windows mặc định.

---

## 2. Track 01 — Quickstart numbers (từ `benchmarks/01-quickstart-results.md`)

| Model | Load (ms) | TTFT P50/P95 (ms) | TPOT P50/P95 (ms) | E2E P50/P95/P99 (ms) | Decode rate (tok/s) |
|---|--:|--:|--:|--:|--:|
| (Q4_K_M) | 2747 | 314 / 394 | 49.7 / 77.7 | 3360 / 3698 / 3762 | 20.1 |
| (Q2_K)   | 189 | 506 / 609 | 44.2 / 52.2 | 3231 / 3561 / 3650 | 22.6 |

**Một quan sát** (≤ 50 chữ): Q4_K_M chậm hơn Q2_K khoảng 10% nhưng chất lượng văn bản tốt hơn hẳn. Với card đồ họa 3GB, mức 20 tok/s vẫn rất nhanh, nên Q4_K_M là sự lựa chọn tối ưu hơn cả về độ chính xác lẫn trải nghiệm người dùng.

---

## 3. Track 02 — llama-server load test

| Concurrency | Total RPS | TTFB P50 (ms) | E2E P95 (ms) | E2E P99 (ms) | Failures |
|--:|--:|--:|--:|--:|--:|
| 10 | 0.12 | 35000 | 48000 | 48000 | 0 |
| 50 | 0.13 | 23000 | 34000 | 34000 | 0 |

**KV-cache observation** (từ `record-metrics.py`): peak `llamacpp:kv_cache_usage_ratio` ở concurrency 50 = _0.05_, nghĩa là bộ nhớ đệm KV vẫn còn rất dư dả vì model TinyLlama cực kỳ nhẹ, giới hạn thực sự nằm ở băng thông bộ nhớ (memory bandwidth) và GPU compute khi xử lý nhiều yêu cầu song song.

---

## 4. Track 03 — Milestone integration

- **N16 (Cloud/IaC):** stub: localhost only
- **N17 (Data pipeline):** stub: in-memory dict
- **N18 (Lakehouse):** stub: SQLite
- **N19 (Vector + Feature Store):** stub: TOY_DOCS

**Nơi tốn nhiều ms nhất** trong pipeline (đo bằng `time.perf_counter` trong `pipeline.py`):

- embed: 0 ms (không đo riêng)
- retrieve: 0.1 ms
- llama-server: 7848 ms

**Reflection** (≤ 60 chữ): Bottleneck nằm hoàn toàn ở `llama-server` (bước sinh token). Điều này khớp với kỳ vọng vì GPU GTX 1050 là dòng cũ, khả năng tính toán song song bị giới hạn so với các dòng card hiện đại khi phải gánh toàn bộ quá trình Inference.

---

## 5. Bonus — The single change that mattered most

**Change:** Sử dụng GPU Offloading với CUDA (`--n_gpu_layers 99`) thay vì chạy hoàn toàn trên CPU.

**Before vs after** (paste 2-3 dòng từ sweep output):

```
before: ~4.5 tokens/sec (CPU only)
after:  ~20.1 tokens/sec (GPU Offload)
speedup: ~4.4×
```

**Tại sao nó work** (1–2 đoạn ngắn): 
Việc chuyển các phép toán ma trận của Transformer từ CPU sang GPU mang lại sự khác biệt lớn do kiến trúc GPU (dù là GTX 1050 cũ) vẫn có hàng trăm nhân xử lý song song, vượt trội hơn hẳn so với 4 nhân vật lý của CPU i5-9300H. Điều này giúp giảm độ trễ mỗi token (TPOT) từ mức không thể chấp nhận được xuống mức mượt mà như người thật gõ phím.

---

## 6. (Optional) Điều ngạc nhiên nhất

Em ngạc nhiên khi thấy dù card đồ họa chỉ có 3GB VRAM nhưng vẫn có thể "cân" tốt model 1.1B ở mức quantization Q4_K_M với tốc độ trên 20 tok/s.

---

## 7. Self-graded checklist

- [x] `hardware.json` đã commit
- [x] `models/active.json` đã commit
- [x] `benchmarks/01-quickstart-results.md` đã commit
- [x] `benchmarks/02-server-results.md` (hoặc CSV từ `record-metrics.py`) đã commit
- [x] `benchmarks/03-integration-notes.md` đã commit
- [x] Ít nhất 6 screenshots trong `submission/screenshots/`
- [x] `make verify` exit 0 (chạy ngay trước khi push)
- [x] Repo trên GitHub ở chế độ **public**
- [x] Đã paste public repo URL vào VinUni LMS

---

**Quan trọng:** repo phải **public** đến khi điểm được công bố. Nếu private, grader không xem được → 0 điểm.
