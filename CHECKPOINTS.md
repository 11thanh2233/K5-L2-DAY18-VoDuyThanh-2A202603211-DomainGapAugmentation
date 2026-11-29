# Mốc giờ · Day 18

**Thứ Tư, 02/12/2026, 13:30–17:30** · giờ Việt Nam. Dùng [GUIDE.md](GUIDE.md) cho thao tác và [CHECKLIST.md](CHECKLIST.md) để tự kiểm.

| Mốc | Nghe giảng | Làm bài | Slide | Kết quả cần có khi hết giờ |
|---|---|---|---|---|
| CP0 · Chuẩn bị | Trong phần mở đầu hoặc từ Thứ Ba | Tự kiểm tùy chọn | | Python, Pillow, `doctor` và unittest chạy được. Mở được editor. |
| CP1 · T1 | 13:30–13:45 | 13:45–14:10 | 1–12 | Box đã sửa, bảng gap và ô ①. |
| CP2 · T2 | 14:10–14:30 | 14:30–15:05 | 13–28 | Bảng kiểm cả lô, CSV duyệt mẫu và ô ②. |
| CP3 · T3 | 15:05–15:15 | 15:15–15:30 | 29–35 | XML tag, bảng độ phủ và ô ③. |
| Nghỉ | | 15:30–15:40 | | |
| CP4 · T4 | 15:40–15:50 | 15:50–16:00 | 36–42 | Sáu danh sách và ô ④. |
| CP5 · T5 | 16:00–16:30 | 16:30–17:00 | 43–63, 73–74 | Quyết định ảnh gốc, log, review biến thể, hai mask, thuộc tính và ô ⑤. |
| CP6 · T6 và nộp | 17:00–17:15 | 17:15–17:30 | 64–72, 75 | Ô ⑥, đủ sáu ô có bằng chứng, ZIP đã nộp. |

- **T1** · 16 phút sửa box, 5 phút tính gap, 4 phút diễn giải.
- **T2** · 5 phút kiểm định dạng, 23 phút duyệt ảnh, 7 phút chốt lô.
- **T3** · 9 phút gắn thẻ, 6 phút đọc số và chọn điều kiện thu thêm.
- **T5** · 3 phút duyệt ảnh gốc, 4 phút cho TODO, 3 phút chạy, 7 phút duyệt biến thể, 13 phút sửa hai mask. Sau 4 phút, dùng flip `given` nếu TODO chưa chạy.
- **T6** · Giữ ba phút cuối cho checker, đóng ZIP và nộp bài.

## Khi lớp được rút gọn

Giảng viên thông báo tại mốc nếu cả lớp dùng phần rút gọn. Với T1–T3, lấy ID theo cột `order` của bài trong `data/tasks.csv`, kể cả khi CVAT xếp ảnh theo thứ tự khác. Nếu vướng cài CVAT quá 3 phút, dùng editor và tiếp tục theo số ảnh lớp được giao.

| Bài | Phần rút gọn |
|---|---|
| T1 | Sửa 6 ảnh thực hành đầu. Tính gap cho cả hai tập test. |
| T2 | Duyệt 12 ID đầu. Vẫn chạy kiểm định dạng cả 240 ảnh. |
| T3 | Gắn thẻ 12 ID đầu, gồm 6 ảnh mỗi nguồn. |
| T4 | Dẫn số liệu trong một câu. Giữ đủ sáu danh sách. |
| T5 | Duyệt 6 dòng đầu trong `t5_run.csv`. Vẫn duyệt cả ba ảnh gốc, chạy augmentation và sửa cả hai mask. |
| T6 | Có thể viết một dòng giải thích cho mỗi ô. Điền đủ bảng ở ô ⑥ và giữ bằng chứng. |

Với T1 hoặc T3 rút gọn, thêm `--cut T1` hoặc `--cut T3` vào lệnh `normalize` tương ứng. Với T3, thêm `--cut T3` vào `coverage`. Khi kiểm và đóng gói, truyền đúng danh sách mã đã công bố vào cả hai lệnh theo [SUBMISSION.md](SUBMISSION.md). Các mục giảm số ảnh vẫn có đủ điểm tối đa như trong [RUBRIC.md](RUBRIC.md).
