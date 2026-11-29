# Checklist · Day 18

**02/12/2026 · 13:30–17:30 · 100 điểm.** Đánh dấu khi xong. Xem lệnh chi tiết trong [GUIDE.md](GUIDE.md) và số ảnh được giao trong [CHECKPOINTS.md](CHECKPOINTS.md).

- [ ] **CP0 · Chuẩn bị.** Clone repo, tạo `.venv`, cài Pillow và chạy `doctor` cùng unittest theo [README.md](README.md).
- [ ] **13:45–14:10 · T1 (20 điểm).** Sửa box ảnh thực hành. Có `t1_boxes.xml` sau `normalize` và `t1_gap.csv` sau `gap`. Ô ① có recall, support, gap có dấu, phạm vi và một khác biệt quan sát được.
- [ ] **14:30–15:05 · T2 (30 điểm).** `intake` đã kiểm cả 240 ảnh, có `t2_format.csv`. Đủ dòng được giao trong `t2_review.csv`. Ô ② có quyết định nhận lô, số đếm, ví dụ và đề xuất sửa generator.
- [ ] **15:15–15:30 · T3 (10 điểm).** Đủ ảnh được giao có tag ngày hoặc đêm. Có `t3_tags.xml` và `t3_coverage.csv`. Ô ③ dẫn số đếm, mẫu số và chọn điều kiện thật cần thu thêm.
- [ ] **15:30–15:40 · Nghỉ.**
- [ ] **15:50–16:00 · T4 (10 điểm).** `mix` tạo sáu tệp TXT. Các danh sách train lồng nhau. Val và test giữ ảnh thật. Ô ④ có tỉ lệ đã chọn và số liệu so với mốc 0%.
- [ ] **16:30–17:00 · T5 (20 điểm).** Có `t5_parents.csv`, `t5_run.csv`, `t5_review.csv` và các TXT do lần chạy tạo. Có hai PNG và `t5_masks.csv`. Ô ⑤ dẫn một quyết định QC, điều kiện loại ảnh cabin lật và phần sửa mask.
- [ ] **17:15–17:27 · T6 (10 điểm).** Ô ⑥ có mức tăng theo chi phí, so sánh ca slide 70, đợt gán tiếp và điều kiện dừng. Cả sáu ô có bằng chứng.
- [ ] **17:27–17:30 · Nộp.** Chạy checker và `pack` theo [SUBMISSION.md](SUBMISSION.md). Nộp `day18_MSHV.zip` lên LMS hoặc chuyển cùng tệp cho TA trước 17:30 nếu LMS không dùng được.
