# Reflection — Lab 19

**Tên:** Nguyễn Anh Hào
**Cohort:** A20-K1
**Path đã chạy:** lite

---

## Câu hỏi (≤ 200 chữ)

> Trên golden set 50 queries, mode nào thắng ở loại query nào (`exact` /
> `paraphrase` / `mixed`), và tại sao? Khi nào bạn **không** dùng hybrid
> (i.e. khi nào pure BM25 hoặc pure vector là lựa chọn đúng)?

Trong lab này, **Hybrid Search (RRF=60)** đạt hiệu năng cao nhất tổng thể (78.6% Precision@10).
- **Exact queries:** Pure **BM25** thắng hoặc ngang bằng Hybrid (96.7%) vì bắt được chính xác các thuật ngữ verbatim.
- **Paraphrase queries:** Do dùng model `bge-small-en-v1.5` (English-centric) cho tiếng Việt, Semantic search đạt kết quả thấp (24.0%). BM25 nhỉnh hơn (33.3%) nhưng cả hai đều gặp khó khăn.
- **Mixed queries:** **Hybrid thắng tuyệt đối (100.0%)** nhờ kết hợp linh hoạt cả keyword và ngữ nghĩa, phản ánh đúng hành vi người dùng thực tế.

**Khi nào không dùng Hybrid?**
1. **Độ trễ (Latency):** Hybrid tăng overhead do phải thực hiện hai lần retrieval và bước fusion. Nếu hệ thống yêu cầu phản hồi cực nhanh và một mode đã đủ tốt, Hybrid có thể bị loại bỏ.
2. **Chi phí & Phức tạp:** Việc duy trì song song cả Vector DB và Sparse Index tăng gánh nặng hạ tầng và vận hành.
3. **Corpus nhỏ/đơn giản:** Với dữ liệu ít, BM25 thường đã đủ hiệu quả và tiết kiệm.

---

## Điều ngạc nhiên nhất khi làm lab này

Sự chênh lệch hiệu năng rõ rệt của Hybrid trên các `mixed` queries cho thấy tại sao đây là lựa chọn mặc định trong production. Ngoài ra, việc embedding model (English-trained) ảnh hưởng lớn đến kết quả tiếng Việt là một bài học quan trọng về việc chọn model phù hợp.

---

## Bonus challenge

- [ ] Đã làm bonus (xem `bonus/`)
- [ ] Pair work với: _None_

