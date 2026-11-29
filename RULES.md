# Quy tắc làm bài · Day 18

## Làm bài trên lớp

- Có thể trao đổi cách dùng công cụ. Mỗi học viên tự xem ảnh, sửa nhãn, chọn quyết định và ghi lý do.
- Ghi số liệu đã đọc hoặc tính từ đúng nguồn. Dẫn tên tệp, ID hoặc slide có liên quan. Dùng phần rút gọn khi giảng viên thông báo chung.
- Có thể hỏi AI về khái niệm, lệnh hoặc thông báo lỗi. Kiểm tra gợi ý bằng dữ liệu bài. Chỉ mở dữ liệu bằng công cụ của lớp.

## Tệp bài làm

- Lưu bài trong `submission/` và giữ TXT do augmentation tạo trong `work/aug/` để lệnh `pack` lấy được. Nếu chọn TODO, chỉ sửa hàm `flip_box` trong `scripts/flip_todo.py`.
- Giữ nguyên dữ liệu, ID, tệp tham chiếu, nhãn nháp và công cụ đã cấp. Khi có lỗi công cụ hoặc thiếu dữ liệu, báo TA kèm tên tệp và thông báo.
- Dùng mã học viên cho tên ZIP và thông tin do lệnh `pack` tạo. Giữ họ tên, email cá nhân và thông tin đăng nhập ngoài bài nộp.

## Dữ liệu và giấy phép

- Xem nguồn và ghi công trong `data/ATTRIBUTION.csv` và các thông báo trong `LICENSES/`. Giữ các thông báo khi dùng dữ liệu.
- Dùng pack và kết quả trong phạm vi lớp. Chỉ gửi tệp ZIP qua LMS hoặc cho TA theo [SUBMISSION.md](SUBMISSION.md).
